# Tripplanner – Wartung & Betrieb

Diese Anleitung soll es dir (oder jedem Helfer, auch einem KI-Assistenten) ermöglichen, die Seite ohne Vorwissen zu betreiben, zu reparieren und weiterzuentwickeln.

---

## 1. So ist die Seite gebaut

- **Reine Webseite ohne eigenen Server.** Alles steckt in `index.html` (HTML, CSS und JavaScript in einer Datei). GitHub Pages liefert die Datei aus.
- **Gemeinsame Daten in Google Firebase** (Firestore-Datenbank und Anmeldung), im kostenlosen Tarif „Spark“.
  - Grenzen: 50.000 Lesezugriffe und 20.000 Schreibzugriffe pro Tag, 1 GB Speicher. Für Freundesgruppen mehr als genug.
- **Bibliotheken mit fester Version:**
  - Leaflet 1.9.4 (Karte) von unpkg.com
  - Firebase 10.12.2 („compat“-Version) von gstatic.com
- **Ohne `firebase-config.js`** (oder wenn Firebase nicht erreichbar ist) läuft die Seite im **lokalen Modus**: Daten nur im Browser, Austausch per Datei.

### Rollen

| Rolle | Wer | Erkennung |
|---|---|---|
| **Owner** | Du | Anmeldung auf `host.html` mit der Owner-E-Mail. Die Seite vergleicht den SHA-256-Wert der E-Mail mit `ownerHash` in `firebase-config.js`. Die Datenbank prüft die E-Mail selbst in den Regeln. |
| **Co-Host** | Von dir pro Trip eingetragen (Reiter Crew), befristet oder dauerhaft | Konto mit E-Mail und Passwort. Die E-Mail-Adresse muss bestätigt sein. |
| **Crew** | Alle mit Einladungslink | Anonyme Anmeldung von Firebase. Freigeschaltet pro Trip über den Schlüssel im Link. |

### Einladungslinks

- Jeder Trip hat einen geheimen Schlüssel in `trips/{id}/secret/key`.
- Der Link sieht so aus: `index.html?trip=<ID>&k=<Schlüssel>`.
- Wer ihn öffnet, schreibt `trips/{id}/members/{uid}` mit dem Schlüssel. Die Regeln prüfen, ob der Schlüssel stimmt.
- Danach darf die Person diesen Trip lesen.
- „Neuen Link erzeugen“ erstellt einen neuen Schlüssel und löscht alle Mitglieder. Danach brauchen alle den neuen Link.

---

## 2. Firebase komplett neu einrichten (z. B. neues Projekt)

1. https://console.firebase.google.com → Projekt anlegen (Google Analytics ist nicht nötig).
2. **Authentication → Anmeldemethode**: **E-Mail/Passwort** und **Anonym** aktivieren.
3. **Firestore Database** anlegen, Standort z. B. `eur3`, im Produktionsmodus.
4. **Firestore → Regeln**:
   - Inhalt von `docs/firestore.rules` einfügen.
   - `DEINE-OWNER-EMAIL@example.com` durch die Owner-E-Mail ersetzen, **kleingeschrieben**.
   - Auf „Veröffentlichen“ tippen.
5. **Projekteinstellungen → Allgemein → Meine Apps → Web-App hinzufügen.** Die angezeigten Werte in `firebase-config.js` eintragen: `apiKey`, `authDomain`, `projectId`, `storageBucket`, `messagingSenderId`, `appId`.
6. **Owner-Kennzeichen** (`ownerHash`) erzeugen. Das ist der SHA-256-Wert der Owner-E-Mail in Kleinbuchstaben:
   - Mac/Linux: `printf '%s' 'du@example.com' | shasum -a 256`
   - Oder in der Browser-Konsole:
     `crypto.subtle.digest('SHA-256',new TextEncoder().encode('du@example.com')).then(b=>console.log([...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('')))`
7. **Authentication → Einstellungen → Autorisierte Domains:** `breeeddb.github.io` (bzw. deine Domain) hinzufügen.
8. Auf der Host-Seite einmal mit der Owner-E-Mail ein Konto anlegen bzw. anmelden. Falls vorhanden, Trips aus Dateien laden.

### Owner-E-Mail wechseln

Beides muss zusammenpassen:

- **Regeln** in der Firebase-Konsole: die E-Mail in `isOwner()` ändern.
- **`firebase-config.js`:** `ownerHash` neu berechnen (siehe Schritt 6) und hochladen.

### Anzeigename des Hosts

