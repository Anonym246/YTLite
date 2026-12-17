# Kuriodex Trend-Scraper

Sammelt jeden Tag kuriose Themen für den Shorts-Kanal **Kuriodexploit** (kuriose Fakten, Wissenschaft, Weltraum, Tiere, Tech und Privacy, legale Alltags-Tricks) und macht daraus eine sortierte Liste mit den besten Kandidaten.

## Was es macht

1. **Sammeln** aus öffentlichen Quellen ohne Login und ohne API-Key:
   * Reddit JSON: r/todayilearned, r/space, r/science, r/interestingasfuck, r/LifeProTips (Top des Tages)
   * Hacker News: Topstories plus Einzel-Items über die offizielle Firebase-API
   * RSS: phys.org, ScienceDaily (Top Science und Strange & Offbeat), NASA News Releases, Smithsonian Smart News
   * Google News RSS Suche: "scientists discover", "first ever", "record broken", "never seen before", "oldest known"
2. **Höflich bleiben**: eigener User-Agent `KuriodexTrendBot/1.0`, 15 Sekunden Timeout, höchstens 1 Anfrage pro Sekunde pro Host.
3. **Robust**: Jede Quelle läuft in einem eigenen try/except. Fällt eine Quelle aus, läuft der Rest weiter. Am Ende steht eine Statistik, welche Quelle wie viele Items geliefert hat.
4. **Bewerten**:
   * Engagement (Upvotes, Kommentare, HN-Punkte), pro Quelle normalisiert, damit r/space nicht gegen r/todayilearned verliert. Feeds ohne Zahlen bekommen ein schwaches Signal aus ihrer Position im Feed.
   * Frische: je jünger, desto besser (Halbwertszeit etwa 17 Stunden).
   * Bonus für Kuriositäts-Wörter im Titel (first, never, record, secret, hidden, discovered, accidentally, billion, oldest und weitere) und für Nischen-Themen (Weltraum, Tiere, Wissenschaft, Tech/Privacy, Alltag).
   * Malus für Politik, Krieg, Promi-Gossip und Todesfälle.
5. **Aufräumen**: ähnliche Titel werden zusammengefasst (difflib ratio > 0.8, zusätzlich ein Abgleich der Kernwörter für dieselbe Story mit anderer Überschrift). Themen aus `covered.txt` fliegen raus.
6. **Ausgabe** in `out/`:
   * `trends_JJJJ-MM-TT.json` für die Pipeline
   * `trends_JJJJ-MM-TT.md` zum Lesen: Top 30 mit Titel, Quelle, Link, Score, Alter, Kategorie und einem Satz, warum es ein Short sein könnte
7. **Optional mit Claude** (`--claude`): schickt die Top-Liste an die Anthropic API und lässt 5 Shorts-Ideen mit englischem Hook und Skript schreiben (`out/ideas_JJJJ-MM-TT.md`).

## Installation

Python 3.10 oder neuer. Das Skript läuft nur mit der Standardbibliothek. Schneller und robuster wird es mit:

```bash
pip install requests feedparser
```

Für `--claude` zusätzlich:

```bash
pip install anthropic
ant auth login          # oder: ANTHROPIC_API_KEY setzen
```

Ohne Zugangsdaten meldet das Skript das klar und überspringt nur den Claude-Schritt.

## Beispielaufruf

```bash
cd kuriodex/scraper
python3 trend_scraper.py --top 30
python3 trend_scraper.py --top 15 --hours 24 --sources rss,gnews
python3 trend_scraper.py --covered covered.txt --claude
python3 -m unittest -v test_scraper      # Tests, ohne Netzwerk
```

Unter Windows heißt der Befehl meist `py` statt `python3`.

| Option | Bedeutung | Standard |
|---|---|---|
| `--top N` | Anzahl Themen in der Ausgabe | 30 |
| `--hours H` | nur Items jünger als H Stunden | 48 |
| `--sources` | Auswahl aus `reddit,hn,rss,gnews` | alle |
| `--covered` | Datei mit erledigten Stichworten | `covered.txt` neben dem Skript |
| `--out` | Ausgabeordner | `out/` neben dem Skript |
| `--hn-limit` | wie viele HN-Topstories geladen werden (1 pro Sekunde) | 40 |
| `--claude` | 5 Shorts-Ideen von Claude schreiben lassen | aus |

