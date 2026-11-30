# Datenbank (MySQL)

Alles rund um die Datenbank: Tabellen-Definitionen und Daten zum Befüllen.

**Stand:** Die Schulen sind in der Datenbank (Tabellen `schule`, `zweig`, `zweig_thema`). Alles andere folgt später.

| Ordner | Inhalt |
|---|---|
| `schema/` | Tabellen (SQL, nummeriert nach Ausführungsreihenfolge) |
| `seed/` | Daten zum Befüllen (Schulen, später Angebote, Umfrage-Daten) |
| `tools/` | Skripte, die Daten erzeugen (`generate_seed.py`) |

## Tabellen

```
schule 1 ──── n zweig 1 ──── n zweig_thema
```

| Tabelle | Inhalt | Wichtige Spalten |
|---|---|---|
| `schule` | Eine Zeile pro Schule (215 aus `schulen_ooe.xml`) | `id`, `skz` (Schulkennzahl, eindeutig), `name`, `schultyp`, `strasse`, `plz`, `ort`, `telefon`, `fax`, `email`, `webseite` |
| `zweig` | Zweige/Fachrichtungen einer Schule (640) | `id`, `schule_id`, `bezeichnung`, `schulstufe_von`, `schulstufe_bis` (beide können leer sein) |
| `zweig_thema` | Themengebiete eines Zweigs (818 Zuordnungen) | `zweig_id`, `thema` (`prog`, `design`, `tech`, `biz`, `sci`, `lang`) |

Nicht übernommen wurden die Daten der Schulleitung (Name, Titel) aus der XML, weil das Projekt sie nicht braucht.

## Schulliste aktualisieren

Die Schulliste liegt als XML im Frontend (`frontend/data/schulen_ooe.xml`). Daraus wird `seed/01_schulen.sql` erzeugt:

```bash
python3 database/tools/generate_seed.py
```

Danach die Datenbank neu aufbauen (siehe unten). `01_schulen.sql` nicht von Hand ändern, die Datei wird überschrieben.

## Wie die Skripte in die Datenbank kommen

Beim allerersten Start des MySQL-Containers führt `docker/mysql/init.sh` zuerst alle Dateien aus `schema/` und danach
alle aus `seed/` aus (alphabetisch, deshalb die Nummern). Neu aufbauen, z. B. nach einer Änderung an den Skripten:

```bash
docker compose down -v      # löscht auch alle Daten in der Datenbank
./start-containers.sh
```

Prüfen: http://localhost:8081 (phpMyAdmin, Login `root` / Passwort aus `.env`) → Datenbank `pathmatch`.
Oder im Terminal: `docker exec pathmatch-db mysql -upathmatch -ppathmatch pathmatch -e "SELECT COUNT(*) FROM schule"` (soll 215 ergeben).

## Mögliche weitere Tabellen (Vorschlag, abgeleitet aus der Feature-Liste)

`benutzer`, `profil`, `kenntnis`, `note`, `zeugnis`, `angebot`, `favorit`, `meldung`