- Der Standardname steht in `index.html`, Zeile 2: `data-host="Schmül"`.
- Pro Trip kann der Host in den Trip-Einstellungen einen eigenen Namen wählen. Gespeichert ist er im Feld `host` des Trips.

---

## 3. Datenmodell (Firestore)

```
trips/{tripId}            Titel, Daten, host, crew[], cohosts{email: ablauf|0}, coNames{},
                          budgetOn, splitOn, mealsOn, cookOn,
                          ren{alt: neu}: Umbenennungen der Crew. Crew-Geräte übernehmen darüber
                          ihren neuen Namen automatisch.
                          find{on, from, to, len}: laufende Terminsuche
                          kasseOn: Reisekasse an/aus (fehlt = an, für ältere Trips)
  secret/key              { k }                    geheimer Einladungsschlüssel (nur Hosts)
  members/{uid}           { k, name, at }          wer den Link geöffnet hat
  stops/{id}              Halte der Route. sug=true: Vorschlag der Crew.
                          br/bk/bat/bwho/bo: eigene An-/Abreise. Trägt jemand seinen
                          eigenen Weg ein (by steht in bwho), gilt er sofort, auch wenn
                          sug=true ist – nur so darf die Crew laut Regeln schreiben.
                          cc: Ländercode (z. B. 'SE') für die Statistik
                          geo: gespeicherte Strecke zum nächsten Halt
                          { k=Streckenschlüssel, p="lat,lng;lat,lng;…", km, ok }
                          bks/bkd/bkn: Buchung der Unterkunft (Status, Frist, Nummer)
                          lbs/lbd/lbn: Buchung der Fahrt zum nächsten Halt
                          Status: open, res, ok, no
  comments/{id}           Kommentare. Besondere t-Werte: '#note' Notizen, '#ping'/'#ack' Erinnerungen,
                          '#ping' kinds[]: pack, route, notes, info, avatar, exp (Ausgaben eintragen), pay (ausgleichen),
                          '#exp' Reisekasse: k=exp|pay, amt+cur, rate (Währung je 1 €),
                          payer, fw[] (für wen), sh{} (einzelne Anteile), cat, ti, day.
                          Die Crew ändert eigene Ausgaben durch Löschen + Neuanlegen
                          (mehr erlauben die Regeln nicht). Der Host ändert alle Einträge,
                          who und byUid bleiben dabei beim ursprünglichen Verfasser.
                          pl{n, lat, lng, id}: Ort auf der Karte; id nur bei Punkten im Trip.
                          ph[]: Fotos dazu. Jedes Foto ist ein eigenes Dokument
                          { t:'#img', d:Bild als Text, höchstens ca. 400 KB }. Fotos werden beim
                          Laden des Trips ausgelassen (where t != '#img') und erst beim Ansehen geholt.
                          Im Gratis-Tarif (1 GB) ist Platz für mehrere Tausend Fotos.
  pack/{id}               Packliste (whos = wer bringt mit, '?' = offen, '~' = freiwillig)
  people/{pid}            Profilbilder; people/diet_{pid}: Vorlieben & Allergien;
                          people/free_{pid}: freie Tage { y:[…], m:[…] } (frei / vielleicht)
  votes/{id}              Daumen hoch/runter (Ziel z. B. Stopp-ID, 'm:'+Mahlzeit-ID)
  polls/{id}              Abstimmungen (opts Antworten; ks feste Nummer je Antwort, auf die die Stimmen zeigen;
                          kn nächste freie Nummer; ohne ks gilt die Reihenfolge)
  tasks/{id}              Aufgaben
  meals/{id}              Speiseplan. 'm'+Datum+Slot = geplant; sug=true = Vorschlag
  private/{uid}           anonyme Budget-Angabe
coidx/{email}             Liste der Trips eines Co-Hosts (pflegt die Owner-Seite automatisch)
```

- Die Seite gleicht Daten über einen „Diff“-Abgleich ab. Geändert werden nur Dokumente, die sich wirklich geändert haben. Die Funktionen dafür heißen `wantDocs`, `syncTrip`, `CLEAN` und `DOC`.
- `cleanTrip()` prüft und bereinigt **alle** Daten. Neue Felder müssen dort ergänzt werden, sonst gehen sie beim Laden verloren.

### Speicher im Browser (localStorage, pro Gerät)

