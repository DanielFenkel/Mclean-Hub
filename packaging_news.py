"""
Packaging News Collector
------------------------
Reads packaging-industry RSS feeds, keeps the last N days of relevant articles,
tags them by news category, packaging segment and company, merges duplicate
stories, and saves them as JSON data files that the website in docs/ displays.

Run it with:   python packaging_news.py
All settings live in config.py.
"""

import argparse
import calendar
import html
import json
import re
import sys
import time
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from difflib import SequenceMatcher
from pathlib import Path

import feedparser
import requests
import trafilatura

import config

# Everything is relative to the folder this file lives in, so the project can
# be moved to another computer or to GitHub Actions without changes.
PROJECT_DIR = Path(__file__).resolve().parent
SITE_DATA_DIR = PROJECT_DIR / config.SITE_FOLDER / "data"
ARCHIVE_DIR = SITE_DATA_DIR / "archive"
SEEN_FILE = PROJECT_DIR / config.DATA_FOLDER / "seen_links.json"
LOCAL_TZ = ZoneInfo(config.TIMEZONE)

session = requests.Session()
session.headers.update({"User-Agent": config.USER_AGENT, "Accept-Language": "en-US,en;q=0.9"})
_last_request_time = {}


# ----------------------------------------------------------------------------
#  Small helpers
# ----------------------------------------------------------------------------
def polite_get(url, **kwargs):
    """Download a URL, waiting a moment first if we recently hit the same site."""
    host = urllib.parse.urlparse(url).netloc
    wait = config.DELAY_BETWEEN_REQUESTS_SECONDS - (time.time() - _last_request_time.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    try:
        return session.get(url, timeout=config.REQUEST_TIMEOUT_SECONDS, **kwargs)
    finally:
        _last_request_time[host] = time.time()


def compile_keyword(keyword):
    """Whole-word match. ALL-CAPS keywords are case sensitive, others are not."""
    pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"
    is_acronym = keyword.upper() == keyword and any(c.isalpha() for c in keyword)
    return re.compile(pattern, 0 if is_acronym else re.IGNORECASE)


def compile_groups(groups):
    return {name: [compile_keyword(k) for k in words] for name, words in groups.items()}


CATEGORY_RX = compile_groups(config.CATEGORIES)
SEGMENT_RX = compile_groups(config.SEGMENTS)
COMPANY_RX = compile_groups(config.COMPANIES)
CONTINENT_RX = compile_groups(config.CONTINENTS)
CONTINENT_NAMES = list(config.CONTINENTS) + ["Multi", "Not specified"]
RELEVANCE_RX = [compile_keyword(k) for k in config.RELEVANCE_KEYWORDS]
EXCLUDE_RX = [compile_keyword(k) for k in config.EXCLUDE_KEYWORDS]
BOILERPLATE_RX = [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in config.BOILERPLATE_PATTERNS]


def tags_for(text, groups):
    return [name for name, patterns in groups.items() if any(p.search(text) for p in patterns)]


COMPANY_HOME = {company: continent for continent, names in config.COMPANY_HOME_CONTINENT.items()
                for company in names}


def continent_for(text, companies):
    """One continent, "Multi" if several, or "Not specified" if none.
    If no place is named, fall back to the home continent of companies mentioned."""
    text = re.sub(r"\bUS\$", "$", text)  # "US$5M" is a currency, not a place
    found = tags_for(text, CONTINENT_RX)
    if not found:
        found = sorted({COMPANY_HOME[c] for c in companies if c in COMPANY_HOME})
    if len(found) == 1:
        return found[0]
    return "Multi" if found else "Not specified"


def clean_text(raw):
    """Strip HTML tags, entities, boilerplate and extra spaces."""
    if not raw:
        return ""
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    for rx in BOILERPLATE_RX:
        text = rx.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def first_sentences(text, n=config.SNIPPET_SENTENCES, limit=config.SNIPPET_MAX_CHARS):
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“])", text)
    snippet = " ".join(sentences[:n]).strip()
    if len(snippet) > limit:
        snippet = snippet[:limit].rsplit(" ", 1)[0] + "…"
    return snippet


