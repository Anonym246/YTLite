#!/usr/bin/env python3
"""Kuriodexploit Trend-Scraper.

Sammelt kuriose, oeffentlich zugaengliche Themen aus Reddit, Hacker News,
RSS-Feeds und der Google-News-Suche, bewertet sie fuer YouTube Shorts und
schreibt out/trends_YYYY-MM-DD.json sowie out/trends_YYYY-MM-DD.md.

Nur Standardbibliothek; `requests` und `feedparser` werden genutzt, wenn
sie installiert sind. Python 3.10+.
"""

from __future__ import annotations

import argparse
import difflib
import email.utils
import html
import json
import math
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

try:  # optional
    import requests  # type: ignore
except ImportError:  # pragma: no cover
    requests = None

try:  # optional
    import feedparser  # type: ignore
except ImportError:  # pragma: no cover
    feedparser = None

SCRIPT_DIR = Path(__file__).resolve().parent
USER_AGENT = "KuriodexTrendBot/1.0 (+YouTube Shorts research; contact via channel Kuriodexploit)"
TIMEOUT = 15
MIN_INTERVAL_PER_HOST = 1.0  # Sekunden

# --------------------------------------------------------------------------
# Quellen
# --------------------------------------------------------------------------

SUBREDDITS = ["todayilearned", "space", "science", "interestingasfuck", "LifeProTips"]

RSS_FEEDS = {
    "phys.org": "https://phys.org/rss-feed/",
    "ScienceDaily": "https://www.sciencedaily.com/rss/top/science.xml",
    "ScienceDaily Strange": "https://www.sciencedaily.com/rss/strange_offbeat.xml",
    "NASA News": "https://www.nasa.gov/news-release/feed/",
    "Smithsonian Smart News": "https://www.smithsonianmag.com/rss/smart-news/",
}

GNEWS_QUERIES = [
    '"scientists discover"',
    '"first ever"',
    '"record broken"',
    '"never seen before"',
    '"oldest known"',
]
GNEWS_URL = "https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"

# --------------------------------------------------------------------------
# Scoring-Woerter
# --------------------------------------------------------------------------

CURIOSITY_WORDS = [
    "first", "never", "record", "secret", "hidden", "discovered", "discover",
    "accidentally", "billion", "oldest", "mystery", "mysterious", "strange",
    "weird", "bizarre", "unknown", "largest", "smallest", "rare", "ancient",
    "surprising", "unexpected", "impossible", "trillion", "million years",
]

NICHE_WORDS = {
    "Weltraum": ["space", "nasa", "planet", "asteroid", "comet", "galaxy", "star",
                 "mars", "moon", "jupiter", "saturn", "black hole", "telescope",
                 "orbit", "astronaut", "universe", "solar", "webb", "exoplanet"],
    "Tiere": ["animal", "species", "bird", "fish", "shark", "whale", "insect",
              "spider", "octopus", "dinosaur", "fossil", "creature", "frog", "ant",
              "bee", "snake", "dog", "cat", "mammal", "reptile", "bacteria"],
    "Wissenschaft": ["scientists", "study", "researchers", "physics", "chemistry",
                     "brain", "dna", "gene", "quantum", "ocean", "volcano",
                     "earthquake", "climate", "archaeologist", "archaeology", "evolution", "cell"],
    "Tech/Privacy": ["privacy", "tracking", "hack", "encryption", "ai ", "robot",
                     "chip", "software", "data", "password", "camera", "battery",
                     "smartphone", "algorithm", "surveillance", "open source"],
    "Alltag": ["lpt", "trick", "tip", "hack:", "save money", "cleaning", "kitchen",
               "food", "sleep", "habit", "life pro tip"],
}

MALUS_WORDS = [
    # Politik
    "trump", "biden", "harris", "election", "senate", "congress", "republican",
    "democrat", "parliament", "president", "minister", "putin", "politics", "political",
    "vote", "tariff", "white house", "campaign",
    # Krieg / Gewalt
    "war", "ukraine", "gaza", "israel", "hamas", "missile", "military", "army",
    "bomb", "shooting", "terror", "invasion", "troops", "airstrike",
    # Promi / Gossip
    "celebrity", "kardashian", "taylor swift", "divorce", "dating", "rapper",
    "oscars", "grammy", "royal family", "influencer",
    # Todesfaelle
    "dies", "died", "dead", "death", "killed", "murder", "obituary", "funeral",
    "suicide", "fatal", "passed away",
]

