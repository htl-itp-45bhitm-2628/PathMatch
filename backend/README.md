# Backend (Java, Quarkus)

REST-API, Matching-Algorithmus und Anbindung an MySQL.

**Stand:** Quarkus-Projekt mit Schulliste (Datenbank → REST). Nicht enthalten sind noch Registrierung/Login,
Profil und Matching.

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
| `GET /api/schulen` | Alle Schulen mit ihren Zweigen (JSON) |
| `GET /api/schulen?q=leonding` | Suche in Name und Ort |
| `GET /api/schulen?schultyp=Technische` | Nur ein Schultyp |
| `GET /api/schulen/schultypen` | Alle Schultypen |
| `GET /api/schulen/410427` | Eine Schule über die Schulkennzahl (404, wenn es sie nicht gibt) |

## Aufbau (`src/main/java/at/htl/pathmatch/`)

| Paket | Inhalt | Schon vorhanden |
|---|---|---|
| `entity` | JPA-Entities (Tabellen) | `Schule`, `Zweig` |
| `repository` | Datenzugriff (Panache-Repositories) | `SchuleRepository` |
| `dto` | Objekte, die die REST-API ausgibt | `SchuleDto`, `ZweigDto` |
| `service` | Geschäftslogik | `SchuleService` |
| `resource` | REST-Endpunkte | `SchuleResource` |
| `matching` | Matching-Algorithmus | – |
| `importer` | Einlesen von Daten | – (Schulen kommen aktuell über `database/seed/`) |
| `security` | Registrierung, Login, E-Mail-Bestätigung | – |

Die Datenbank-Verbindung steht in `src/main/resources/application.properties`. Die Tabellen legt **nicht** Hibernate an,
sondern die SQL-Skripte in `database/schema/` (`quarkus.hibernate-orm.database.generation=none`). Ändert sich eine Tabelle,
müssen SQL-Skript und Entity zusammen angepasst werden.

Tests kommen nach `src/test/java/at/htl/pathmatch/` (gleiche Paketstruktur).

## Noch nicht getestet

Das Projekt konnte in der Umgebung, in der es geschrieben wurde, nicht gebaut werden (kein Zugriff auf Maven Central).
Es ist auf Syntaxfehler geprüft, aber `mvn package` und der Start gegen die echte MySQL-Datenbank stehen noch aus.
