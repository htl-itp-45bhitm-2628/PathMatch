# Backend (Java, Quarkus)

REST-API, Matching-Algorithmus und Anbindung an MySQL.

**Stand:** Quarkus-Projekt mit Schul- und Hochschulliste (Datenbank → REST, `GET /api/schulen`) und Angeboten (Studium, Lehre, Praktikum, Job; `GET /api/angebote`). Das Frontend lädt beides von hier.
Nicht enthalten sind noch Registrierung/Login, Profil und Matching.

## Starten

Voraussetzungen: Java 21 und Maven (oder die [Quarkus-CLI](https://quarkus.io/guides/cli-tooling)); die Datenbank muss laufen.

```bash
./start-containers.sh        # im Hauptordner: Datenbank + phpMyAdmin + Frontend
cd backend
quarkus dev                  # oder: mvn quarkus:dev
```

Dev-UI: http://localhost:8080/q/dev/ · Test: http://localhost:8080/api/schulen

Alternative ohne lokales Java: `./start-containers.sh full` baut und startet das Backend als Container.

## REST-Endpunkte

| Endpunkt | Ergebnis |
|---|---|
| `GET /api/schulen` | Alle Schulen **und Hochschulen** mit ihren Zweigen bzw. Studien (JSON). Das Frontend nutzt diesen Endpunkt. |
| `GET /api/schulen?kategorie=schule` | Nur Schulen (`kategorie=hochschule`: nur Hochschulen, unbekannter Wert: 400) |
| `GET /api/schulen?q=leonding` | Suche in Name und Ort |
| `GET /api/schulen?schultyp=Technische` | Nur ein Schultyp |
| `GET /api/schulen/schultypen` | Alle Schultypen (auch mit `?kategorie=…`) |
| `GET /api/schulen/410427` | Eine Schule über die Schulkennzahl bzw. eine Hochschule über ihre ID, z. B. `HS402` (404, wenn es sie nicht gibt) |
| `GET /api/hochschulen` | Kurzform für `?kategorie=hochschule`, auch mit `?q=` und `?schultyp=` |
| `GET /api/hochschulen/typen` | Alle Hochschultypen (Universität, Fachhochschule, …) |
| `GET /api/hochschulen/HS402` | Eine Hochschule (404, wenn es sie nicht gibt) |

### Angebote

| Aufruf | Ergebnis |
|---|---|
| `GET /api/angebote` | Alle Angebote (JSON), nach Titel sortiert. Das Frontend nutzt diesen Endpunkt. |
| `GET /api/angebote?art=Job` | Nur eine Art: `Studium`, `Lehre`, `Praktikum` oder `Job` |
| `GET /api/angebote?fachbereich=Technik` | Nur ein Fachbereich |
| `GET /api/angebote?q=linz` | Suche in Titel, Anbieter und Ort |
| `GET /api/angebote/arten`, `/api/angebote/fachbereiche` | Die möglichen Werte für die Filter |
| `GET /api/angebote/fhooe-se` | Ein Angebot über seine Kennung (404, wenn es sie nicht gibt) |

Ein Angebot enthält `id` (die Kennung), `titel`, `untertitel`, `art`, `fachbereich`, `anbieter`, `plz`, `ort`, `bundesland`,
`breitengrad`/`laengengrad` (Koordinaten des Orts, daraus rechnet das Frontend die Entfernung), `aktualisiertAm`, `matchBasis`,
`kenntnisse[]`, `gruende[]`, `erfuellt[]`, `fehlt[]`, `fakten[{bezeichnung, wert}]` und `bewerbung`. Die Beispielangebote sind erfunden.

Jeder Schul-Eintrag hat das Feld `kategorie` (`SCHULE` oder `HOCHSCHULE`) und das `bundesland`. Bei Hochschulen sind die `zweige`
Studien: `schulstufeVon`/`schulstufeBis` sind dort immer `null`, `abschluss` ist `BACHELOR` oder `DIPLOM` (bei Schul-Zweigen `null`),
und die `bezeichnung` von Diplomstudien endet auf „(Diplom)“ (daran trennt das Frontend sie von Bachelorstudien).
`themen` kommen in der Reihenfolge aus der XML (das erste Themengebiet wählt das Frontend bei den Kenntnissen vor).

## Aufbau (`src/main/java/at/htl/pathmatch/`)

| Paket | Inhalt | Schon vorhanden |
|---|---|---|
| `entity` | JPA-Entities (Tabellen) | `Einrichtung` (Oberklasse), `Schule`, `Hochschule`, `Zweig`, `Studium`, `Ort`, `Bundesland`, `Schultyp`, `Hochschultyp`, `Angebot`, `Angebotsart`, `Fachbereich`, `Anbieter`, `Kenntnis`, `Hinweis`, `Fakt`; Enums `Kategorie`, `Abschluss`, `HinweisArt` |
| `repository` | Datenzugriff (Panache-Repositories) | `SchuleRepository`, `HochschuleRepository`, `AngebotRepository` |
| `dto` | Objekte, die die REST-API ausgibt | `SchuleDto`, `ZweigDto` |
| `service` | Geschäftslogik | `SchuleService`, `DatenbankCheck` (prüft beim Start, ob die Datenbank zum Code passt) |
| `resource` | REST-Endpunkte | `SchuleResource`, `HochschuleResource`, `AngebotResource` |
| `matching` | Matching-Algorithmus | – |
| `importer` | Einlesen von Daten | – (Schulen und Hochschulen kommen aktuell über `database/seed/`) |
| `security` | Registrierung, Login, E-Mail-Bestätigung | – |

Die Datenbank-Verbindung steht in `src/main/resources/application.properties`. Die Tabellen legt **nicht** Hibernate an,
sondern die SQL-Skripte in `database/schema/` (`quarkus.hibernate-orm.database.generation=none`). Ändert sich eine Tabelle,
müssen SQL-Skript und Entity zusammen angepasst werden. Die Tabellen und ihre Beziehungen zeigt das ERD in
[`database/README.md`](../database/README.md). `Schule` und `Hochschule` erben von `Einrichtung` (Name, Adresse, Kontakt);
in der Datenbank sind das drei Tabellen mit derselben `id`.

Tests kommen nach `src/test/java/at/htl/pathmatch/` (gleiche Paketstruktur).

## Nach Änderungen an den Tabellen

Die SQL-Skripte laufen nur beim allerersten Start der Datenbank. Nach jeder Änderung an `database/schema` oder `database/seed`
(auch nach einem `git pull`, der sie ändert) muss die Datenbank einmal neu aufgebaut werden, sonst schlägt `GET /api/schulen`
mit einem SQL-Fehler fehl:

```bash
./reset-database.sh         # im Projektordner; löscht die Datenbank-Daten und baut sie neu auf
```

Beim Start schreibt das Backend ins Log, ob die Datenbank passt: `Datenbank: 213 Schulen, 77 Hochschulen und 23 Angebote.`
Steht dort stattdessen `Datenbank passt nicht zum Backend …`, ist sie noch vom alten Stand.

Die Entities wurden nur gegen Platzhalter der Quarkus-APIs auf Syntaxfehler geprüft (kein Zugriff auf Maven Central).
`mvn package` und ein Aufruf gegen die echte MySQL-Datenbank stehen noch aus. Test: `http://localhost:8080/api/hochschulen/HS402` und `http://localhost:8080/api/angebote`.