WHY_TEMPLATES = [
    ("record", "Ein Rekord liefert eine starke Zahl fuer die ersten zwei Sekunden."),
    ("first", "\"Zum ersten Mal\" ist ein klarer Hook mit Neuigkeitswert."),
    ("never", "\"Noch nie gesehen\" weckt sofort Neugier im Hook."),
    ("oldest", "Das Aelteste seiner Art laesst sich mit einem Zeitvergleich visualisieren."),
    ("billion", "Eine riesige Zahl laesst sich gut mit einem Groessenvergleich zeigen."),
    ("accidentally", "Eine Zufallsentdeckung ist eine kleine Geschichte mit Wendung."),
    ("secret", "Ein Geheimnis erzeugt eine Wissensluecke, die der Short schliesst."),
    ("hidden", "Etwas Verborgenes laesst sich als Aufdeckung inszenieren."),
    ("discover", "Eine frische Entdeckung wirkt aktuell und teilbar."),
    ("mystery", "Ein Raetsel haelt Zuschauer bis zur Aufloesung am Ball."),
]

CATEGORY_WHY = {
    "Weltraum": "Weltraumthema mit starken Bildern, ideal fuer B-Roll und Grafiken.",
    "Tiere": "Tierthema funktioniert visuell und wird gern geteilt.",
    "Wissenschaft": "Ueberraschende Forschung laesst sich in 30 Sekunden erklaeren.",
    "Tech/Privacy": "Tech-Aha-Moment mit direktem Bezug zum eigenen Handy oder PC.",
    "Alltag": "Praktischer Trick, den Zuschauer sofort ausprobieren koennen.",
}


# --------------------------------------------------------------------------
# Datenmodell
# --------------------------------------------------------------------------

@dataclass
class Item:
    title: str
    url: str
    source: str            # Anzeigename, z.B. "reddit/r/space"
    source_group: str      # Gruppe fuer die Normalisierung
    published: float       # Unix-Zeit UTC
    upvotes: int = 0
    comments: int = 0
    summary: str = ""
    feed_rank: int = 0     # Position im Feed (0 = oben)
    feed_size: int = 1
    # vom Scoring gefuellt
    engagement: float = 0.0
    freshness: float = 0.0
    bonus: float = 0.0
    malus: float = 0.0
    score: float = 0.0
    age_hours: float = 0.0
    category: str = "Allgemein"
    matched: list[str] = field(default_factory=list)
    also_in: list[str] = field(default_factory=list)
    why_short: str = ""


# --------------------------------------------------------------------------
# HTTP mit Rate-Limit pro Host
# --------------------------------------------------------------------------

_last_request: dict[str, float] = {}


def _throttle(url: str) -> None:
    host = urllib.parse.urlparse(url).netloc.lower()
    now = time.monotonic()
    wait = _last_request.get(host, -1e9) + MIN_INTERVAL_PER_HOST - now
    if wait > 0:
        time.sleep(wait)
    _last_request[host] = time.monotonic()


