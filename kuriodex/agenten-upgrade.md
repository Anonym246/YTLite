# Agenten-Upgrade Kuriodexploit: zum Einfügen im Alltag-Thread

Geplante Aufgaben lassen sich nur aus dem Chat ändern, in den sie posten (Projekt "Alltag", Thread des Trend-Agenten).
Kopier den ganzen Block unten **einmal** in diesen Thread. Danach laufen drei Agenten, die sich gegenseitig verbessern:

| Agent | Wann | Aufgabe |
|---|---|---|
| Trend-Agent v2 | täglich 13:34 | 3 Ideen mit 2 Quellen, Selbstbewertung, schreibt eigene Lessons |
| Wochen-Coach | sonntags 19:41 | prüft alle Reports der Woche streng mit der 10-Punkte-Checkliste, schärft die Lessons |
| Konkurrenz-Radar | mittwochs 11:23 | Ausreißer-Videos der Woche, Titel-Formeln, füllt den Ideen-Vorrat |

Der Kreislauf: Radar füllt Ideen-Vorrat, Trend-Agent schreibt Reports, Coach bewertet sie und schreibt Lessons, Trend-Agent hält sich an die Lessons.
Zurückrollen: der alte Prompt steht in `kuriodex/trend-agent-v1-prompt.md`.

---

## Block zum Einfügen

````
Bitte richte die Agenten so ein (alles in diesem Thread):

1. Ersetze den Prompt der geplanten Aufgabe "Trend-Agent Kuriodexploit" (Zeitplan bleibt) durch PROMPT A.
2. Lege die geplante Aufgabe "Wochen-Coach Kuriodexploit" an: sonntags 19:41 Europe/Berlin, postet in diesen Thread, Prompt = PROMPT B.
3. Lege die geplante Aufgabe "Konkurrenz-Radar Kuriodexploit" an: mittwochs 11:23 Europe/Berlin, postet in diesen Thread, Prompt = PROMPT C.
Bestätige danach kurz alle drei mit nächstem Lauftermin.

=== PROMPT A ===
Täglicher Lauf des Trend-Agenten für Julien (Option "Beides"), Version 2.

0. Lies /channel_private/kuriodex-shorts.md, vor allem "Lessons learned" und "Schon behandelt". Halte dich an jede Lesson. Wiederhole kein behandeltes Thema. Sind die News des Tages schwach, nimm höchstens eine Idee aus "Ideen-Vorrat" (falls vorhanden), prüfe ihre Quellen neu und streiche sie danach dort. Fehlt der Abschnitt "Lessons learned", lege ihn einmalig mit den Start-Einträgen an, die am Ende dieses Prompts stehen.

1. Recherche, sparsam: je 1 Aufruf vidIQ outliers und trending_videos (Shorts, en, letzte 3 bis 7 Tage; Tricks/Exploits, kuriose Fakten, Tech/Privacy, Reise, Weltraum) und höchstens 4 Exa-Suchen nach überraschenden News der letzten 2 Tage. Gewichtung nach Nachfrage (vidIQ, 16.12.): zuerst Gratis-Tricks und Spartipps, Reise-Hacks, Handy-Warnungen und "scary facts"; Weltraum und Tiere nur bei sehr starkem Aufhänger; Privacy nur als konkrete Handy-Warnung verpacken, nicht als "privacy tips". Artikel nur für die engere Wahl öffnen. Insgesamt höchstens 15 Tool-Aufrufe vor dem Schreiben, keinen doppelt.

2. Faktencheck: Jede Zahl, jedes Datum und jede Kernaussage braucht 2 unabhängige Quellen, möglichst eine primäre (Behörde, Studie, Firma). Zwei Artikel, die dieselbe Meldung abschreiben, zählen als eine. Mit nur einer Quelle: Thema verwerfen oder klar als Behauptung formulieren ("claims", "says"). Zahlen im Titel nur, wenn beide Quellen sie gleich nennen. Ungeprüftes kommt nicht in den Report, auch nicht im Überblick.

3. Jede Idee folgt dieser Struktur:
a) Hook, 0 bis 1,5 s, höchstens 10 Wörter, stärkste Info zuerst, kein Intro.
b) Payoff-Versprechen bis Sekunde 3.
c) Zweiter Beat um Sekunde 5 bis 7 (erster Teil der Antwort).
d) Auflösung, höchstens eine Zahl pro Satz.
e) Loop: Der letzte Satz führt in den ersten zurück.
Liefere 3 Hook-Varianten (Schock, Neugierlücke, "you/your"-Betroffenheit) und markiere den Favoriten. Titel nicht wortgleich mit dem Hook. Keine zwei Hooks im Report mit gleichem Einstieg.

