# McLean Packaging Industry Information Hub

A small website that shows the last 14 days of packaging industry news, collected
from trade-press RSS feeds and Google News. Each story is tagged by news category
(M&A, disruptions, earnings, people/facilities, innovation, regulation), packaging
segment, and companies mentioned. Duplicate stories from several outlets are merged.
Stories that weren't there the day before get a **NEW** badge.

On GitHub, it updates itself every morning at 7:00 AM New York time and keeps a
30-day archive you can browse.

https://github.com/DanielFenkel/Mclean-Hub 

## What's in this folder

| Path | What it is |
|---|---|
| `config.py` | **The file to edit**: feeds, searches, keywords, exclude list, company watchlist, days kept |
| `packaging_news.py` | The program that collects and tags the news |
| `docs/` | The website GitHub Pages publishes: `index.html` (home: 3 latest stories per topic), `browse.html` ("see more" page with filters), `style.css`, `app.js` |
| `docs/data/` | The news data the website reads: one file per day in `archive/`, plus `index.json` |
| `data/seen_links.json` | Memory of links already seen, for the NEW badge |
| `.github/workflows/daily-news.yml` | The daily automation on GitHub |

## Run it on your own computer

First time only, in Terminal in this folder:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Then, each time:

```bash
.venv/bin/python packaging_news.py
```

To look at the website, start a little local web server and open
http://localhost:8000 in your browser (press Ctrl+C in Terminal to stop it):

```bash
python3 -m http.server 8000 --directory docs
```

(Opening `docs/index.html` by double-clicking won't work, because browsers block a
page from reading data files straight off your disk.)

## Changing what it collects

Edit `config.py`, either on your computer or on GitHub's website (open the file,
click the pencil icon, then "Commit changes"). The next run uses your changes.
Keywords in ALL CAPS (like `PET`) only match capitals; all others ignore case.

## Putting it on GitHub

See [GITHUB_SETUP.md](GITHUB_SETUP.md) for step-by-step instructions.

## Known limitation

Google News stories link through news.google.com (the link still opens the article)
and have no snippet, because the real publisher link isn't available from Google's
feed in a supported way.
