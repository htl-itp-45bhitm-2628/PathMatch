# Datenbank (MySQL)

Alles rund um die Datenbank: Tabellen-Definitionen und Daten zum Befüllen.

**Stand:** Die Schulen (Oberösterreich) und Hochschulen (ganz Österreich) sind in der Datenbank (Tabellen `schule`, `zweig`,
`zweig_thema`). Alles andere folgt später.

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
| `schule` | Eine Zeile pro Schule oder Hochschule (290: 213 Schulen aus `schulen_ooe.xml`, 77 Hochschulen aus `hochschulen_oesterreich.xml`) | `id`, `skz` (Schulkennzahl bzw. Hochschul-ID wie `HS402`, eindeutig), `kategorie` (`SCHULE` / `HOCHSCHULE`), `name`, `schultyp`, `strasse`, `plz`, `ort`, `telefon`, `fax`, `email`, `webseite` |
| `zweig` | Zweige einer Schule bzw. Bachelor-/Diplomstudien einer Hochschule (1413) | `id`, `schule_id`, `bezeichnung`, `schulstufe_von`, `schulstufe_bis` (beide können leer sein, bei Hochschulen immer leer) |
| `zweig_thema` | Themengebiete eines Zweigs (1798 Zuordnungen) | `zweig_id`, `reihenfolge` (0 = erstes Themengebiet, wird im Frontend vorausgewählt), `thema` (`prog`, `design`, `tech`, `biz`, `sci`, `lang`) |

**Wo sind die Hochschulen?** Es gibt keine eigene Tabelle dafür. Sie stehen in `schule` (Zeilen mit `kategorie = 'HOCHSCHULE'`,
IDs 214 bis 290, in phpMyAdmin also erst auf den hinteren Seiten), ihre Studien in `zweig`. Zum Nachschauen gibt es zwei
Sichten (Views, `schema/04_sichten.sql`), die das Backend nicht nutzt:

| Sicht | Inhalt |
|---|---|
| `hochschulen` | Nur die Hochschulen (77) |
| `hochschul_studien` | Ein Studium pro Zeile mit Hochschule, Abschluss (Bachelor/Diplom) und Themengebieten |

Nicht übernommen wurden die Daten der Schulleitung (Name, Titel) aus der XML, weil das Projekt sie nicht braucht.

## Schulliste aktualisieren

Die Listen liegen als XML im Frontend: `frontend/data/schulen_ooe.xml` (Schulen) und `frontend/data/hochschulen_oesterreich.xml`
(Hochschulen). Daraus wird `seed/01_schulen.sql` erzeugt. Das Skript bricht ab, wenn eine SKZ doppelt vorkommt oder
eine Einrichtung in beiden Listen steht:

```bash
python3 database/tools/generate_seed.py
```

Danach die Datenbank neu aufbauen (siehe unten) und im Frontend die eingebettete Kopie erneuern
(`cd frontend && python3 tools/sync-fallback.py`). `01_schulen.sql` nicht von Hand ändern, die Datei wird überschrieben.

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
Oder im Terminal: `docker exec pathmatch-db mysql -upathmatch -ppathmatch pathmatch -e "SELECT COUNT(*) FROM schule"` (soll 290 ergeben; `… WHERE kategorie='HOCHSCHULE'` soll 77 ergeben).

## Mögliche weitere Tabellen (Vorschlag, abgeleitet aus der Feature-Liste)

`benutzer`, `profil`, `kenntnis`, `note`, `zeugnis`, `angebot`, `favorit`, `meldung`
