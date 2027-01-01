# Tests

Automatische Browser-Tests. Sie starten die Seite lokal mit einem **Nachbau von Firebase** (`harness/mock.js`, Daten in `harness/srv.py`) und klicken sich durch typische Abläufe. Echte Daten werden dabei nicht verändert, und es braucht kein Internet. Externe Dienste wie Karten, Routen und Suche werden im Test blockiert oder nachgebaut.

## Einmalig einrichten

```
pip install playwright
python -m playwright install chromium
```

Für `t22` (Druck der Packliste) wird zusätzlich `pdfinfo` gebraucht. Das ist im Paket `poppler-utils` enthalten.

## Ausführen

```
python tests/run.py            # alle Tests (dauert ca. 10 Minuten)
python tests/run.py t24 t31    # einzelne Tests
```

Ein Test gilt als bestanden, wenn er ohne Absturz durchläuft und keine JavaScript-Fehler aufgetreten sind (letzte Ausgabezeile endet mit `[]`). Einige Tests sind zeitkritisch. Schlägt einer fehl, wird er automatisch einmal wiederholt. Bildschirmfotos landen in `tests/out/`.

Die Tests geben außerdem ihre Beobachtungen aus, z. B. welche Daten in der Datenbank landen. Bei größeren Änderungen lohnt sich ein Blick darauf. Einzeln: `cd tests/harness && SITE=<Testseite> OUT=../out python ../b/t24.py`. Die Testseite erzeugt `run.py` jedes Mal neu in einem temporären Ordner.

## Was getestet wird