def normalize_title(title):
    t = title.lower()
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def google_news_url(query):
    q = urllib.parse.quote(f"{query} when:{config.DAYS_BACK}d")
    return f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"


def resolve_google_news_link(url):
    """Try to turn a news.google.com link into the publisher's link by following
    ordinary web redirects. Returns the original link if that doesn't work."""
    try:
        response = polite_get(url, allow_redirects=True)
        if "news.google.com" not in response.url and "google.com/sorry" not in response.url:
            return response.url
    except Exception:
        pass
    return url


# ----------------------------------------------------------------------------
#  Step 1: read the feeds
# ----------------------------------------------------------------------------
def read_feed(name, url, is_google, cutoff, report):
    try:
        response = polite_get(url)
        response.raise_for_status()
        feed = feedparser.parse(response.content)
        if not feed.entries:
            raise ValueError("feed has no articles (it may be the wrong address)")
    except Exception as exc:
        report.append((name, "FAILED", str(exc)[:120]))
        return []

    articles = []
    for entry in feed.entries:
        published = entry.get("published_parsed") or entry.get("updated_parsed")
        if not published:
            continue
        published = datetime.fromtimestamp(calendar.timegm(published), tz=timezone.utc)
        if published < cutoff:
            continue
        title = clean_text(entry.get("title", ""))
        source = name
        if is_google:
            # Google puts the outlet name in a <source> tag and at the end of the title.
            source = (entry.get("source") or {}).get("title") or "Google News"
            if title.endswith(" - " + source):
                title = title[: -len(" - " + source)]
        summary = clean_text(entry.get("summary", ""))
        # Google's "summary" is just the headline again, so ignore it.
        if is_google or normalize_title(summary).startswith(normalize_title(title)[:40]):
            summary = ""
        articles.append({
            "title": title,
            "link": entry.get("link", ""),
            "date": published,
            "sources": [source],
            "summary": summary,
            "via_google": is_google,
            "all_links": [entry.get("link", "")],
        })
    report.append((name, "OK", f"{len(feed.entries)} items, {len(articles)} from the last {config.DAYS_BACK} days"))
    return articles


# ----------------------------------------------------------------------------
#  Step 2: filter, merge duplicates
# ----------------------------------------------------------------------------
def is_excluded(title, summary):
    text = f"{title} {summary}"
    return any(rx.search(text) for rx in EXCLUDE_RX)


def is_relevant(text):
    return any(rx.search(text) for rx in RELEVANCE_RX) or bool(tags_for(text, SEGMENT_RX))


STOPWORDS = set("""packaging package packages company companies group with from that this into
their after amid over about will says said announces announced year years plant plants
industry market markets global new""".split())


def key_words(title):
    """Significant words of a headline, cut to 5 letters so 'acquire' = 'acquisition'."""
    return {w[:5] for w in normalize_title(title).split() if len(w) > 3 and w not in STOPWORDS}


def same_story(a, b):
    if SequenceMatcher(None, a["_key"], b["_key"]).ratio() >= config.DUPLICATE_SIMILARITY:
        return True
    shared = a["_words"] & b["_words"]
    smaller = min(len(a["_words"]), len(b["_words"])) or 1
    return len(shared) >= 3 and len(shared) / smaller >= 0.6


def merge_duplicates(articles):
    merged = []
    for art in sorted(articles, key=lambda a: a["via_google"]):  # direct feeds first
        art["_key"] = normalize_title(art["title"])
        art["_words"] = key_words(art["title"])
        for existing in merged:
            if art["link"] == existing["link"] or same_story(art, existing):
                for s in art["sources"]:
                    if s not in existing["sources"]:
                        existing["sources"].append(s)
                existing["all_links"].extend(art["all_links"])
                if len(art["summary"]) > len(existing["summary"]):
                    existing["summary"] = art["summary"]
                existing["date"] = max(existing["date"], art["date"])
                break
        else:
            merged.append(art)
    return merged


