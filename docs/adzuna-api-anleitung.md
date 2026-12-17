# Echte Jobangebote von Adzuna holen (Kanban #43)

Quelle für die Jobangebote ist die [Adzuna Job Search API](https://developer.adzuna.com/overview): offiziell
dokumentiert, Österreich ist enthalten (Ländercode `at`), und ein Schulprojekt fällt laut
[Nutzungsbedingungen](https://developer.adzuna.com/docs/terms_of_service) unter „personal or academic research“.

Andere Quellen passen nicht: Das AMS („alle jobs“, eJob-Room) verbietet in seinen
[Nutzungsbedingungen](https://www.ams.at/arbeitsuchende/arbeitslos-was-tun/jobsuche-online-und-mobil/ams-jobsuche-hilfe)
automatisierte Abfragen, die Lehrstellenbörse von AMS/WKO hat keine öffentliche API, und die Jobsuche-API der deutschen
Bundesagentur für Arbeit enthält praktisch nur Stellen in Deutschland.

## 1. Key holen (einmalig, ca. 5 Minuten)

1. https://developer.adzuna.com/signup öffnen und ausfüllen:
   - Username, E-Mail, Passwort
   - Organisation: z. B. „HTL Leonding – PathMatch“, Website: das GitHub-Repo
   - Intended use: **Personal or academic research**
   - Average monthly visitors: **N/A**, Primary market: **Europe**, Industry: **Education**
2. E-Mail bestätigen und auf developer.adzuna.com einloggen.
3. Im Dashboard (Bereich **API Access Details**) stehen zwei Werte:
   - `app_id` (kurz, z. B. `1a2b3c4d`)
   - `app_key` (lang, z. B. `0123456789abcdef0123456789abcdef`)
4. Die beiden Werte in die Datei `.env` im Projektordner schreiben (Vorlage: `.env.example`).
   Die `.env` steht in der `.gitignore` und kommt **nie** ins Git:
   ```
   ADZUNA_APP_ID=1a2b3c4d
   ADZUNA_APP_KEY=0123456789abcdef0123456789abcdef
   ```

Wie viele Abrufe der kostenlose Key erlaubt, steht im Adzuna-Dashboard (bei uns: 25 pro Monat). Jeder Aufruf im
Browser oder mit curl zählt mit, also sparsam testen. Das Skript in Schritt 4 achtet selbst auf das Limit.

## 2. Erster Test im Browser oder mit curl

Im Browser einfach diese Adresse öffnen (eigene Werte einsetzen):

```
https://api.adzuna.com/v1/api/jobs/at/search/1?app_id=DEINE_ID&app_key=DEIN_KEY&results_per_page=5&what=lehrling&where=linz
```

Oder im Terminal (liest die Werte aus der `.env`):

```bash
set -a; . ./.env; set +a
curl "https://api.adzuna.com/v1/api/jobs/at/search/1?app_id=$ADZUNA_APP_ID&app_key=$ADZUNA_APP_KEY&results_per_page=5&what=lehrling&where=linz" > antwort.json
python3 -m json.tool antwort.json | less
```

Aufbau der URL:

| Teil | Bedeutung |
|---|---|
| `/jobs/at/` | Land: `at` = Österreich |
| `/search/1` | Seite 1 der Ergebnisse (`/search/2` = nächste Seite) |
| `what=lehrling` | Suchbegriffe (mehrere mit Leerzeichen, in der URL `%20`: `what=lehrling%20informatik`) |
| `where=linz` | Ort oder Bundesland, z. B. `where=Oberösterreich` |
| `distance=30` | Umkreis um `where` in km |
| `max_days_old=14` | nur Inserate der letzten 14 Tage |
| `results_per_page=5` | Treffer pro Seite (max. 50) |

Fehler: `401`/`403` = ID oder Key falsch, `429` = zu viele Abrufe, kurz warten.

## 3. Die Antwort lesen

Gekürzt sieht eine Antwort so aus:

```json
{
  "count": 312,
  "results": [
    {
      "id": "4512345678",
      "title": "Lehrling <strong>Elektrotechnik</strong> (m/w/d)",
      "description": "Wir suchen ... (nur ein Ausschnitt)",
      "created": "2026-12-10T08:15:00Z",
      "redirect_url": "https://www.adzuna.at/land/ad/4512345678?se=...",
      "company":  { "display_name": "Muster AG" },
      "location": { "display_name": "Linz, Oberösterreich",
                    "area": ["Österreich", "Oberösterreich", "Linz"] },
      "latitude": 48.30639, "longitude": 14.28611,
      "category": { "tag": "engineering-jobs", "label": "Technik" },
      "contract_time": "full_time", "contract_type": "permanent",
      "salary_min": 12000, "salary_max": 14000, "salary_is_predicted": "0"
    }
  ]
}
```

| Feld | Bedeutung | wird in unserer Liste zu |
|---|---|---|
| `count` | Treffer insgesamt (alle Seiten) | – |
| `id` | eindeutige Nummer des Inserats | `Kennung`: `adzuna-4512345678` |
| `title` | Titel, kann HTML wie `<strong>` enthalten | `Titel` (ohne HTML) |
| `contract_time`, `contract_type` | `full_time`/`part_time`, `permanent`/`contract` | `Untertitel`: „Vollzeit, unbefristet“ |
| `title` | – | `Art`: Lehrling/Lehrstelle → Lehre, Praktikum/Ferialjob → Praktikum, sonst Job |
| `category.tag` | Adzuna-Kategorie | `Fachbereich`: `it-jobs` → Informatik, `creative-design-jobs`/`pr-advertising-marketing-jobs` → Medien & Design, `engineering-jobs`/`manufacturing-jobs`/… → Technik, `accounting-finance-jobs`/`admin-jobs`/`sales-jobs`/… → Wirtschaft. Viele österreichische Inserate haben die Kategorie `unknown`: dann entscheidet der Titel (Software → Informatik, Elektro/Konstruktion/Engineer → Technik, Grafik/Marketing → Medien & Design, Büro/Verkauf/Logistik → Wirtschaft). Passt nichts (Gastro, Pflege, …), wird das Inserat übersprungen. |
| `company.display_name` | Firma | `Anbieter` |
| `location.area` | vom Größten zum Kleinsten | `Ort/Name` = letzter Eintrag, `Ort/Bundesland` = zweiter |
| `latitude`, `longitude` | Koordinaten | `Ort/Breitengrad`, `Ort/Laengengrad` |
| – | Adzuna liefert **keine PLZ** | `Ort/PLZ` aus unseren Schul-/Hochschullisten, sonst von Hand nachtragen |
| `created` | Datum des Inserats | `AktualisiertAm` |
| `description` | Ausschnitt der Beschreibung | `Kenntnisse`: bekannte Kenntnisse (Java, Excel, Löten, …), die im Text vorkommen |
| `salary_min`, `salary_max` | Jahresgehalt brutto; `salary_is_predicted = "1"`: nur geschätzt | Fakt „Gehalt (brutto/Jahr)“ |
| `redirect_url` | Link zum Inserat | `Bewerbung` |

## 4. Die Liste erzeugen

Das Skript macht Schritt 2 und 3 automatisch für mehrere Suchen und schreibt `frontend/data/angebote_adzuna.xml`
im selben Aufbau wie `angebote_dummy.xml`:

```bash
cd frontend
python3 tools/adzuna_angebote.py                          # Standard: Lehre, Praktikum, Junior-Jobs in OÖ (2 Abrufe)
python3 tools/adzuna_angebote.py --status                 # nur anzeigen, wie viele Abrufe verbraucht sind
python3 tools/adzuna_angebote.py --neu                    # sofort neu abrufen, auch wenn der Cache jung ist
python3 tools/adzuna_angebote.py --suche "lehrling|linz" --seiten 1   # eigene Suche, 1 Abruf
python3 tools/adzuna_angebote.py --aus-datei ../antwort.json         # mit curl gespeicherte Antwort, 0 Abrufe
```

Das Skript überspringt außerdem Stellen für Erfahrene (Senior, Lead, Architect, Leitung), weil PathMatch für
Schüler:innen ist, und dieselbe Stelle, wenn eine Firma sie mehrfach eingestellt hat.

Wenn Adzuna kurz mit `503` antwortet (kommt vor), versucht das Skript es einmal automatisch nochmal.

### Abrufe sparen (Limit 25 pro Monat)

- Eine Suche mit mehreren Wörtern findet Inserate, die **eines** der Wörter enthalten (`what_or`). Die
  Standard-Suche `lehrling lehre praktikum praktikant ferialjob junior|Oberösterreich` holt so mit 2 Abrufen
  (2 Seiten à 50) Lehrstellen, Praktika und Einstiegsjobs auf einmal.
- Alle Antworten landen in `.adzuna-cache.json` im Projektordner (steht in der `.gitignore`). Ist der letzte echte
  Abruf jünger als **3 Tage**, nimmt das Skript den Cache und fragt Adzuna gar nicht. So wird höchstens etwa
  **2-mal pro Woche** wirklich abgerufen (ca. 9 × 2 = 18 Abrufe im Monat), egal wie oft man das Skript startet.
- Vor jedem Abruf zählt das Skript die Abrufe der letzten 30 Tage. Würde ein Lauf mehr als 25 brauchen, bricht
  es ab und nimmt den Cache, auch mit `--neu`. Anderes Limit: `--limit 50` oder `ADZUNA_LIMIT_MONAT=50` in der `.env`.
- Abrufe, die direkt im Browser oder mit curl gemacht werden, kennt das Skript nicht.
- Von Hand nachgetragene PLZ in `angebote_adzuna.xml` übernimmt das Skript beim nächsten Lauf automatisch.

Danach:
1. Die Ausgabe nennt übersprungene Inserate und wie viele Orte keine PLZ haben. In der XML nach `PLZ fehlt` suchen
   und die PLZ von Hand eintragen (`<PLZ>4600</PLZ>`).
2. Die Liste kurz durchsehen: unpassende Inserate löschen, `Art` oder `Fachbereich` korrigieren, wo das Skript
   falsch geraten hat.
3. Ins Projekt übernehmen (eingebettete Kopie fürs Frontend und Seed für die Datenbank):
   ```bash
   python3 tools/sync-fallback.py                 # im Ordner frontend
   python3 ../database/tools/generate_seed.py
   ../reset-database.sh                           # Datenbank neu aufbauen (löscht die Daten in MySQL)
   ```
4. Committen:
   ```bash
   git add frontend/data/angebote_adzuna.xml frontend/data/angebote-fallback.js database/seed
   git commit -m "feat(data): Adzuna-Liste aktualisiert"
   ```

## Bedingungen von Adzuna (für die Anzeige im Frontend)

- Neben angezeigten Inseraten muss ein **„Adzuna“-Logo** stehen (mind. 116 × 23 px), das auf adzuna.at verlinkt.
  Im Frontend erledigt das `ADZUNA_CREDIT` in `script.js`; die Logo-Datei von Adzuna als
  `frontend/assets/adzuna-logo.png` speichern (bis dahin steht dort der Name als Text).
- Bewerbungen laufen über den Link `redirect_url` (bei uns: `Bewerbung`).
- Daten nicht verkaufen oder weitergeben. Ob man sie dauerhaft speichern darf, sagen die Bedingungen nicht klar:
  die Liste deshalb ab und zu neu erzeugen statt alte Inserate ewig zu behalten.