| Schlüssel | Inhalt |
|---|---|
| `nordwaerts-routes` | Zwischenspeicher berechneter Strecken |
| `nordwaerts-joined` | Trips, für die dieses Gerät freigeschaltet ist, mit Schlüssel |
| `nordwaerts-checks` | Abgehakte Packliste (bewusst privat) |
| `nordwaerts-name(s)`, `-avatar` | Wer man in welchem Trip ist |
| `nordwaerts-cc` | Zwischenspeicher: Koordinate → Land |
| `nordwaerts-adr` | Adressen der Punkte (bis zu 400). Sie kommen aus der Position und stehen nicht in der Datenbank |
| `nordwaerts-abz` | Abzeichen, die auf diesem Gerät schon angesehen wurden (sonst steht „Neues Abzeichen“ am Statistik-Knopf) |
| `nordwaerts-wx`, `-fx`, `-lastcur` | Zwischenspeicher: Wetter, Wechselkurse, zuletzt benutzte Währung |
| IndexedDB `nordwaerts-poi` | Orte & Lokale, 21 Tage zwischengespeichert |

---

## 4. Externe Dienste und was passiert, wenn einer ausfällt

| Dienst | Wofür | Wenn er ausfällt |
|---|---|---|
| **GitHub Pages** | Seite ausliefern | Seite nicht erreichbar |
| **Firebase** (Google) | Daten, Anmeldung | Kein Abgleich mehr. Die Seite zeigt „Datenbank nicht erreichbar“. |
| unpkg.com, gstatic.com | Leaflet- und Firebase-Bibliothek | Seite lädt nicht. Notfalls Dateien selbst ins Repo legen und Pfade ändern. |
| brouter.de | Bahn-, Rad- und Fußstrecken | Neue Strecken nur als Luftlinie. **Gespeicherte Strecken bleiben.** |
| router.project-osrm.org, Ersatz routing.openstreetmap.de | Auto- und Busstrecken, Nahverkehr ohne Gleise, Landweg zum Fähranleger | wie oben |
| Overpass (5 Spiegelserver, Liste `OVP`) | Orte & Lokale, Fährlinien, Bahnhöfe | „Orte & Lokale“ lädt nicht nach. Gespeicherte Kacheln bleiben. |
| photon.komoot.io, Nominatim | Suche; Land eines Halts für die Länder-Patches | Suche findet nichts; neue Länder erscheinen erst später. Bereits erkannte Länder sind am Halt gespeichert (`cc`). |
| api.open-meteo.com, archive-api.open-meteo.com | Wettervorhersage (16 Tage) und typisches Wetter | Kein Wetter am Halt. Sonnenzeiten rechnet die Seite selbst. |
| api.frankfurter.dev | Wechselkurse für die Reisekasse | Kurs von Hand eintragen. Bei jeder Ausgabe ist ihr Kurs gespeichert. |
| Esri (Karte, Satellit), OpenTopoMap, OpenRailwayMap | Kartenbilder | Graue Karte bzw. fehlende Ebene. Andere Kartenart wählen. |

**So werden Strecken gespeichert:** `simp()` lässt auf Geraden fast alle Punkte weg und behält sie in Kurven (Abweichung 3 bis 8 m, höchstens 4000 Punkte). Am Halt liegt sie als `geo.e` (genau, Google-Polyline) und `geo.p` (grob, für ältere App-Versionen). Ältere Strecken ohne `geo.e` lädt die App des Hosts beim Öffnen des Trips einmal nach; bis dahin und bei Ausfall bleibt die alte Linie. Eine bestätigte Strecke wird nicht ersetzt, wenn die neue Länge um mehr als 15 % abweicht.

Alle Dienste sind kostenlos und ohne Garantie. Ersatz findet man im Code unter „Karte und Stile“ (Kartenbilder) und „Routen“ (Streckendienste).

### Strecken und Umwege

- Lange Bahnstrecken (über 450 km) werden an Bahnhöfen in Teilstücke zerlegt (`brSeg`, `midPoints`).
- Ist eine Strecke mehr als **1,6-mal** so lang wie die Luftlinie, erscheint „⚠ Möglicher Umweg“ mit „↻ Neu berechnen“ und „✓ Passt so“.
- Plausible Strecken speichert die Host-Seite am Halt (`geo`). So sehen alle Geräte dieselbe Linie.
- Bei hartnäckigen Fehlern hilft ein **Blindpunkt** an einem Bahnhof unterwegs, z. B. Odense für Hamburg–Kopenhagen.

---

## 5. Aufbau von `index.html`

Der Code ist in Abschnitte gegliedert, die mit `/* ---------- Name ---------- */` beginnen. Mit der Suche in jedem Editor findet man sie:

