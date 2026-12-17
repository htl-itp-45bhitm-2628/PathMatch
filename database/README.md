# Datenbank (MySQL)

Alles rund um die Datenbank: Tabellen-Definitionen und Daten zum Befüllen.

**Stand:** Schulen (Oberösterreich) und Hochschulen (ganz Österreich) mit Zweigen bzw. Studien und Themengebieten sowie
**Angebote** (Studium, Lehre, Praktikum, Job): erfundene Beispiele und echte Inserate von Adzuna, verteilt auf 20 Tabellen. Alles andere (Benutzer,
Profil, Favoriten, ...) folgt später.

| Ordner | Inhalt |
|---|---|
| `schema/` | Tabellen (SQL, nummeriert nach Ausführungsreihenfolge) |
| `seed/` | Daten zum Befüllen, erzeugt aus den XML-Listen im Frontend (nicht von Hand ändern) |
| `tools/` | Skripte, die Daten erzeugen (`generate_seed.py`) |

## ERD

Als Bild: [`docs/datenbank-erd.png`](../docs/datenbank-erd.png) (auch als [SVG](../docs/datenbank-erd.svg);
der Mermaid-Quelltext liegt daneben als [`datenbank-erd.mmd`](../docs/datenbank-erd.mmd)).

```mermaid
erDiagram
    BUNDESLAND ||--o{ ORT : "enthaelt"
    ORT |o--o{ EINRICHTUNG : "Adresse"
    EINRICHTUNG ||--o| SCHULE : "ist eine"
    EINRICHTUNG ||--o| HOCHSCHULE : "ist eine"
    SCHULTYP ||--o{ SCHULE : "Art"
    HOCHSCHULTYP ||--o{ HOCHSCHULE : "Art"
    SCHULE ||--o{ ZWEIG : "bietet an"
    HOCHSCHULE ||--o{ STUDIUM : "bietet an"
    ZWEIG ||--o{ ZWEIG_THEMA : "hat"
    STUDIUM ||--o{ STUDIUM_THEMA : "hat"
    THEMA ||--o{ ZWEIG_THEMA : "beschreibt"
    THEMA ||--o{ STUDIUM_THEMA : "beschreibt"
    ORT ||--o{ ANGEBOT : "findet statt in"
    ANGEBOTSART ||--o{ ANGEBOT : "Art"
    FACHBEREICH ||--o{ ANGEBOT : "gehoert zu"
    ANBIETER ||--o{ ANGEBOT : "macht"
    ANGEBOT ||--o{ ANGEBOT_KENNTNIS : "passt zu"
    KENNTNIS ||--o{ ANGEBOT_KENNTNIS : "gefragt bei"
    ANGEBOT ||--o{ ANGEBOT_HINWEIS : "hat"
    ANGEBOT ||--o{ ANGEBOT_FAKT : "hat"

    BUNDESLAND {
        tinyint id PK
        varchar name UK
    }
    ORT {
        bigint id PK
        varchar plz
        varchar name
        tinyint bundesland_id FK
        decimal breitengrad
        decimal laengengrad
    }
    EINRICHTUNG {
        bigint id PK
        varchar name
        varchar strasse
        bigint ort_id FK
        varchar telefon
        varchar fax
        varchar email
        varchar webseite
    }
    SCHULTYP {
        bigint id PK
        varchar name UK
    }
    HOCHSCHULTYP {
        bigint id PK
        varchar name UK
    }
    SCHULE {
        bigint id PK, FK
        varchar skz UK
        bigint schultyp_id FK
    }
    HOCHSCHULE {
        bigint id PK, FK
        varchar kennung UK
        bigint hochschultyp_id FK
    }
    ZWEIG {
        bigint id PK
        bigint schule_id FK
        varchar bezeichnung
        tinyint schulstufe_von
        tinyint schulstufe_bis
    }
    STUDIUM {
        bigint id PK
        bigint hochschule_id FK
        varchar bezeichnung
        varchar abschluss
    }
    THEMA {
        varchar schluessel PK
        varchar bezeichnung UK
    }
    ZWEIG_THEMA {
        bigint zweig_id PK, FK
        tinyint reihenfolge PK
        varchar thema FK
    }
    STUDIUM_THEMA {
        bigint studium_id PK, FK
        tinyint reihenfolge PK
        varchar thema FK
    }
    ANGEBOTSART {
        bigint id PK
        varchar name UK
    }
    FACHBEREICH {
        bigint id PK
        varchar name UK
    }
    ANBIETER {
        bigint id PK
        varchar name UK
    }
    KENNTNIS {
        bigint id PK
        varchar name UK
    }
    ANGEBOT {
        bigint id PK
        varchar kennung UK
        varchar titel
        varchar untertitel
        bigint angebotsart_id FK
        bigint fachbereich_id FK
        bigint anbieter_id FK
        bigint ort_id FK
        date aktualisiert_am
        tinyint match_basis
        varchar bewerbung
    }
    ANGEBOT_KENNTNIS {
        bigint angebot_id PK, FK
        tinyint reihenfolge PK
        bigint kenntnis_id FK
    }
    ANGEBOT_HINWEIS {
        bigint angebot_id PK, FK
        tinyint reihenfolge PK
        varchar art
        varchar text
    }
    ANGEBOT_FAKT {
        bigint angebot_id PK, FK
        tinyint reihenfolge PK
        varchar bezeichnung
        varchar wert
    }
```

