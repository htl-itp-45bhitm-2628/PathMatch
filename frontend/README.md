# Frontend (HTML, CSS, JS)

Die Web-App von PathMatch. Aktuell ist das der Click-Dummy-Prototyp (reines HTML, CSS und JS).
Die Schul- und Hochschulliste holt es per `fetch()` vom Quarkus-Backend (`../backend`), alles andere sind noch Beispieldaten.

## Woher die Schulliste kommt

`loadSchools()` in `script.js` probiert der Reihe nach:

1. **Backend:** `GET http://<gleicher Rechner>:8080/api/schulen` (Schulen und Hochschulen aus MySQL).
   Andere Adresse: vor `script.js` `window.PATHMATCH_API_BASE = '…'` setzen. Wartezeit: `API_TIMEOUT_MS` (8 s, weil `quarkus dev` beim ersten Aufruf neu kompiliert).
2. **XML-Dateien** aus `data/` (`SCHOOL_SOURCES`), wenn das Backend nicht läuft oder keine Hochschulen liefert
   (alte Datenbank, siehe `../database/README.md`).
3. **Eingebettete Kopie** `data/schulen-fallback.js`, wenn die Seite per Doppelklick geöffnet ist.

Welche Quelle genutzt wurde, steht in der Browser-Konsole („… geladen (Quelle: Backend)“).

**Browser-Cache:** `index.html` lädt `style.css?v=…` und `script.js?v=…`. Die Endung ändert die Adresse, damit kein
Browser eine alte Kopie verwendet (sonst sind z. B. neue Buttons zu sehen, reagieren aber nicht). Bei größeren Änderungen
das Datum dort hochzählen. Zusätzlich schickt nginx `Cache-Control: no-cache` (`../docker/nginx/default.conf`).

## Schule oder Hochschule

Im Schritt „Schule“ (und im Konto) schaltet man oben zwischen **Schule** und **Uni, FH oder PH** um (intern heißt
das überall `hochschule`; für Nutzer nicht nur „Hochschule“, weil auch Privatunis und Privathochschulen dazugehören). Die Suche zeigt dann nur
diese Einträge. Bei Hochschulen heißt es **Studium** statt Zweig und **Semester** (1 bis `MAX_SEMESTER`) statt Schulstufe;
die Pflichtschule gilt als abgeschlossen und bei „Höchster Abschluss“ stehen die Zugangswege zum Studium
(`degreeChoices()`). Texte, die sich umstellen, stehen im HTML mit `data-kind-f` / `data-kind-a` und den Varianten
`data-schule` und `data-hochschule`. Die Suche kennt gängige Abkürzungen wie JKU, TU, WU, FH, PH (`SEARCH_ABBREVIATIONS`).

## Schulliste (Ordner `data`)

| Datei | Inhalt |
|---|---|
| `data/schulen_ooe.xml` | Echte Liste der Schulen (Oberösterreich). **Wird verwendet** (Kategorie `schule`). |
| `data/hochschulen_oesterreich.xml` | Universitäten, Privatuniversitäten, FH und PH in ganz Österreich mit Bachelor- und Diplomstudien. **Wird verwendet** (Kategorie `hochschule`). |
| `data/dummySchulen.xml` | 10 erfundene Beispiel-Schulen. Hier ist der Aufbau der XML-Datei ausführlich erklärt. |
| `data/schulen-fallback.js` | Automatisch erzeugte Kopie beider Listen, nur fürs Öffnen per Doppelklick (siehe unten). |

Welche Listen gelten, steht in `script.js` bei `SCHOOL_SOURCES` (und gleich in `tools/sync-fallback.py`). Nach einer
Änderung an einer Liste:

1. `python3 tools/sync-fallback.py` (eingebettete Kopie)
2. `python3 ../database/tools/generate_seed.py` (Datenbank-Seed), dann die Datenbank neu aufbauen

Zum Umstellen auf die Dummy-Liste: in `SCHOOL_SOURCES` die Datei der Kategorie `schule` ändern, `DEFAULT_PICK` passend
setzen (Hinweis steht daneben) und Schritt 1 ausführen. Ohne Backend sieht man die Änderung dann sofort.

- **Pflicht pro Schule:** `SKZ` (eindeutig, auch über beide Listen hinweg), `Schule`, `Schultyp`. Alles andere ist optional.
- **Zweige:** Pro `<Zweig>` gibt es `<Bezeichnung>`, `<SchulstufeVon>`, `<SchulstufeBis>` und `<Themengebiete>`.
  Fehlen die Schulstufen (oder die ganzen Zweige), gilt ein Standard je Schultyp (`STUFEN_BY_TYPE` in `script.js`).
- **Themengebiete** werden bei "Kenntnisse" zuerst vorgeschlagen.
- Gibt es die SKZ aus `DEFAULT_PICK` in der Liste nicht, startet die Schulauswahl einfach leer.

## Pflichtschule

Die Schulpflicht dauert 9 Schuljahre. Der Prototyp leitet "Pflichtschule abgeschlossen" aus der Schulstufe ab
(ab der 10. Schulstufe: ja, sonst nein) und zeigt nur dazu passende Abschlüsse an. Die Regeln stehen in
`compulsoryInfo()` und `degreeChoices()` in `script.js`.

## Öffnen

- **Mit Docker (empfohlen):** `./start-containers.sh` im Hauptordner, dann http://localhost:3000. Läuft das Backend
  (`quarkus dev` oder `./start-containers.sh full`), kommt die Liste aus der Datenbank, sonst aus den XML-Dateien.
- **Mit lokalem Server:** im Ordner `python3 -m http.server`, dann http://localhost:8000 öffnen (in VS Code geht auch
  "Live Server", Port 5500). Mit `quarkus dev` erlaubt das Backend diese Ports (CORS in `application.properties`),
  sonst gelten die XML-Dateien.
- **Per Doppelklick auf `index.html`:** Der Browser erlaubt dann kein Laden der XML-Dateien. Der Prototyp nutzt
  stattdessen `data/schulen-fallback.js`. Nach jeder Änderung an einer Liste diese Kopie neu erzeugen:
  `python3 tools/sync-fallback.py`