# ----------------------------------------------------------------------------
#  Step 3: snippets
# ----------------------------------------------------------------------------
def fetch_article_text(url):
    try:
        response = polite_get(url)
        response.raise_for_status()
        return clean_text(trafilatura.extract(response.text, include_comments=False, include_tables=False) or "")
    except Exception:
        return ""


# ----------------------------------------------------------------------------
#  Step 4: memory between runs
#  seen_links.json maps each link to the day it was first seen. An article is
#  "new" if it was first seen today, so re-running on the same day keeps badges.
# ----------------------------------------------------------------------------
def load_seen():
    try:
        data = json.loads(SEEN_FILE.read_text())
    except Exception:
        return {}
    if isinstance(data, list):  # older format: plain list of links
        return {link: "2000-01-01" for link in data}
    return data


def save_seen(seen, today):
    keep_after = (today - timedelta(days=config.REMEMBER_LINKS_DAYS)).isoformat()
    seen = {link: day for link, day in seen.items() if day >= keep_after}
    SEEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    SEEN_FILE.write_text(json.dumps(seen, indent=0, sort_keys=True))


# ----------------------------------------------------------------------------
#  Step 5: website data files
#    docs/data/archive/YYYY-MM-DD.json  one file per day
#    docs/data/index.json               list of available days + last updated
# ----------------------------------------------------------------------------
def write_site_data(articles, report, today, now):
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    day_data = {
        "date": today.isoformat(),
        "last_updated": now.isoformat(timespec="minutes"),
        "days_back": config.DAYS_BACK,
        "categories": list(config.CATEGORIES) + ["Other"],
        "segments": list(config.SEGMENTS) + ["Other"],
        "continents": CONTINENT_NAMES,
        "feeds": [{"name": n, "status": st, "details": d} for n, st, d in report],
        "articles": [{
            "title": a["title"],
            "link": a["link"],
            "sources": a["sources"],
            "date": a["date"].astimezone(LOCAL_TZ).date().isoformat(),
            "categories": a["categories"],
            "segments": a["segments"],
            "companies": a["companies"],
            "continent": a["continent"],
            "snippet": a["snippet"],
            "new": a["new"],
        } for a in articles],
    }
    (ARCHIVE_DIR / f"{today.isoformat()}.json").write_text(json.dumps(day_data, ensure_ascii=False, indent=1))

    # Rolling history: delete days older than ARCHIVE_DAYS.
    oldest = today - timedelta(days=config.ARCHIVE_DAYS - 1)
    days = []
    for f in ARCHIVE_DIR.glob("*.json"):
        try:
            day = date.fromisoformat(f.stem)
        except ValueError:
            continue
        if day < oldest:
            f.unlink()
        else:
            days.append(f.stem)
    index = {"last_updated": now.isoformat(timespec="minutes"), "days": sorted(days, reverse=True)}
    (SITE_DATA_DIR / "index.json").write_text(json.dumps(index, indent=1))