Grunddaten · Zustand: mehrere Trips · Zurück (Rückgängig) · Karte und Stile · Orte & Lokale · Routen · Suche · Punkte setzen · Verbindung: Nummer und Zeiten · Detailkarte · Reisetage · Packliste · Notizen · To-dos & Erinnerungen · Mitbestimmen (Stimmen, Abstimmungen, Aufgaben, Budget) · Trip-Übersicht und Einstellungen · Darstellung (zeichnet alles: `render()`) · Speiseplan · Getrennte An- & Abreise · Profilbilder und Crew · Info · Name · Gemeinsame Datenbank (Firebase) · Teilen · Zurück-Geste (Android) · Start

Wichtige Grundregeln im Code:

- **Alle Daten** liegen im Objekt `P` (aktueller Trip). Nach Änderungen ruft man `save()` auf. Das speichert, gleicht mit Firebase ab und zeichnet neu.
- `HOST` ist auf der Host-Seite wahr. `OWNER` gilt nur für dich, Co-Hosts sind `HOST && !OWNER`.
- Die Hilfsfunktionen `$` und `esc` geben Text immer über `esc()` aus (Schutz vor eingeschleustem HTML). Bei neuen Ausgaben unbedingt beibehalten.
- **Statistik:** `statData(F)` rechnet mit dem Filter `F` (`s` gereist/geplant, `y` Jahr, `t` Reise, `p` Mitreisende). Als gereist zählt alles bis zum letzten Halt, der laut Datum schon erreicht ist (`doneOf()`).
- **Abzeichen** stehen in der Liste `ABZ`. Sie werden immer aus den Reisen berechnet und nicht in der Datenbank gespeichert. Ein neues Abzeichen ist eine neue Zeile dort.
- **Zurück-Geste (nur Android):** `zBack()` macht einen Schritt zurück. Ausgelöst wird es über `CloseWatcher`, in älteren Browsern über Einträge im Verlauf. Wichtig: In der App nirgends `history.pushState` oder Seitenwechsel einbauen, sonst kann der Knopf „App schließen“ sie nicht mehr selbst schließen. Neue Fenster (`.dlg`) werden automatisch erkannt. Neue Kartenmodi oder Menüs dort eintragen. Formulare, bei denen Eingaben verloren gehen können, in `ZFORM` aufnehmen.
- **Gemeinsam an- und abreisen:** `bat` eines eigenen Wegs zeigt auf einen Halt der Route oder auf einen Halt im Weg einer anderen Person. `branches()` hängt das gemeinsame Stück an: `own` sind die selbst eingetragenen Halte, `stops` der ganze Weg. Beim Ändern und Löschen immer nur `own` anfassen.
- **Fenster (`.dlg`)** bekommen beim Start automatisch eine feste Kopfzeile mit X (`.dsh`) und eine feste Knopfleiste (`.dsf`). Am Handy sind sie Bottom Sheets mit Wischgeste. Ein neues Fenster braucht nur `<div class="dlg"><div class="box"><h2>…</h2>…<div class="btns">…</div></div></div>`. Der Abbrechen-Knopf trägt `data-dx="id"` oder eine id, die auf `No` endet. Formulare in `ZFORM` eintragen, dann fragt die App vor dem Verwerfen.
- **Menüsymbole:** Die Bewegung steht im CSS unter `.tia[data-tab=…]` (Klasse setzt das Skript beim Drücken, höchstens 850 ms lang). **Tastatur:** `kbSee()` hält das Feld, in das geschrieben wird, sichtbar. Neue Textfelder werden automatisch erkannt.
- Nach jeder Änderung `sh tools/make_host.sh` ausführen.

---

## 6. App (installierbare Web-App)

- Die Seite ist eine **PWA**. Man installiert sie aus dem Browser heraus über „📲 Als App installieren“ in der Trip-Übersicht. Auf dem iPhone geht das über Safari → Teilen → „Zum Home-Bildschirm“.
- Es gibt zwei Apps mit eigenem Symbol: **Tripplanner** (startet `index.html`) und **Tripplanner Host** (startet `host.html`).
- Die App ist dieselbe Seite. Daten, Änderungen und Updates sind automatisch gleich wie im Browser.
- `sw.js` speichert die Seite, die Bibliotheken, Symbole, Flaggen und bis zu 4.000 Kartenbilder für die Offline-Nutzung.
  - Seiten werden immer zuerst aus dem Netz geholt. So ist man immer auf dem neuesten Stand, und nur ohne Netz kommt die gespeicherte Fassung.
  - **Datenbank-Anfragen laufen nie über `sw.js`.** Firestore hat einen eigenen Offline-Speicher (`enablePersistence`). Ohne Netz gemachte Änderungen werden automatisch nachgereicht.