| Test | Inhalt |
|---|---|
| a/t4 | Anmeldung, Abgleich Host ↔ Crew, Hinweise, Datenbank-Inhalte |
| a/t5 | Packliste: Mengen und Verteilung auf Personen |
| a/t7 | Reihenfolge der Reiter, Orte & Lokale (Status), Legende |
| a/t9 | Notizen: Reihenfolge, Rechte, Crew-Sicht |
| a/t13 | Benötigt-Hinweise, Kategorien, Sortierung |
| a/t15 | Packliste: „Ich bring's mit“ mit Mengenwahl |
| a/t17 | Preise für Fahrten, Reservierungen, Aufenthalte; Kostenübersicht |
| a/t21 | Packliste: freiwillige Sachen, Rückgängig, Export |
| a/t22 | Kompakter Druck der Packliste (1–3 Spalten, A4) |
| a/t23 | Info-Zeile pro Packlisten-Eintrag |
| b/t20 | Co-Hosts, Abstimmungen, Stimmen, Aufgaben, Budget |
| b/t24 | Getrennte An- & Abreise, Vorschlag der Crew, Annehmen |
| b/t25 | Einladungslinks pro Trip, falscher/alter Link, Link zurücksetzen (mit Sicherheitsabfrage), Co-Host-Sicht |
| b/t26 | Speiseplan, Vorlieben/Allergien, Kochdienst, Einkaufsliste, Kosten |
| b/t27 | Orte & Lokale: Kacheln, Zwischenspeicher, kein Neuladen beim Zoomen |
| b/t28 | Reiterleiste, Vollbild auf dem Handy |
| b/t29 | Host-Name pro Trip, Hin-und-zurück-Pfeile |
| b/t30 | Lange Bahnstrecken: Aufteilen an Bahnhöfen ohne Umweg |
| b/t31 | Strecken zentral speichern, Umweg-Warnung, Neu berechnen |
| b/t32 | An-/Abreise: Ort auf der Karte wählen, Art der Station |
| b/t33 | „Zurück“-Knopf auf der Karte fragt vorher nach |
| b/t34 | Reisestatistik, Länder-Patches, Jahresfilter |
| b/t35 | App: Installieren-Anleitung (iPhone), Einladungslink einfügen |
| b/t37 | Notizen: Crew darf eigene Notizen bearbeiten und löschen, fremde nicht |
| b/t38 | „Zuletzt online“: Host sieht es, Crew nicht |
| b/t39 | Vorschlags-Symbol auf der Karte (Sprechblase mit Glühbirne) |
| b/t40 | Handy: „Karte & Ebenen“ einklappbar, Computer unverändert |
| b/t41 | „Symbole“ stehen im Feld „Karte & Ebenen“, eingeklappt unsichtbar, aufgeklappt bleibt das Feld in der Karte (Handy hoch/quer, PC, Vollbild) |
| b/t42 | Statistik pro Person (eigene Abreise), „Alle Trips sichern“ + Wiederherstellen + Erinnerung, „Neu seit deinem letzten Besuch“, Kopf-Knöpfe am Computer in einer Zeile |
| b/t43 | Crew verwalten: Person anlegen, doppelte Namen abfangen, Profil (Name, Vorlieben & Allergien; Profilbild nur ansehen), Umbenennen nimmt Beiträge mit, Entfernen mit Rückfrage, Abbrechen verwirft, neuer Trip mit Profil |
| b/t44 | Blindpunkte: Fahrt im Fenster wählen (auch bei Hin- und Rückfahrt), auf der Karte bzw. Linie setzen, Marker mit Fahrt-Nummer, Antippen öffnet Fenster, Entfernen (PC und Handy) |
| b/t45 | Nahverkehr: Linienweg zuerst über U-Bahn/Stadtbahn, sonst Straßenbahn, sonst Luftlinie (OpenStreetMap-Abfrage nachgestellt) |
| b/t46 | Sicherheit: Code in Namen (Crew-Vorschlag, OpenStreetMap-Ort) erscheint auf der Karte nur als Text und wird nie ausgeführt |
| b/t47 | Suche: Knöpfe weichen aus, „In der Nähe suchen“ zeigt Treffer; Handy: kein automatischer Textcursor, keine blaue Tipp-Markierung; Abstimmungen im Crew-Reiter; Packlisten-Filter zoomt |
| b/t48 | Crew-Reiter zeigt laufende Abstimmungen (rot = eigene Stimme fehlt, blau = läuft), To-do-Karte der Crew |
| b/t49 | Packliste: Filter hinter dem Filter-Knopf, aktiver Filter als Chip; Teilen-Fenster, Schalter beim Zurücksetzen des Links |
| b/t50 | Reisekasse: Aufteilung, Währungen, Ausgleich, Rechte der Crew, Umbenennen |
| b/t51 | Buchungen, Heute-Ansicht, Wetter, Sonnenzeiten, Kalender-Export |
| b/t52 | Termin finden, Trip als Vorlage, Trip ohne Termin |
| b/t53 | Reiter: Zahlen verdecken weder Symbole noch Namen, auf allen Breiten |
| b/t54 | Fotos zu Ausgaben: verkleinern, speichern, ansehen, Rechte, löschen, Sicherung |
| b/t55 | „Bezahlt“ und „Löschen“ in der Kasse: Rückfrage, dort gedrückt halten, Zurücklaufen, Rückfragen im Stil der Seite |
| b/t56 | Fenster auf dem Handy: Hintergrund scrollt nicht mit; Reisekasse pro Trip an/aus |
| b/t57 | Ausgaben mit Punkten auf der Karte verknüpfen, Betrag pro Person |
| b/t58 | Feld bei mehreren Halten an einer Stelle: Inhalt, Lesbarkeit hell/dunkel, lange Listen, kein Kartenknopf darüber |
| b/t59 | Neuladen bleibt auf der Übersicht oder im Trip; Kasse: „Bearbeiten“ als eigener Knopf, Host bei allen, Crew nur bei eigenen |
| b/t60 | Ausgabe speichern: Animation über das ganze Fenster, Antippen überspringt, reduzierte Bewegung |
| b/t61 | Erinnerungen zur Kasse: Ausgaben eintragen, Beträge ausgleichen, nur an Betroffene, erledigt durch „Bezahlt“ |
| b/t62 | Packliste: Animation beim Hinzufügen (Weiterschreiben und Antippen überspringt) und beim Abhaken |
| b/t63 | Aktualisieren: Ladeansicht überdeckt das Neuladen, geht mit den Trips weg, nie dauerhaft im Weg |
| b/t64 | Abstimmung bearbeiten: Stimmen bleiben bei ihrer Antwort, Rückfrage beim Entfernen |
| b/t65 | Reisestatistik: großer Knopf, Verkehrsmittel-Bahnen, CO2-Vergleich, Rekorde, Jahreswahl |
| b/t66 | App-Start: frisch auf der Übersicht, Neuladen bleibt im Trip; Trip löschen mit Warnung und Halten |
| b/t67 | Reisekasse nachgerechnet: Szenarien von Hand und 3000 Zufallsreisen gegen einen zweiten Rechner |
| b/t68 | Kopfbereich im Trip: Zahlenfeld, Verkehrsmittel-Bahnen, schmale Handys, leerer Trip |
| b/t69 | Ladebildschirm beim App-Start: sofort da, weg erst wenn alles geladen ist, danach springt nichts mehr |
| b/t70 | Hauptseite: nächste Reise groß, Route auf der Karte, runde Knöpfe, kein leerer Streifen |
| b/t71 | Alle Rückfragen im Design der App: Löschen nur mit Halten, Abbrechen ändert nichts |
| b/t36 | Trip-Übersicht zeigt keine Reiter-Inhalte des zuletzt offenen Trips |

Gruppe **a** nutzt eine Konfiguration ohne Owner-Kennzeichen (jede Anmeldung gilt als Owner). Gruppe **b** hat das Kennzeichen von `schmuel@example.com`. `harness/mock2.js` bildet außerdem die wichtigsten Datenbank-Regeln nach (Mitgliedschaft, Schlüssel, Co-Hosts). Die **echten** Firestore-Regeln lassen sich damit nicht prüfen. Dafür bräuchte man den Firebase-Emulator.

`harness/leaflet.js` und `leaflet.css` sind Leaflet 1.9.4 (BSD-2-Lizenz, © Vladimir Agafonkin), lokal abgelegt, damit die Tests ohne Internet laufen.
