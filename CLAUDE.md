# YTLite: Hinweise für Claude Code

iOS-Tweak (Theos/Logos, Objective-C), der die YouTube-App hookt. Quellen: `*.x`, `Utils/*.m`, Header `YTLite.h`.
Texte: `layout/Library/Application Support/YTLite.bundle/<sprache>.lproj/Localizable.strings` (Pfad mit Leerzeichen, 13 Sprachen, `en` ist die Referenz).

## Agenten automatisch nutzen

Setze die Projekt-Agenten aus `.claude/agents/` ein, ohne dass danach gefragt wird:

| Wenn … | dann Agent |
|---|---|
| ein `LOC(@"…")`-Schlüssel oder eine `Localizable.strings` geändert wurde, oder übersetzt werden soll | `localization-auditor` |
| Hooks oder Code in `*.x` / `Utils/*.m` geändert wurden, oder ein Release ansteht | `tweak-code-reviewer` |
| eine Datei in `.github/workflows/` geändert wurde oder ein Build fehlschlägt | `ci-workflow-auditor` |
| sich Funktionen ändern, oder README/FAQ angepasst oder übersetzt werden sollen | `docs-writer` |

Unabhängige Prüfungen parallel starten (mehrere Agenten in einer Nachricht).

## Pflicht-Checks vor jedem Commit

- `python3 scripts/check_localization.py` muss mit `0 problem(s)` enden.
- Neue Texte zuerst in `en.lproj` anlegen, dann in alle anderen Sprachen; Platzhalter (`%@`, `%d`, …) in gleicher Anzahl und Reihenfolge.
- Kein Build hier möglich (Theos fehlt im Container): Code-Änderungen über den `tweak-code-reviewer` absichern und im PR sagen, dass nicht gebaut wurde.

## Ordner `kuriodex/`

Gehört nicht zum Tweak: Material für Juliens YouTube-Kanal Kuriodexploit (Trend-Agent-Prompts, Ideen, Markt-Analyse, Scraper unter `kuriodex/scraper/`, Tests mit `python3 -m unittest kuriodex/scraper/test_scraper.py`).
