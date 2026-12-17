"""Build Commissioner nba.json from sportsdataverse ESPN NBA data.
usage: python3 -I build_nba.py DATADIR CUTOFF(YYYY-MM-DD) INJ_ASOF(YYYY-MM-DD) OUT.json [OLD.json for elig fallback]"""
import sys, json, pandas as pd, numpy as np
D, CUT, INJ, OUT = sys.argv[1:5]
OLD = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else None
RAW = ['fgm','fga','ftm','fta','tpm','pts','reb','ast','stl','blk','tov']
COL = ['field_goals_made','field_goals_attempted','free_throws_made','free_throws_attempted',
       'three_point_field_goals_made','points','rebounds','assists','steals','blocks','turnovers']
def load(f):
    b = pd.read_parquet(f'{D}/{f}'); b['game_date'] = pd.to_datetime(b.game_date); return b
b = load('player_box_2027.parquet'); b = b[b.game_date <= CUT]
teamg = b.drop_duplicates(['game_id','team_id']).groupby('team_id').size()
pl = b[(b.did_not_play == False) & (b.minutes > 0)].sort_values(['game_date','game_id'])
last = load('player_box_2026.parquet'); last = last[(last.did_not_play == False) & (last.minutes > 0) & (last.season_type == 2)]
lg = last.groupby('athlete_id')
inj = pd.read_parquet(f'{D}/injuries_2027.parquet'); inj['as_of_date'] = pd.to_datetime(inj.as_of_date)
inj = inj[inj.as_of_date <= INJ]
depth = pd.read_parquet(f'{D}/depthcharts_2027.parquet'); depth['as_of_date'] = pd.to_datetime(depth.as_of_date)
depth = depth[depth.as_of_date <= INJ]
OLDP = {p['id']: p for p in OLD['players']} if OLD else {}
ros = pd.read_parquet(f'{D}/rosters_2027.parquet'); RP = dict(zip(ros.athlete_id.astype(int), ros.position_abbreviation))
EXP = {'G': ['PG','SG'], 'F': ['SF','PF'], 'C': ['C'], 'PG': ['PG'], 'SG': ['SG'], 'SF': ['SF'], 'PF': ['PF']}
r2 = lambda a, n=2: [round(float(v), n) for v in a]
players = []
for aid, g in pl.groupby('athlete_id'):
    gp = len(g); mpg = g.minutes.mean()
    if mpg < 10 or gp < 2: continue
    lt = g.iloc[-1]; tid = lt.team_id
    s = g[COL].mean().values; r = g[COL].tail(10).mean().values
    l = None; lgp = 0
    if aid in lg.groups:
        x = lg.get_group(aid); lgp = len(x); l = r2(x[COL].mean().values) if lgp >= 15 else None
    log = [[int(m)] + [int(v) for v in row] for m, row in zip(g.minutes.tail(15), g[COL].tail(15).values)]
    # injuries
    pi = inj[(inj.athlete_id.astype(str) == str(aid))]
    cur = pi[pi.as_of_date == inj.as_of_date.max()]
    ij = None
    if len(cur):
        c = cur.iloc[0]
        ij = {'status': c.status, 'type': c.detail_type, 'ret': str(c.detail_return_date)[:10] if c.detail_return_date else None,
              'fantasy': c.detail_fantasy_status}
    outDays = int(pi[pi.status == 'Out'].as_of_date.nunique())
    # eligibility: keep the reviewed list from the previous build; new players get
    # roster position (G->PG/SG, F->SF/PF) plus depth-chart spots ranked 1-3
    if aid in OLDP:
        pos, elig = OLDP[aid]['pos'], OLDP[aid]['elig']
    else:
        dp = depth[depth.athlete_id.astype(str) == str(aid)]
        dp = dp[dp.as_of_date == dp.as_of_date.max()].sort_values('depth_rank') if len(dp) else dp
        e = list(dict.fromkeys(dp[dp.depth_rank <= 3].position_abbreviation)) if len(dp) else []
        for q in EXP.get(RP.get(int(aid), lt.athlete_position_abbreviation), []):
            if q not in e: e.append(q)
        pos = dp.iloc[0].position_abbreviation if len(dp) else (e[0] if e else 'SF')
        if pos not in e: e.insert(0, pos)
        e.remove(pos); elig = [pos] + e
    players.append(dict(id=int(aid), name=lt.athlete_display_name, team=lt.team_abbreviation, pos=pos, elig=elig,
        inj=ij, outDays=outDays, gp=gp, tgp=int(teamg.get(tid, gp)), min=round(float(mpg), 1),
        s=r2(s), r=r2(r), l=l, lgp=lgp, log=log))
json.dump({'asOf': CUT, 'injAsOf': INJ, 'raw': RAW, 'players': players}, open(OUT, 'w'), separators=(',', ':'))
print(len(players))