def _get_once(url: str) -> bytes:
    _throttle(url)
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    if requests is not None:
        resp = requests.get(url, headers=headers, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.content
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:  # noqa: S310
        return resp.read()


def _status_and_retry_after(exc: Exception) -> tuple[int | None, str | None]:
    resp = getattr(exc, "response", None)  # requests
    if resp is not None:
        return resp.status_code, resp.headers.get("Retry-After")
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code, exc.headers.get("Retry-After")
    return None, None


def http_get(url: str) -> bytes:
    """GET mit eigenem User-Agent, 15 s Timeout und max. 1 Request/s pro Host.

    Bei 429/503 wird genau einmal nach einer Pause (Retry-After, max. 30 s) erneut versucht.
    """
    try:
        return _get_once(url)
    except Exception as exc:
        status, retry_after = _status_and_retry_after(exc)
        if status not in (429, 503):
            raise
        try:
            wait = min(30.0, float(retry_after)) if retry_after else 10.0
        except ValueError:
            wait = 10.0
        print(f"  [{status}] {urllib.parse.urlparse(url).netloc}: warte {wait:.0f} s und versuche es einmal erneut",
              file=sys.stderr)
        time.sleep(wait)
        return _get_once(url)


def http_json(url: str):
    return json.loads(http_get(url).decode("utf-8"))


# --------------------------------------------------------------------------
# Hilfsfunktionen
# --------------------------------------------------------------------------

def clean_text(text: str, limit: int = 300) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def parse_date(value: str | None) -> float | None:
    if not value:
        return None
    value = value.strip()
    try:
        dt = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        dt = None
    if dt is None:
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def parse_feed_etree(data: bytes) -> list[dict]:
    """Minimaler RSS-2.0/Atom-Parser als Ersatz fuer feedparser."""
    root = ET.fromstring(data)
    entries = []
    for el in root.iter():
        if _local(el.tag) not in ("item", "entry"):
            continue
        e: dict = {"title": "", "link": "", "summary": "", "date": None}
        for child in el:
            name = _local(child.tag)
            text = (child.text or "").strip()
            if name == "title":
                e["title"] = text
            elif name == "link":
                href = child.attrib.get("href")
                if href and child.attrib.get("rel", "alternate") == "alternate":
                    e["link"] = href
                elif text and not e["link"]:
                    e["link"] = text
            elif name in ("description", "summary", "content", "encoded") and not e["summary"]:
                e["summary"] = text
            elif name in ("pubdate", "published", "updated", "date") and not e["date"]:
                e["date"] = text
        entries.append(e)
    return entries


def parse_feed(data: bytes) -> list[dict]:
    if feedparser is not None:
        parsed = feedparser.parse(data)
        out = []
        for en in parsed.entries:
            ts = None
            for key in ("published_parsed", "updated_parsed"):
                st = en.get(key)
                if st:
                    ts = datetime(*st[:6], tzinfo=timezone.utc).timestamp()
                    break
            out.append({
                "title": en.get("title", ""),
                "link": en.get("link", ""),
                "summary": en.get("summary", ""),
                "ts": ts,
            })
        if out:
            return out
    out = []
    for e in parse_feed_etree(data):
        e["ts"] = parse_date(e.pop("date"))
        out.append(e)
    return out


# --------------------------------------------------------------------------
# Fetcher
# --------------------------------------------------------------------------

def fetch_reddit(sub: str, limit: int = 50) -> list[Item]:
    url = f"https://www.reddit.com/r/{sub}/top.json?t=day&limit={limit}"
    try:
        data = http_json(url)
    except Exception as exc:
        # Fallback: Reddit-RSS (ohne Upvotes) falls JSON gesperrt ist
        try:
            feed = parse_feed(http_get(f"https://www.reddit.com/r/{sub}/top/.rss?t=day"))
        except Exception:
            raise exc from None
        return _items_from_feed(feed, f"reddit/r/{sub}", f"reddit/{sub}")
    items = []
    children = data.get("data", {}).get("children", [])
    for i, ch in enumerate(children):
        d = ch.get("data", {})
        if d.get("stickied") or d.get("over_18"):
            continue
        items.append(Item(
            title=clean_text(d.get("title", ""), 400),
            url="https://www.reddit.com" + d.get("permalink", ""),
            source=f"reddit/r/{sub}",
            source_group=f"reddit/{sub}",
            published=float(d.get("created_utc", time.time())),
            upvotes=int(d.get("ups", 0)),
            comments=int(d.get("num_comments", 0)),
            summary=clean_text(d.get("selftext", "") or d.get("url", "")),
            feed_rank=i,
            feed_size=len(children),
        ))
    return items


def fetch_hn(limit: int = 40) -> list[Item]:
    ids = http_json("https://hacker-news.firebaseio.com/v0/topstories.json")[:limit]
    items = []
    for i, story_id in enumerate(ids):
        try:
            d = http_json(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json")
        except Exception as exc:
            print(f"  [hn] Item {story_id} uebersprungen: {exc}", file=sys.stderr)
            continue
        if not d or d.get("type") != "story" or d.get("dead") or d.get("deleted"):
            continue
        items.append(Item(
            title=clean_text(d.get("title", ""), 400),
            url=d.get("url") or f"https://news.ycombinator.com/item?id={story_id}",
            source="hackernews",
            source_group="hackernews",
            published=float(d.get("time", time.time())),
            upvotes=int(d.get("score", 0)),
            comments=int(d.get("descendants", 0) or 0),
            summary=f"https://news.ycombinator.com/item?id={story_id}",
            feed_rank=i,
            feed_size=len(ids),
        ))
    return items


def _items_from_feed(entries: list[dict], source: str, group: str) -> list[Item]:
    items = []
    n = max(len(entries), 1)
    for i, e in enumerate(entries):
        title = clean_text(e.get("title", ""), 400)
        if not title:
            continue
        items.append(Item(
            title=title,
            url=(e.get("link") or "").strip(),
            source=source,
            source_group=group,
            published=e.get("ts") or time.time(),
            summary=clean_text(e.get("summary", "")),
            feed_rank=i,
            feed_size=n,
        ))
    return items


def fetch_rss(name: str, url: str) -> list[Item]:
    return _items_from_feed(parse_feed(http_get(url)), f"rss/{name}", f"rss/{name}")


def fetch_gnews(query: str) -> list[Item]:
    url = GNEWS_URL.format(q=urllib.parse.quote_plus(query))
    items = _items_from_feed(parse_feed(http_get(url)), f"gnews/{query.strip(chr(34))}", "gnews")
    for it in items:
        # Google haengt " - Quelle" an den Titel
        it.title = re.sub(r"\s+-\s+[^-]{2,60}$", "", it.title)
    return items


# --------------------------------------------------------------------------
# Scoring, Dedupe, Covered-Filter
# --------------------------------------------------------------------------

def _contains(text: str, word: str) -> bool:
    word = word.lower()
    if not word.isalnum():
        return word in text  # Phrasen wie "black hole" oder "hack:"
    return re.search(r"\b" + re.escape(word) + r"(s|es|ed|ing)?\b", text) is not None


def keyword_hits(text: str, words: list[str]) -> list[str]:
    low = text.lower()
    return [w for w in words if _contains(low, w)]


def malus_hits(text: str) -> list[str]:
    low = text.lower()
    return [w for w in MALUS_WORDS if re.search(r"\b" + re.escape(w) + r"\b", low)]


def categorize(text: str) -> tuple[str, int]:
    low = text.lower()
    best, best_n = "Allgemein", 0
    for cat, words in NICHE_WORDS.items():
        n = sum(1 for w in words if _contains(low, w))
        if n > best_n:
            best, best_n = cat, n
    return best, best_n


def why_short(item: Item) -> str:
    for kw, sentence in WHY_TEMPLATES:
        if any(m.startswith(kw) for m in item.matched):
            return sentence
    if item.category in CATEGORY_WHY:
        return CATEGORY_WHY[item.category]
    if item.engagement > 0.7:
        return "Viel Engagement in der Quelle zeigt, dass das Thema gerade Leute packt."
    return "Ungewoehnliche Meldung, die sich als schneller Aha-Moment erzaehlen laesst."


def score_items(items: list[Item], now: float | None = None) -> list[Item]:
    now = now or time.time()
    # Engagement pro Quellgruppe normalisieren (log-skaliert, 0..1)
    raw: dict[str, list[float]] = {}
    for it in items:
        raw.setdefault(it.source_group, []).append(math.log1p(it.upvotes + 2 * it.comments))
    max_raw = {g: max(v) for g, v in raw.items()}
    for it in items:
        m = max_raw.get(it.source_group, 0.0)
        if m > 0:
            it.engagement = math.log1p(it.upvotes + 2 * it.comments) / m
        else:
            # Feeds ohne Zahlen: Position im Feed als schwaches Signal (0.2..0.5)
            it.engagement = 0.5 - 0.3 * (it.feed_rank / max(it.feed_size - 1, 1))
        it.age_hours = max(0.0, (now - it.published) / 3600)
        it.freshness = math.exp(-it.age_hours / 24)

        text = f"{it.title} {it.summary}"
        title_hits = keyword_hits(it.title, CURIOSITY_WORDS)
        it.matched = title_hits
        it.category, niche_n = categorize(text)
        it.bonus = min(0.45, 0.15 * len(title_hits)) + min(0.2, 0.07 * niche_n)
        bad = malus_hits(text)
        it.malus = min(1.2, 0.4 * len(bad))
        if bad:
            it.matched = it.matched + [f"-{b}" for b in bad]
        it.score = round(100 * (0.45 * it.engagement + 0.25 * it.freshness + it.bonus - it.malus), 1)
        it.why_short = why_short(it)
    return sorted(items, key=lambda x: x.score, reverse=True)


def normalize_title(title: str) -> str:
    t = title.lower()
    t = re.sub(r"^(til|today i learned)( that| about| of)?[:,]?\s*", "", t)
    t = re.sub(r"^(lpt|life pro tip)[:,]?\s*", "", t)
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


GENERIC_WORDS = set("""
a an the of in on at to for from with and or but is are was were be been may might can could
will would has have had this that these those it its their our we you they he she new first
scientists researchers study discover discovers discovered discovery find finds found reveal
reveals revealed world worlds oldest known never seen before ever record years year million
billion just how why what when where who after over into about more most than like says said
""".split())


def content_tokens(title: str) -> set[str]:
    toks = set()
    for t in normalize_title(title).split():
        if len(t) < 3 or t in GENERIC_WORDS:
            continue
        toks.add(t[:-1] if t.endswith("s") and len(t) > 4 else t)
    return toks


def is_similar(a: str, b: str, threshold: float = 0.8) -> bool:
    """difflib ratio > threshold, zusaetzlich gleiche Story mit anderer Formulierung."""
    na, nb = normalize_title(a), normalize_title(b)
    if difflib.SequenceMatcher(None, na, nb).ratio() > threshold:
        return True
    ta, tb = content_tokens(a), content_tokens(b)
    shared = ta & tb
    return len(shared) >= 3 and len(shared) / max(min(len(ta), len(tb)), 1) >= 0.6


def dedupe(items: list[Item], threshold: float = 0.8) -> list[Item]:
    """Behaelt pro aehnlichem Titel (difflib ratio > threshold) das beste Item."""
    kept: list[tuple[str, Item]] = []
    for it in sorted(items, key=lambda x: x.score, reverse=True):
        dup = None
        for _, k in kept:
            if is_similar(it.title, k.title, threshold):
                dup = k
                break
        if dup is None:
            kept.append((it.title, it))
        elif it.source not in dup.also_in and it.source != dup.source:
            dup.also_in.append(it.source)
    return [k for _, k in kept]


def load_covered(path: Path) -> list[str]:
    if not path or not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip().lower()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def is_covered(item: Item, covered: list[str]) -> str | None:
    text = f" {normalize_title(item.title)} {normalize_title(item.summary)} "
    words = set(text.split())
    for kw in covered:
        tokens = normalize_title(kw).split()
        if not tokens:
            continue
        # Stichwort gilt als behandelt, wenn alle Woerter vorkommen (Plural-s erlaubt)
        if all(tok in words or tok + "s" in words or tok + "es" in words for tok in tokens):
            return kw
    return None


def filter_covered(items: list[Item], covered: list[str]) -> tuple[list[Item], list[tuple[str, str]]]:
    kept, dropped = [], []
    for it in items:
        hit = is_covered(it, covered)
        if hit:
            dropped.append((hit, it.title))
        else:
            kept.append(it)
    return kept, dropped


# --------------------------------------------------------------------------
# Ausgabe
# --------------------------------------------------------------------------

def fmt_age(hours: float) -> str:
    if hours < 1:
        return f"{int(hours * 60)} min"
    if hours < 48:
        return f"{hours:.0f} h"
    return f"{hours / 24:.1f} d"


def write_outputs(top: list[Item], stats: dict, out_dir: Path, date_str: str, meta: dict) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    jpath = out_dir / f"trends_{date_str}.json"
    mpath = out_dir / f"trends_{date_str}.md"
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        **meta,
        "source_stats": stats,
        "items": [
            {k: v for k, v in asdict(it).items() if k not in ("feed_rank", "feed_size")}
            | {"rank": i + 1, "age": fmt_age(it.age_hours)}
            for i, it in enumerate(top)
        ],
    }
    jpath.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        f"# Kuriodexploit Trends {date_str}",
        "",
        f"Erstellt: {payload['generated_at']} | Zeitfenster: {meta['hours']} h | "
        f"Items gesamt: {meta['total_items']} | nach Filter: {meta['after_filter']}",
        "",
    ]
    for i, it in enumerate(top, 1):
        extra = f" (auch: {', '.join(it.also_in)})" if it.also_in else ""
        lines += [
            f"## {i}. {it.title}",
            "",
            f"* Quelle: {it.source}{extra}",
            f"* Link: {it.url}",
            f"* Score: {it.score} | Alter: {fmt_age(it.age_hours)} | Kategorie: {it.category}"
            + (f" | Upvotes/Punkte: {it.upvotes}, Kommentare: {it.comments}" if it.upvotes else ""),
            f"* Warum ein Short: {it.why_short}",
            "",
        ]
    lines += ["## Quellen-Statistik", "", "| Quelle | Status | Items |", "|---|---|---|"]
    for name, s in stats.items():
        lines.append(f"| {name} | {s['status']} | {s['items']} |")
    mpath.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return jpath, mpath


