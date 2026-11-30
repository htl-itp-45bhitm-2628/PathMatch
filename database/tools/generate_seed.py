#!/usr/bin/env python3
"""Erzeugt database/seed/01_schulen.sql aus frontend/data/schulen_ooe.xml.

Aufruf (im Projektordner):
    python3 database/tools/generate_seed.py

Die Schulliste im Prototyp (XML) und die Datenbank bleiben so aus einer Quelle befüllt.
Nach einer Änderung der XML: Skript ausführen, die SQL-Datei committen und die Datenbank neu aufbauen
(docker compose down -v, dann ./start-containers.sh).
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
XML = ROOT / "frontend" / "data" / "schulen_ooe.xml"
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
    root = ET.parse(XML).getroot()
    schulen, zweige, themen = [], [], []
    seen_skz = set()

    for schule_id, s in enumerate(root.findall("Schuldaten"), start=1):
        skz = text(s, "SKZ")
        name = text(s, "Schule")
        if not skz or not name:
            sys.exit(f"Schule Nr. {schule_id} ohne SKZ oder Name – bitte XML prüfen")
        if skz in seen_skz:
            sys.exit(f"SKZ {skz} kommt doppelt vor – bitte XML prüfen")
        seen_skz.add(skz)
        schulen.append((schule_id, skz, name, text(s, "Schultyp"), text(s, "Straße"), text(s, "PLZ"),
                        text(s, "Ort"), text(s, "Telefon"), text(s, "Fax"), text(s, "E-Mail"), text(s, "Webseite")))

        for z in s.findall("Zweige/Zweig"):
            bezeichnung = text(z, "Bezeichnung")
            if not bezeichnung:
                continue
            zweig_id = len(zweige) + 1
            zweige.append((zweig_id, schule_id, bezeichnung, stufe(z, "SchulstufeVon"), stufe(z, "SchulstufeBis")))
            for t in z.findall("Themengebiete/Themengebiet"):
                key = (t.text or "").strip()
                if key not in THEMEN:
                    sys.exit(f"Unbekanntes Themengebiet '{key}' bei {name} / {bezeichnung}")
                if (zweig_id, key) not in themen:
                    themen.append((zweig_id, key))

    lines = [
        "-- AUTOMATISCH ERZEUGT von database/tools/generate_seed.py aus frontend/data/schulen_ooe.xml.",
        "-- Nicht von Hand ändern: XML anpassen und das Skript neu ausführen.",
        f"-- {len(schulen)} Schulen, {len(zweige)} Zweige, {len(themen)} Themen-Zuordnungen.",
        "",
        "SET NAMES utf8mb4;",
        "",
        "INSERT INTO schule (id, skz, name, schultyp, strasse, plz, ort, telefon, fax, email, webseite) VALUES",
    ]
    lines.append(",\n".join("(" + ", ".join(sql(v) for v in row) + ")" for row in schulen) + ";")
    lines += ["", "INSERT INTO zweig (id, schule_id, bezeichnung, schulstufe_von, schulstufe_bis) VALUES"]
    lines.append(",\n".join("(" + ", ".join(sql(v) for v in row) + ")" for row in zweige) + ";")
    lines += ["", "INSERT INTO zweig_thema (zweig_id, thema) VALUES"]
    lines.append(",\n".join("(" + ", ".join(sql(v) for v in row) + ")" for row in themen) + ";")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(schulen)} Schulen, {len(zweige)} Zweige, {len(themen)} Themen")


main()
