#!/bin/bash
# Baut die Datenbank neu auf: LÖSCHT ALLE DATEN in der Datenbank und spielt danach database/schema/*.sql und
# database/seed/*.sql neu ein. Nötig nach jeder Änderung an diesen Dateien (z. B. nach dem Update auf Hochschulen),
# weil die SQL-Skripte nur beim allerersten Start mit leerer Datenbank laufen.
#   ./reset-database.sh         danach wie ./start-containers.sh
#   ./reset-database.sh full    danach wie ./start-containers.sh full
cd "$(dirname "$0")"
docker compose --profile full down -v
./start-containers.sh "$@"