## Aufbau in Worten

Eine **Einrichtung** ist entweder eine **Schule** oder eine **Hochschule**. Name, Adresse und Kontakt haben beide, deshalb
stehen sie einmal in `einrichtung`. `schule` und `hochschule` haben dieselbe `id` wie ihre Einrichtung (1 : 1) und enthalten
nur, was für sie eigen ist (Schulkennzahl bzw. Kennung, Typ).

- Eine Schule bietet **Zweige** an (z. B. „Informatik – Smart Cyber Systems“), eine Hochschule **Studien** (Bachelor oder Diplom).
- Zweige und Studien haben **Themengebiete** (`prog`, `design`, `tech`, `biz`, `sci`, `lang`). Das ist eine n : m-Beziehung
  über `zweig_thema` bzw. `studium_thema`. `reihenfolge` merkt sich die Reihenfolge (das erste Thema wählt das Frontend vor).
- **Orte** (PLZ + Name) und **Bundesländer** stehen in eigenen Tabellen, damit sie nicht bei jeder Einrichtung wiederholt werden.
  Eine PLZ kann mehrere Ortsnamen haben (z. B. 5280 Braunau und Braunau am Inn), deshalb ist PLZ + Name eindeutig.
- **Schultypen** (AHS, Technische, ...) und **Hochschultypen** (Universität, Fachhochschule, ...) sind Nachschlagetabellen.

| Tabelle | Inhalt | Zeilen |
|---|---|---|
| `bundesland` | 9 Bundesländer; `id` = Ziffer wie in der Schulkennzahl (4 = Oberösterreich) | 9 |
| `ort` | PLZ + Ortsname + Bundesland; `breitengrad` / `laengengrad` nur bei den Orten der Angebote (sonst leer) | 98 |
| `thema` | Themengebiete mit Schlüssel und Bezeichnung | 6 |
| `schultyp`, `hochschultyp` | Arten von Schulen bzw. Hochschulen | 9, 6 |
| `einrichtung` | Name, Straße, Ort, Telefon, Fax, E-Mail, Webseite | 290 |
| `schule` | Schulkennzahl (`skz`, z. B. 410427) und Schultyp | 213 |
| `zweig` | Zweige einer Schule mit `schulstufe_von` / `schulstufe_bis` (können leer sein) | 640 |
| `zweig_thema` | Themen eines Zweigs | 818 |
| `hochschule` | Kennung (`kennung`, z. B. `HS402`) und Hochschultyp | 77 |
| `studium` | Studien einer Hochschule mit `abschluss` (`BACHELOR` oder `DIPLOM`) | 773 |
| `studium_thema` | Themen eines Studiums | 980 |
| `angebotsart`, `fachbereich` | Arten (Studium, Lehre, Praktikum, Job) und Fachbereiche (Informatik, Medien & Design, Technik, Wirtschaft) | 4, 4 |
| `anbieter` | Hochschulen und Firmen, die Angebote machen | 41 |
| `kenntnis` | Kenntnisse, die bei Angeboten genannt werden (Java, Excel, ...) | 25 |
| `angebot` | Ein Angebot: Titel, Untertitel, Art, Fachbereich, Anbieter, Ort, Datum, `match_basis`, Bewerbungslink | 55 |
| `angebot_kenntnis` | Passende Kenntnisse eines Angebots (n : m, mit `reihenfolge`) | 56 |
| `angebot_hinweis` | Kurztexte eines Angebots: `GRUND` (warum es passt), `ERFUELLT`, `FEHLT` | 118 |
| `angebot_fakt` | Zeilen „Bezeichnung: Wert“ eines Angebots (Dauer, Gehalt, ...) | 104 |

### Angebote

Ein **Angebot** (`angebot`) gehört zu genau einer Art, einem Fachbereich, einem Anbieter und einem Ort. Die Entfernung
steht nicht beim Angebot: Der Ort hat Koordinaten, und das Frontend rechnet die Luftlinie zum Standort der Nutzerin aus
(derzeit fest: Leonding). Kenntnisse sind eine n : m-Beziehung (`angebot_kenntnis`). Die Texte „warum passt es“, „erfüllt“
und „fehlt noch“ liegen als Zeilen in `angebot_hinweis` (Spalte `art`), die Detail-Zeilen in `angebot_fakt`; die Reihenfolge
merkt sich `reihenfolge`.

Die Angebote kommen aus zwei Listen (`ANGEBOTE_XMLS` in `tools/generate_seed.py`):

