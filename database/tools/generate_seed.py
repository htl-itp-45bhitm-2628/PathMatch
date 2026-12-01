#!/usr/bin/env python3
"""Erzeugt database/seed/01_schulen.sql aus den Schullisten im Frontend:

    frontend/data/schulen_ooe.xml             -> kategorie 'SCHULE'
    frontend/data/hochschulen_oesterreich.xml -> kategorie 'HOCHSCHULE'

Aufruf (im Projektordner):
    python3 database/tools/generate_seed.py

Die Schullisten im Prototyp (XML) und die Datenbank bleiben so aus einer Quelle befüllt.
Nach einer Änderung einer XML: Skript ausführen, die SQL-Datei committen und die Datenbank neu aufbauen
(docker compose down -v, dann ./start-containers.sh).
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "frontend" / "data"
# (Datei, Kategorie) – Reihenfolge = Reihenfolge der IDs in der Datenbank
QUELLEN = [
    (DATA / "schulen_ooe.xml", "SCHULE"),
    (DATA / "hochschulen_oesterreich.xml", "HOCHSCHULE"),
]
OUT = ROOT / "database" / "seed" / "01_schulen.sql"
THEMEN = {"prog", "design", "tech", "biz", "sci", "lang"}


def text(el, tag):
    """Text eines Kindelements, getrimmt; None wenn leer oder nicht vorhanden."""
    child = el.find(tag)
    if child is None or child.text is None:
        return None
    value = " ".join(child.text.split())
    return value or None


def sql(value):
    """Wert als SQL-Literal (NULL, Zahl oder String mit Escaping)."""
    if value is None:
        return "NULL"
    if isinstance(value, int):
        return str(value)
    return "'" + value.replace("\\", "\\\\").replace("'", "''") + "'"


def stufe(el, tag):
    value = text(el, tag)
    return int(value) if value is not None else None


def main():
    schulen, zweige, themen = [], [], []
    seen_skz, seen_name = {}, {}
    zaehler = {}

    for datei, kategorie in QUELLEN:
        root = ET.parse(datei).getroot()
        zaehler[kategorie] = 0
        for s in root.findall("Schuldaten"):
            schule_id = len(schulen) + 1
            skz = text(s, "SKZ")
            name = text(s, "Schule")
            if not skz or not name:
                sys.exit(f"{datei.name}: Eintrag Nr. {zaehler[kategorie] + 1} ohne SKZ oder Name – bitte XML prüfen")
            if skz in seen_skz:
                sys.exit(f"SKZ {skz} kommt doppelt vor ({seen_skz[skz]} und {datei.name}) – bitte XML prüfen")
            # Gleiche Namen innerhalb einer Liste sind erlaubt (z. B. zwei Standorte), über Listen hinweg nicht:
            # sonst stünde eine Hochschule zweimal in der Auswahl.
            andere = seen_name.get(name.lower())
            if andere and andere != datei.name:
                sys.exit(f"'{name}' steht in {andere} und {datei.name} – bitte nur in einer Liste eintragen")
            seen_skz[skz] = datei.name
            seen_name.setdefault(name.lower(), datei.name)
            zaehler[kategorie] += 1
            schulen.append((schule_id, skz, kategorie, name, text(s, "Schultyp"), text(s, "Straße"), text(s, "PLZ"),
                            text(s, "Ort"), text(s, "Telefon"), text(s, "Fax"), text(s, "E-Mail"), text(s, "Webseite")))

            for z in s.findall("Zweige/Zweig"):
                bezeichnung = text(z, "Bezeichnung")
                if not bezeichnung:
                    continue
                zweig_id = len(zweige) + 1
                zweige.append((zweig_id, schule_id, bezeichnung, stufe(z, "SchulstufeVon"), stufe(z, "SchulstufeBis")))
                vorhanden = []
                for t in z.findall("Themengebiete/Themengebiet"):
                    key = (t.text or "").strip()
                    if key not in THEMEN:
                        sys.exit(f"Unbekanntes Themengebiet '{key}' bei {name} / {bezeichnung}")
                    if key not in vorhanden:
                        themen.append((zweig_id, len(vorhanden), key))
                        vorhanden.append(key)

    quellen = " und ".join("frontend/data/" + d.name for d, _ in QUELLEN)
    lines = [
        f"-- AUTOMATISCH ERZEUGT von database/tools/generate_seed.py aus {quellen}.",
        "-- Nicht von Hand ändern: XML anpassen und das Skript neu ausführen.",
        f"-- {len(schulen)} Einträge ({zaehler['SCHULE']} Schulen, {zaehler['HOCHSCHULE']} Hochschulen), "
        f"{len(zweige)} Zweige/Studien, {len(themen)} Themen-Zuordnungen.",
        "",
        "SET NAMES utf8mb4;",
        "",
        "INSERT INTO schule (id, skz, kategorie, name, schultyp, strasse, plz, ort, telefon, fax, email, webseite) VALUES",
    ]
    lines.append(",\n".join("(" + ", ".join(sql(v) for v in row) + ")" for row in schulen) + ";")
    lines += ["", "INSERT INTO zweig (id, schule_id, bezeichnung, schulstufe_von, schulstufe_bis) VALUES"]
    lines.append(",\n".join("(" + ", ".join(sql(v) for v in row) + ")" for row in zweige) + ";")
    lines += ["", "INSERT INTO zweig_thema (zweig_id, reihenfolge, thema) VALUES"]
    lines.append(",\n".join("(" + ", ".join(sql(v) for v in row) + ")" for row in themen) + ";")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {zaehler['SCHULE']} Schulen, {zaehler['HOCHSCHULE']} Hochschulen, "
          f"{len(zweige)} Zweige/Studien, {len(themen)} Themen")


main()
