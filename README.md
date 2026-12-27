# Commissioner

Your fantasy draft helper: players ranked by projected value and the best pick, live.

## Logo and icons

| File | Used for |
|---|---|
| `logo.svg` | The logo on the page and the browser tab icon |
| `favicon.ico`, `icons/favicon-32.png` | Tab icon for older browsers |
| `icons/apple-touch-icon.png` | iPhone/iPad home-screen icon |
| `icons/icon-192.png`, `icons/icon-512.png`, `icons/icon-maskable-512.png` | Android home-screen and installed-app icons (via `manifest.webmanifest`) |
| `og.png` | The preview card when the link is shared (1200 × 630) |

`index.html` is the landing page people see first. `app.html` is the draft and in-season helper itself (home-screen icons open it directly). `404.html` shows for broken links; `robots.txt` and `sitemap.xml` help search engines. Keep the icon and link-preview lines at the top of each page's `<head>` so the tab icon, home-screen icon and link preview keep working.

## Data

| File | What it is |
|---|---|
| `nba.json` | Player stats, last 15 games, positions and injuries, loaded by the page |
| `tools/build_nba.py` | Rebuilds `nba.json` from the open ESPN data at sportsdataverse (stats, injury report, depth charts) |

Player headshots load straight from ESPN's image server by player ID; none are stored here. If a photo doesn't load, the page shows the player's initials in the same circle.

Brand colours: background `#1E1036`, purple `#7B3FE4`, gold accent `#F5B400`.