### covered.txt

Eine Zeile pro Stichwort, Groß und Kleinschreibung egal, Zeilen mit `#` sind Kommentare. Ein Thema gilt als behandelt, wenn alle Wörter des Stichworts im Titel oder in der Kurzbeschreibung vorkommen (Plural wird erkannt). Nach jedem veröffentlichten Short einfach das Stichwort ergänzen.

## Täglich automatisch starten

### Windows (Aufgabenplanung)

1. Aufgabenplanung öffnen, **Einfache Aufgabe erstellen**.
2. Name: `Kuriodex Trends`, Trigger: **Täglich**, zum Beispiel 07:30.
3. Aktion: **Programm starten**
   * Programm: `C:\Users\DEINNAME\AppData\Local\Programs\Python\Python312\python.exe` (oder `py.exe`)
   * Argumente: `trend_scraper.py --top 30`
   * Starten in: `C:\Pfad\zu\YTLite\kuriodex\scraper`
4. In den Eigenschaften "Aufgabe so schnell wie möglich nach einem verpassten Start ausführen" anhaken.

Alternativ per Eingabeaufforderung:

```bat
schtasks /Create /SC DAILY /ST 07:30 /TN "Kuriodex Trends" /TR "cmd /c cd /d C:\Pfad\zu\YTLite\kuriodex\scraper && py trend_scraper.py --top 30 >> out\log.txt 2>&1"
```

### Linux oder macOS (cron)

`crontab -e` und diese Zeile eintragen (jeden Tag um 07:30):

```cron
30 7 * * * cd /home/DEINNAME/YTLite/kuriodex/scraper && /usr/bin/python3 trend_scraper.py --top 30 >> out/log.txt 2>&1
```

Mit `--claude` im Cron muss `ANTHROPIC_API_KEY` in der Zeile oder in einer Umgebungsdatei stehen, weil cron die Shell-Umgebung nicht lädt.

## In die Pipeline einhängen

Die JSON-Datei ist die Schnittstelle. Aufbau:

```json
{
  "generated_at": "2026-12-16T10:40:00+00:00",
  "hours": 48,
  "source_stats": {"hackernews": {"status": "ok", "items": 40}},
  "items": [
    {"rank": 1, "title": "...", "url": "...", "source": "rss/ScienceDaily",
     "score": 86.1, "age_hours": 7.2, "category": "Wissenschaft",
     "why_short": "...", "matched": ["secret"], "also_in": []}
  ]
}
```

Beispiel für den nächsten Schritt in Python:

```python
import json, glob
neueste = sorted(glob.glob("kuriodex/scraper/out/trends_*.json"))[-1]
for item in json.load(open(neueste, encoding="utf-8"))["items"][:5]:
    print(item["score"], item["title"], item["url"])
```

Empfohlener Ablauf:

1. Scraper läuft morgens automatisch.
2. Du liest `trends_JJJJ-MM-TT.md` oder die Claude-Ideen und wählst ein Thema.
3. Das nächste Skript der Pipeline (Skript, Voiceover, Schnitt) liest die JSON-Datei und nimmt `title`, `url` und `why_short` als Startpunkt.
4. Nach dem Upload das Stichwort in `covered.txt` eintragen, damit es nicht wieder auftaucht.

Wichtig: Überschriften sind nur Hinweise. Fakten vor jedem Short in der Originalquelle prüfen.

## Hinweise

* Reddit sperrt Anfragen von Cloud-Servern, Rechenzentren und manchen VPNs mit Fehler 403. Vom Heim-PC funktioniert der JSON-Endpunkt normalerweise. In der Statistik steht dann ein entsprechender Hinweis, der Rest läuft weiter.
* Ein kompletter Lauf dauert etwa eine Minute, vor allem wegen der Pause zwischen den Hacker-News-Anfragen.