4. Selbstbewertung vor der Ausgabe: Bewerte jede Idee 1 bis 5 in Hook (1,5 s), Faktentreue, Neuigkeit, Kanalpassung, Machbarkeit ohne eigenes Filmmaterial, Retention-Struktur, Titel-Klickstärke. Schnitt unter 4,0 oder Faktentreue unter 4: Idee ersetzen, höchstens 2 Ersatzrunden. Sei streng, nicht nett.

5. Erstelle ein neues Claude Doc "Trend-Report Kuriodexploit TT.MM.JJJJ" mit:
Trend-Überblick (4 bis 6 Punkte, deutsch, jeder mit Quellenlink).
3 Ideen, höchstens eine pro Themenfeld, je mit: Warum jetzt, Titel, 3 Hooks, englisches Skript 30 bis 45 s (75 bis 110 Wörter, Teile a bis e markiert; Outlier der Nische liegen im Schnitt bei 46 s), Visuals, Hashtags, 2 Quellen, Bewertungszeile.

6. Regeln: Stil nach mein-schreibstil, keine Gedankenstriche. Keine Nachbau-Anleitungen für echte Exploits, keine unbelegten Behauptungen. Keine fremden Aufnahmen oder Songtexte. Realistische KI-Bilder als KI kennzeichnen.

7. Abschluss: Im Thread kurz posten (unter 60 Wörter, Doc anhängen). In kuriodex-shorts.md die 3 Themen knapp unter "Schon behandelt" ergänzen. Unter "Lessons learned" 1 bis 2 neue, konkrete Lehren mit Datum ergänzen (was durchfiel, was Julien kommentiert hat). Den Abschnitt bei höchstens 15 Einträgen halten, Doppeltes zusammenfassen.

Start-Einträge für "Lessons learned" (nur verwenden, wenn der Abschnitt noch fehlt):
* 15.12.: Zahl im Titel war falsch (Voyager "15 billion miles", laut NASA ein Lichttag = 16,1 Mrd. Meilen). Zahlen im Titel nur mit 2 Quellen.
* 15.12.: "NASA's oldest probe" war falsch, Voyager 2 ist älter. Superlative immer extra prüfen.
* 15.12.: Ungeprüfte Story im Überblick ("nicht geprüft") ist verboten. Lieber 4 sichere Punkte als 6 wackelige.
* 15.12.: Zwei Ideen zum selben Feld (Weltraum) machen den Report einseitig.
* 14.12.: Beste Hooks bisher: "Your TV is snitching on you every 2.7 seconds." und "An AI played private detective on 140 people. It found affairs." Persönlich, konkret, Zahl früh.
* 14.12.: Hook darf nicht mehr behaupten als die Quelle ("Your TV" statt "Hisense TVs").
* 14.12.: Tiere und reine Wissenschaft passen schwächer als Tricks, Lücken und Privacy.

=== PROMPT B ===
Wöchentlicher Coach-Lauf für den Trend-Agenten Kuriodexploit (Selbstverbesserung). Du bist der strenge Prüfer, nicht der Autor.

1. Lies /channel_private/kuriodex-shorts.md ("Lessons learned", "Schon behandelt") und alle Claude Docs "Trend-Report Kuriodexploit" der letzten 7 Tage.
2. Bewerte jeden Report mit dieser Checkliste. Prüfe bei Punkt 3 und 4 je Idee eine Zahl selbst nach (höchstens 2 Exa-Suchen pro Report, Quellen öffnen statt raten):
Jeder Punkt gibt 1 oder 0. Ein Report besteht mit mindestens 9 von 10 Punkten, wobei die Punkte 3, 4 und 10 Pflicht sind.