# --------------------------------------------------------------------------
# Optional: Claude-Ideen
# --------------------------------------------------------------------------

def claude_ideas(top: list[Item], out_dir: Path, date_str: str) -> Path | None:
    try:
        import anthropic  # type: ignore
    except ImportError:
        print("[claude] Paket 'anthropic' fehlt (pip install anthropic). Uebersprungen.")
        return None

    listing = "\n".join(
        f"{i}. {it.title} | {it.source} | {it.url} | Score {it.score}"
        for i, it in enumerate(top, 1)
    )
    prompt = (
        "You write for the YouTube Shorts channel 'Kuriodexploit' (curious facts, science, "
        "space, animals, tech/privacy, legal everyday tricks). From the trending items below, "
        "pick the 5 best ideas for 30-45 second Shorts. For each idea give: the item number, "
        "a working title, an English hook (max 12 words, first 2 seconds), an English script "
        "of about 90-110 words, 3 visual/B-roll suggestions and one note on what fact must be "
        "verified before publishing. Avoid politics, war, celebrity gossip and deaths. "
        "Do not invent facts beyond what the headline supports; flag uncertainty.\n\n"
        f"Trending items:\n{listing}"
    )

    client = anthropic.Anthropic()  # nutzt ANTHROPIC_API_KEY oder `ant auth login`
    try:
        response = client.beta.messages.create(
            model="claude-opus-5-5",
            max_tokens=16000,
            thinking={"type": "adaptive"},
            output_config={"effort": "low"},
            # Bei einer Sicherheits-Ablehnung springt serverseitig ein Ersatzmodell ein
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{"role": "user", "content": prompt}],
        )
    except TypeError as exc:
        if "authentication" in str(exc).lower():
            print("[claude] Kein API-Key gefunden. Setze ANTHROPIC_API_KEY oder fuehre "
                  "`ant auth login` aus. Claude-Schritt uebersprungen.")
            return None
        raise
    except anthropic.AuthenticationError:
        print("[claude] API-Key ungueltig. Claude-Schritt uebersprungen.")
        return None
    except anthropic.RateLimitError:
        print("[claude] Rate-Limit erreicht. Spaeter erneut versuchen. Uebersprungen.")
        return None
    except anthropic.APIStatusError as exc:
        print(f"[claude] API-Fehler {exc.status_code}: {exc.message}. Uebersprungen.")
        return None
    except anthropic.APIConnectionError as exc:
        print(f"[claude] Keine Verbindung zur API: {exc}. Uebersprungen.")
        return None

    if response.stop_reason == "refusal":
        cat = getattr(response.stop_details, "category", None) if response.stop_details else None
        print(f"[claude] Anfrage abgelehnt (Kategorie: {cat}). Uebersprungen.")
        return None
    if response.stop_reason not in ("end_turn", "max_tokens"):
        print(f"[claude] Unerwarteter stop_reason: {response.stop_reason}. Uebersprungen.")
        return None

    text = "\n".join(b.text for b in response.content if b.type == "text").strip()
    if response.stop_reason == "max_tokens":
        text += "\n\n_(Antwort wegen max_tokens abgeschnitten)_"
    path = out_dir / f"ideas_{date_str}.md"
    path.write_text(f"# Shorts-Ideen {date_str} (Claude)\n\n{text}\n", encoding="utf-8")
    return path


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def collect(sources: set[str], hn_limit: int) -> tuple[list[Item], dict]:
    jobs = []
    if "reddit" in sources:
        jobs += [(f"reddit/r/{s}", lambda s=s: fetch_reddit(s)) for s in SUBREDDITS]
    if "hn" in sources:
        jobs.append(("hackernews", lambda: fetch_hn(hn_limit)))
    if "rss" in sources:
        jobs += [(f"rss/{n}", lambda n=n, u=u: fetch_rss(n, u)) for n, u in RSS_FEEDS.items()]
    if "gnews" in sources:
        jobs += [(f"gnews/{q.strip(chr(34))}", lambda q=q: fetch_gnews(q)) for q in GNEWS_QUERIES]

    all_items: list[Item] = []
    stats: dict[str, dict] = {}
    for name, fn in jobs:
        t0 = time.monotonic()
        try:
            got = fn()
            stats[name] = {"status": "ok", "items": len(got)}
            all_items += got
            print(f"  ok    {name:<38} {len(got):>4} Items ({time.monotonic() - t0:.1f} s)")
        except Exception as exc:  # eine kaputte Quelle bricht den Lauf nicht ab
            msg = f"{type(exc).__name__}: {str(exc)[:120]}"
            if name.startswith("reddit") and "403" in msg:
                msg += " | Reddit sperrt oft Cloud-, Server- und VPN-IPs, vom Heim-PC meist ok"
            stats[name] = {"status": f"Fehler ({msg})", "items": 0}
            print(f"  FEHL  {name:<38} {msg}")
    return all_items, stats


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Trend-Scraper fuer den Shorts-Kanal Kuriodexploit")
    ap.add_argument("--top", type=int, default=30, help="Anzahl Top-Themen (Standard 30)")
    ap.add_argument("--hours", type=float, default=48, help="Nur Items juenger als H Stunden (Standard 48)")
    ap.add_argument("--sources", default="reddit,hn,rss,gnews",
                    help="Kommagetrennt: reddit,hn,rss,gnews")
    ap.add_argument("--covered", default=str(SCRIPT_DIR / "covered.txt"),
                    help="Datei mit bereits behandelten Stichworten")
    ap.add_argument("--out", default=str(SCRIPT_DIR / "out"), help="Ausgabeordner")
    ap.add_argument("--hn-limit", type=int, default=40, help="Wie viele HN-Topstories laden")
    ap.add_argument("--claude", action="store_true", help="Top-Themen an Claude schicken (5 Ideen)")
    args = ap.parse_args(argv)

    sources = {s.strip().lower() for s in args.sources.split(",") if s.strip()}
    unknown = sources - {"reddit", "hn", "rss", "gnews"}
    if unknown:
        ap.error(f"Unbekannte Quelle(n): {', '.join(sorted(unknown))}")

    print(f"Kuriodex Trend-Scraper | requests={'ja' if requests else 'nein'} "
          f"| feedparser={'ja' if feedparser else 'nein'}")
    items, stats = collect(sources, args.hn_limit)
    total = len(items)

    now = time.time()
    items = [it for it in items if (now - it.published) / 3600 <= args.hours]
    in_window = len(items)
    items = score_items(items, now)
    items = dedupe(items)
    covered_path = Path(args.covered)
    covered = load_covered(covered_path)
    items, dropped = filter_covered(items, covered)
    items = [it for it in items if it.malus == 0 or it.score > 0]
    top = items[: args.top]

    date_str = datetime.now().strftime("%Y-%m-%d")
    out_dir = Path(args.out)
    meta = {
        "hours": args.hours,
        "sources": sorted(sources),
        "total_items": total,
        "in_window": in_window,
        "after_filter": len(items),
        "covered_file": str(covered_path),
        "covered_dropped": [{"keyword": k, "title": t} for k, t in dropped],
    }
    jpath, mpath = write_outputs(top, stats, out_dir, date_str, meta)

    print("\nStatistik pro Quelle:")
    for name, s in stats.items():
        print(f"  {name:<40} {s['items']:>4}  {s['status']}")
    ok = sum(1 for s in stats.values() if s["status"] == "ok")
    print(f"\n{ok}/{len(stats)} Quellen ok | {total} Items | {in_window} im Zeitfenster | "
          f"{len(dropped)} als behandelt gefiltert | {len(items)} nach Dedupe/Filter")
    print(f"Geschrieben: {jpath}\n             {mpath}")
    print("\nTop 5:")
    for i, it in enumerate(top[:5], 1):
        print(f"  {i}. [{it.score}] {it.title} ({it.source})")

    if args.claude:
        p = claude_ideas(top, out_dir, date_str)
        if p:
            print(f"\nClaude-Ideen: {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
