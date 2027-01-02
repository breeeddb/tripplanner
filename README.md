# Tripplanner

Ein Reiseplaner für Gruppenreisen: Route auf der Karte mit echten Bahn-, Straßen- und Fährstrecken, Packliste, Notizen, Speiseplan, Abstimmungen und mehr. Der Host plant, die Crew schaut zu, macht Vorschläge und stimmt mit ab.

- **Crew-Seite:** `https://breeeddb.github.io/tripplanner/`. Diese Adresse bekommt die Crew, immer mit dem Einladungslink eines Trips.
- **Host-Seite:** `https://breeeddb.github.io/tripplanner/host.html`. Nur für dich und deine Co-Hosts, nicht weitergeben.

Ausführliche Anleitung für Betrieb, Einrichtung und Änderungen: **[docs/WARTUNG.md](docs/WARTUNG.md)**

## Dateien im Überblick

| Datei / Ordner | Wozu |
|---|---|
| `index.html` | Die komplette Seite: Aussehen, Logik, Texte. **Hier wird alles geändert.** |
| `host.html` | Automatisch erzeugte Kopie von `index.html` für den Host. Nie von Hand ändern, sondern mit `sh tools/make_host.sh` neu erzeugen. |
| `firebase-config.js` | Zugangsdaten zum Firebase-Projekt (öffentlich, das ist so gedacht) und das Owner-Kennzeichen. |
| `docs/WARTUNG.md` | Anleitung: Einrichtung, Datenmodell, externe Dienste, Fehlersuche, Änderungen. |
| `docs/firestore.rules` | Vorlage der Datenbank-Regeln, mit Platzhalter statt der Owner-E-Mail. |
| `sw.js` | Service Worker: macht die Seite als App installierbar und offline nutzbar. Bei Änderungen daran `VERSION` erhöhen. |
| `manifest-crew.webmanifest`, `manifest-host.webmanifest`, `icons/` | App-Beschreibung und App-Symbole für „Tripplanner“ (Crew) und „Tripplanner Host“. |
| `flags/` | Länderflaggen für die Patches in der Reisestatistik (flag-icons, MIT-Lizenz, lokal abgelegt). |
| `geo/laender.json` | Länderumrisse für die Karte in der Reisestatistik (Natural Earth 1:50m, gemeinfrei, vereinfacht). Nach einer Änderung die Nummer hinter `?v=` in `geoLoad()` erhöhen. |
| `tools/make_host.sh` | Erzeugt `host.html` aus `index.html`. |
| `tests/` | Automatische Browser-Tests mit nachgebauter Datenbank. Anleitung in `tests/README.md`. |

## Kurz: so änderst du etwas sicher

1. `index.html` ändern (selbst oder mit einem KI-Assistenten, dem du diese README und `docs/WARTUNG.md` zeigst).
2. `sh tools/make_host.sh` ausführen.
3. `python tests/run.py` ausführen. Alle Tests sollten „OK“ melden.
4. Hochladen (commit + push). GitHub Pages veröffentlicht nach 1–2 Minuten automatisch.
5. Falls sich Datenbank-Zugriffe geändert haben: Regeln in der Firebase-Konsole aktualisieren (siehe `docs/WARTUNG.md`).