# ----------------------------------------------------------------------------
#  Main
# ----------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Collect recent packaging industry news for the website.")
    parser.add_argument("--samples", type=int, default=0, help="also print this many sample articles with their tags")
    args = parser.parse_args()

    now = datetime.now(LOCAL_TZ)
    today = now.date()
    cutoff = datetime.now(timezone.utc) - timedelta(days=config.DAYS_BACK)
    report = []

    print("Reading feeds...")
    articles = []
    for name, url in config.FEEDS:
        articles += read_feed(name, url, False, cutoff, report)
        print(f"  {report[-1][1]:6}  {name}")
    for query in config.GOOGLE_NEWS_SEARCHES:
        name = f"Google News: {query}"
        articles += read_feed(name, google_news_url(query), True, cutoff, report)
        print(f"  {report[-1][1]:6}  {name}")

    total_found = len(articles)
    articles = [a for a in articles if not is_excluded(a["title"], a["summary"])]
    excluded = total_found - len(articles)

    # Quick relevance pass on headline + summary before doing slow work.
    # Google items have no summary, so they get a second chance after fetching.
    articles = [a for a in articles if a["via_google"] or is_relevant(f"{a['title']} {a['summary']}")]
    articles = merge_duplicates(articles)

    print(f"\nGetting snippets for {len(articles)} stories...")
    fetches = resolved = fetch_failures = 0
    for a in articles:
        if a["via_google"] and config.RESOLVE_GOOGLE_NEWS_LINKS and "news.google.com" in a["link"]:
            real = resolve_google_news_link(a["link"])
            if real != a["link"]:
                a["all_links"].append(real)
                a["link"] = real
                resolved += 1
        text = a["summary"]
        if (len(text) < config.MIN_SNIPPET_LENGTH and fetches < config.MAX_ARTICLE_FETCHES
                and "news.google.com" not in a["link"]):
            fetches += 1
            fetched = fetch_article_text(a["link"])
            if fetched:
                text = fetched
            else:
                fetch_failures += 1
        a["snippet"] = first_sentences(text)

    # Final relevance check and tagging, now that we have snippets.
    kept = []
    for a in articles:
        text = f"{a['title']} {a['snippet']}"
        if not is_relevant(text) or is_excluded(a["title"], a["snippet"]):
            continue
        a["categories"] = tags_for(text, CATEGORY_RX) or ["Other"]
        a["segments"] = tags_for(text, SEGMENT_RX) or ["Other"]
        a["companies"] = tags_for(text, COMPANY_RX)
        a["continent"] = continent_for(text, a["companies"])
        kept.append(a)
    articles = sorted(kept, key=lambda a: a["date"], reverse=True)

    seen = load_seen()
    today_str = today.isoformat()
    for a in articles:
        first_seen = min((seen.get(link, today_str) for link in a["all_links"]), default=today_str)
        a["new"] = first_seen >= today_str
        for link in a["all_links"]:
            seen.setdefault(link, today_str)
    save_seen(seen, today)
    write_site_data(articles, report, today, now)

    # ---------------- Summary ----------------
    ok = [r for r in report if r[1] == "OK"]
    failed = [r for r in report if r[1] != "OK"]
    print("\n" + "=" * 70)
    print(f"Feeds working: {len(ok)} of {len(report)}")
    for name, _, detail in ok:
        print(f"  OK      {name}: {detail}")
    for name, _, detail in failed:
        print(f"  FAILED  {name}: {detail}")
    print(f"\nArticles found in date range: {total_found}  |  removed by exclude list: {excluded}")
    print(f"Stories after relevance filter and merging duplicates: {len(articles)}  "
          f"(NEW today: {sum(a['new'] for a in articles)})")
    print(f"Google News links resolved: {resolved}  |  articles opened for snippets: {fetches} "
          f"({fetch_failures} could not be read)")

    print("\nArticles per continent:")
    for n in CONTINENT_NAMES:
        print(f"  {sum(a['continent'] == n for a in articles):4}  {n}")

    for label, key, names in (("news category", "categories", list(config.CATEGORIES) + ["Other"]),
                              ("packaging segment", "segments", list(config.SEGMENTS) + ["Other"])):
        print(f"\nArticles per {label}:")
        for n in names:
            print(f"  {sum(n in a[key] for a in articles):4}  {n}")

    if args.samples:
        print(f"\n{args.samples} sample articles:")
        step = max(1, len(articles) // args.samples)
        for a in articles[::step][: args.samples]:
            print(f"\n- {a['title']}  ({'; '.join(a['sources'])}, {a['date']:%b %d})")
            print(f"  Continent: {a['continent']} | Category: {'; '.join(a['categories'])} | Segment: {'; '.join(a['segments'])}"
                  f" | Companies: {'; '.join(a['companies']) or '-'}")

    print(f"\nSaved website data for {today_str} in {SITE_DATA_DIR.relative_to(PROJECT_DIR)}/")


if __name__ == "__main__":
    sys.exit(main())