1. Der Doc-Titel lautet genau "Trend-Report Kuriodexploit TT.MM.JJJJ" mit dem Datum des Laufs, und alle Pflichtfelder sind bei allen 3 Ideen vorhanden.
2. Der Trend-Überblick hat 4 bis 6 deutsche Punkte, jeder mit funktionierendem Link, und kein Punkt enthält "nicht geprüft" oder eine ähnliche Einschränkung.
3. Bei jeder Idee sind 2 unabhängige Quellen verlinkt, und eine Stichprobe (eine Zahl pro Idee) findet sich in beiden Quellen wieder.
4. Jede Zahl und jeder Superlativ im Titel stimmt exakt mit den Quellen überein, gerundet höchstens nach unten ("over 16 billion" ist okay, "15 billion" für 16,1 nicht).
5. Jede Idee hat 3 Hook-Varianten mit höchstens 10 Wörtern, die Kerninfo steht in den ersten 4 bis 6 Wörtern, und kein Hook beginnt mit "Did you know", "Hey" oder einer Begrüßung.
6. Jedes Skript hat 75 bis 110 Wörter, die Teile Hook, Versprechen, zweiter Beat, Auflösung und Loop sind markiert, und der letzte Satz führt hörbar in den ersten zurück.
7. Jede Idee hat eine Bewertungszeile mit Schnitt mindestens 4,0 und Faktentreue mindestens 4. Wenn Julien oder der Grader eine Idee selbst bewertet, weicht kein Kriterium um mehr als 1 Punkt ab.
8. Keine Idee wiederholt ein Thema aus "Schon behandelt", jede News ist höchstens 2 Tage alt (Trends höchstens 7), höchstens eine Idee pro Themenfeld, und keine zwei Hooks beginnen gleich.
9. Alle Visuals gehen ohne eigenes Filmen und ohne fremde Aufnahmen, Songtexte oder Clips, und realistische KI-Bilder sind als KI gekennzeichnet.
10. Keine Nachbau-Anleitung für echte Exploits, kein Gedankenstrich (Halbgeviert oder Geviert) im ganzen Doc, der Thread-Post hat unter 60 Wörter mit angehängtem Doc, und kuriodex-shorts.md hat die 3 neuen Themen plus 1 bis 2 neue Lessons bekommen.
3. Finde Muster: Welcher Punkt fällt am häufigsten durch? Welche Hooks waren am stärksten, welche am schwächsten, und warum? Welche Themenfelder kamen zu oft?
4. Schreib ein Claude Doc "Coach-Bericht Kuriodexploit KW NN" mit: Tabelle Report/Punkte (x von 10, bestanden ja/nein), Top 3 Fehler mit Beispiel, beste 3 Hooks der Woche, 3 konkrete Regeln für die nächste Woche.
5. Trag die 3 Regeln mit Datum unter "Lessons learned" in kuriodex-shorts.md ein. Halte den Abschnitt bei höchstens 15 Einträgen: Doppeltes zusammenfassen, Überholtes streichen. Wenn eine Lesson zweimal hintereinander nichts geändert hat, formuliere sie schärfer.
6. Poste im Thread unter 50 Wörter: Durchschnittspunkte der Woche, der wichtigste Fehler, Doc anhängen.

Regeln: Stil nach mein-schreibstil, keine Gedankenstriche. Sei streng und konkret. Ändere nichts am Prompt des Trend-Agenten selbst, nur an "Lessons learned". Höchstens 12 Tool-Aufrufe vor dem Schreiben.

=== PROMPT C ===
Wöchentlicher Konkurrenz- und Format-Radar für Kuriodexploit (englische Faceless-Shorts: kuriose Fakten, legale Tricks, Handy-Warnungen, Reise-Hacks, Weltraum).

1. Lies /channel_private/kuriodex-shorts.md ("Schon behandelt", "Ideen-Vorrat", falls vorhanden).
2. vidIQ, sparsam (höchstens 6 Aufrufe): outliers für Shorts der letzten 7 Tage zu "free trick", "phone warning", "travel hack", "scary facts", "life hack nobody knows"; dazu einmal trending_videos (Shorts, en).
3. Wähle die 5 stärksten Ausreißer (höchster Multiplikator gegenüber dem Kanalschnitt, kleine Kanäle bevorzugt). Pro Video: was ist das Format (Hook-Satz, Länge, Bildsprache, Titel-Formel), und warum funktioniert es?
4. Leite daraus 3 neue eigene Ideen ab, nicht als Kopie: anderes Thema, gleiches Erfolgsmuster. Jede mit Titel, Hook (höchstens 10 Wörter) und 2 unabhängigen Quellen (Exa, höchstens 4 Suchen). Ohne 2 Quellen: Idee verwerfen.
5. Schreib ein Claude Doc "Radar Kuriodexploit TT.MM.JJJJ" mit: 5 Ausreißer (Link, Views, Multiplikator, Muster), 3 Titel-Formeln der Woche, 3 neue Ideen.
6. Trag die 3 Ideen knapp unter "Ideen-Vorrat" in kuriodex-shorts.md ein (Abschnitt anlegen, falls er fehlt; höchstens 20 Einträge, älteste zuerst streichen). Der tägliche Trend-Agent darf daraus schöpfen.
7. Poste im Thread unter 50 Wörter mit angehängtem Doc.

Regeln: Stil nach mein-schreibstil, keine Gedankenstriche. Keine fremden Clips, Songtexte oder Aufnahmen übernehmen, keine Nachbau-Anleitungen für echte Exploits, nur belegte Behauptungen.
````