- **iPhone:** Eine installierte App hat einen eigenen, von Safari getrennten Speicher. Crew-Mitglieder fügen deshalb in der App einmal ihren Einladungslink ein („🔗 Einladungslink einfügen“). Beim Installieren über die Anleitung kopiert die Seite die Links automatisch. Die Daten selbst liegen in der Datenbank und gehen dabei nicht verloren.
- Wurde `sw.js` geändert, erscheint unten „Neue Version verfügbar – Neu laden“. Deshalb bei jeder Änderung an `sw.js` die `VERSION` darin erhöhen.
- **Neu seit deinem letzten Besuch:** Jedes Gerät merkt sich, wann ein Trip zuletzt offen war (`nordwaerts-lv` im Browser-Speicher). Neue Vorschläge, Notizen, Kommentare, Abstimmungen und Erinnerungen anderer erscheinen dann in der Trip-Übersicht („● 2 Neuigkeiten …“) und beim Öffnen als Kasten. Eigene Einträge zählen nicht. Beim allerersten Öffnen eines Trips auf einem Gerät gilt noch nichts als neu.
- In den Tests ist der Service Worker abgeschaltet (`window.NO_SW`), außer man setzt `WITH_SW=1`.

## 7. Datensicherung

- **Pro Trip:** Host-Seite → Trip öffnen → Teilen → „Als Datei speichern“. Die Datei enthält den kompletten Trip (JSON).
- **Wiederherstellen:** Host-Seite → einen Trip öffnen → Teilen → „Datei laden“. Der Trip aus der Datei wird wieder in die Datenbank übernommen.
- **Alles auf einmal:** Host-Seite → Trip-Übersicht → Feld „Sicherung“ → „Alle Trips sichern“. Das lädt eine Datei `Tripplanner-Sicherung-JJJJ-MM-TT.json` mit allen Trips herunter. Das Datum der letzten Sicherung merkt sich der Browser. Ist sie älter als 30 Tage und hat sich seitdem etwas geändert, wird das Feld gelb.
- **Komplett wiederherstellen:** „Sicherung laden“ (nur der Haupt-Host). Es werden nur Trips zurückgeholt, die gerade fehlen. Vorhandene Trips bleiben unverändert. Einen vorhandenen Trip mit einer älteren Fassung überschreiben geht weiterhin pro Trip über Teilen → „Datei laden“.

---

## 8. Häufige Probleme

| Problem | Lösung |
|---|---|
| „Keine Berechtigung“ / Crew sieht nichts | Sind die Firestore-Regeln aktuell (`docs/firestore.rules` + Owner-E-Mail)? Hat die Crew den Link **mit** `&k=`? |
| App zeigt „Eure Reisen“ leer (iPhone) | In der App „🔗 Einladungslink einfügen“ antippen und den Link des Hosts einfügen. |
| Seite zeigt nach dem Hochladen noch die alte Version | GitHub Pages speichert bis zu 10 Minuten zwischen. Später neu laden oder `?v=1` an die Adresse hängen. |
| Strecke falsch / Umweg | An der Fahrt „↻ Strecke“ antippen, oder einen Blindpunkt setzen. |
| Co-Host kommt nicht rein | E-Mail bestätigt? Im Reiter Crew richtig eingetragen und nicht abgelaufen? |
| „Orte & Lokale“ lädt nicht | Overpass überlastet. Nach einer Minute erneut tippen. |
| Firebase-Kontingent erschöpft | Tritt nur bei sehr vielen Nutzern auf. Am nächsten Tag geht es wieder, oder Tarif „Blaze“ (nutzungsabhängig) aktivieren. |

---

## 9. Mit einem KI-Assistenten weiterarbeiten

Gib dem Assistenten Zugriff auf das Repo bzw. die Dateien `index.html`, `README.md`, diese Datei und `tests/README.md`. Ein Start-Text könnte so lauten:

> Das ist mein Reiseplaner „Tripplanner“ (eine Datei index.html, Firebase, GitHub Pages). Lies zuerst README.md und docs/WARTUNG.md. Ändere nur index.html, erzeuge danach host.html mit tools/make_host.sh, lass python tests/run.py laufen und zeig mir die Änderungen, bevor du hochlädst. Wenn sich Datenbank-Zugriffe ändern, passe docs/firestore.rules an und sag mir, was ich in der Firebase-Konsole einfügen muss.