- `frontend/data/angebote_dummy.xml`: 23 **erfundene** Beispiele (nur die Hochschulen gibt es wirklich).
  `match_basis` und die Hinweise sind Platzhalter für die Beispiel-Schülerin Lena; sie fallen weg, sobald das Matching
  im Backend berechnet wird.
- `frontend/data/angebote_adzuna.xml`: 32 **echte** Inserate von Adzuna (Kennung `adzuna-…`), erzeugt mit
  `frontend/tools/adzuna_angebote.py` (Anleitung: `docs/adzuna-api-anleitung.md`). Sie haben `match_basis` 0, keine
  Hinweise und keine Kenntnisse; `bewerbung` ist der Link zum Inserat.

Die Kennungen müssen über beide Listen eindeutig sein. Hat derselbe Ort (PLZ + Name) in mehreren Angeboten leicht andere
Koordinaten, speichert die Tabelle `ort` den ersten Punkt.

### Sichten

Zum Nachschauen in phpMyAdmin gibt es zwei Sichten (`schema/06_sichten.sql`): `einrichtung_uebersicht` (alle Schulen und
Hochschulen in einer Liste mit Typ, Ort und Bundesland) und `angebot_uebersicht` (alle Angebote mit Art, Fachbereich,
Anbieter und Ort). Das Backend nutzt sie nicht.

Was die Datenbank selbst sicherstellt: Fremdschlüssel (z. B. gibt es keinen Zweig ohne Schule; wird eine Einrichtung gelöscht,
verschwinden ihre Zweige bzw. Studien mit), eindeutige Schulkennzahl und Hochschul-Kennung, nur erlaubte Themen
(Fremdschlüssel auf `thema`), nur `BACHELOR`/`DIPLOM`, Schulstufen zwischen 1 und 13 mit `von` ≤ `bis`.
Nicht per Datenbank prüfbar ist, dass eine Einrichtung nicht gleichzeitig Schule **und** Hochschule ist. Das stellt der
Seed-Generator sicher.

Nicht übernommen wurden die Daten der Schulleitung (Name, Titel) aus der XML, weil das Projekt sie nicht braucht.

## Schul- und Hochschulliste aktualisieren

Die Listen liegen als XML im Frontend: `frontend/data/schulen_ooe.xml` (Schulen) und `frontend/data/hochschulen_oesterreich.xml`
(Hochschulen). Daraus und aus `frontend/data/angebote_dummy.xml` (Angebote) werden die vier Dateien in `seed/` erzeugt:

```bash
python3 database/tools/generate_seed.py
```

Das Skript bricht mit einer Meldung ab, wenn eine Kennung doppelt vorkommt, eine Einrichtung in beiden Listen steht, ein
Themengebiet unbekannt ist oder sich ein Ort mehreren Bundesländern zuordnen lässt. Das Bundesland steht in der ersten Ziffer
der Schulkennzahl bzw. der Hochschul-Kennung (`HS402`: 4).

Bei Angeboten prüft das Skript zusätzlich Art, Fachbereich, Datum, Koordinaten und `MatchBasis` (0–100) und bricht bei
doppelten Kennungen ab.

Danach die Datenbank neu aufbauen (siehe unten) und im Frontend die eingebettete Kopie erneuern
(`cd frontend && python3 tools/sync-fallback.py`).

## Wie die Skripte in die Datenbank kommen

Beim allerersten Start des MySQL-Containers führt `docker/mysql/init.sh` zuerst alle Dateien aus `schema/` und danach
alle aus `seed/` aus (alphabetisch, deshalb die Nummern). Neu aufbauen, z. B. nach einer Änderung an den Skripten:

```bash
./reset-database.sh         # im Projektordner; löscht alle Daten in der Datenbank und baut sie neu auf
                            # (dasselbe wie: docker compose --profile full down -v && ./start-containers.sh)
```

Das gilt auch nach einem `git pull`, der etwas in `schema/` oder `seed/` ändert. Läuft das Backend gegen eine veraltete
Datenbank, steht beim Start eine Meldung im Log („Datenbank passt nicht zum Backend …“), und das Frontend nimmt dann die
Schulliste aus den XML-Dateien.

Prüfen: http://localhost:8081 (phpMyAdmin, Login `root` / Passwort aus `.env`) → Datenbank `pathmatch`.
Oder im Terminal:

```bash
docker exec pathmatch-db mysql -upathmatch -ppathmatch pathmatch -e "SELECT art, COUNT(*) FROM einrichtung_uebersicht GROUP BY art"
```

Soll 213 Schulen und 77 Hochschulen ergeben. Angebote: `SELECT art, COUNT(*) FROM angebot_uebersicht GROUP BY art` (zusammen 23).

## Mögliche weitere Tabellen (Vorschlag, abgeleitet aus der Feature-Liste)

`benutzer`, `profil`, `profil_kenntnis`, `note`, `zeugnis`, `favorit`, `meldung`
