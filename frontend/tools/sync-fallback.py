#!/usr/bin/env python3
"""Erzeugt data/schulen-fallback.js (Schullisten) und data/angebote-fallback.js (Angebote) aus den XML-Dateien in data/.

Warum? Öffnet man index.html per Doppelklick (file://), erlaubt der Browser weder fetch() aufs Backend noch
auf die XML-Dateien. Dann nutzt der Prototyp diese eingebettete Kopie. Über einen lokalen Server
(z. B. `python3 -m http.server` oder ./start-containers.sh) gelten das Backend bzw. die XML-Dateien.

Nach jeder Änderung an einer der Listen einmal ausführen (im Ordner frontend):
    python3 tools/sync-fallback.py

Die Liste der Dateien muss zu SCHOOL_SOURCES in script.js passen. Erzeugt außerdem data/angebote-fallback.js
aus den Angebotslisten (OFFER_SOURCES, wie in script.js).
"""
import json
import pathlib
import xml.dom.minidom

root = pathlib.Path(__file__).resolve().parent.parent
SOURCES = {  # kind -> Datei (wie SCHOOL_SOURCES in script.js)
    "schule": "data/schulen_ooe.xml",
    "hochschule": "data/hochschulen_oesterreich.xml",
}

embedded = {}
for kind, rel in SOURCES.items():
    xml_text = (root / rel).read_text(encoding="utf-8")
    xml.dom.minidom.parseString(xml_text.encode("utf-8"))  # bricht mit Fehlermeldung ab, wenn das XML kaputt ist
    embedded[kind] = xml_text

out = (
    "/* AUTOMATISCH ERZEUGT aus " + " und ".join(SOURCES.values()) + " (python3 tools/sync-fallback.py).\n"
    "   Nicht von Hand ändern. Wird nur genutzt, wenn weder das Backend noch die XML-Dateien per fetch()\n"
    "   geladen werden können (Öffnen per Doppelklick). */\n"
    "window.PATHMATCH_SCHULEN_XML = " + json.dumps(embedded, ensure_ascii=False, indent=0) + ";\n"
)
target = root / "data" / "schulen-fallback.js"
target.write_text(out, encoding="utf-8")
print(f"{target.relative_to(root)} geschrieben ({len(out)} Zeichen, Listen: {', '.join(SOURCES)})")

# Angebote (Studium, Lehre, Praktikum, Job): eigene Datei, gleiche Idee. Muss zu OFFER_SOURCES in script.js passen.
OFFER_SOURCES = ["data/angebote_dummy.xml", "data/angebote_adzuna.xml"]
offers = {}
for rel in OFFER_SOURCES:
    xml_text = (root / rel).read_text(encoding="utf-8")
    xml.dom.minidom.parseString(xml_text.encode("utf-8"))
    offers[rel] = xml_text
offers_out = (
    "/* AUTOMATISCH ERZEUGT aus " + " und ".join(OFFER_SOURCES) + " (python3 tools/sync-fallback.py).\n"
    "   Nicht von Hand ändern. Wird nur genutzt, wenn weder das Backend noch die XML-Dateien per fetch()\n"
    "   geladen werden können (Öffnen per Doppelklick). */\n"
    "window.PATHMATCH_ANGEBOTE_XML = " + json.dumps(offers, ensure_ascii=False, indent=0) + ";\n"
)
offers_target = root / "data" / "angebote-fallback.js"
offers_target.write_text(offers_out, encoding="utf-8")
print(f"{offers_target.relative_to(root)} geschrieben ({len(offers_out)} Zeichen, Listen: {', '.join(OFFER_SOURCES)})")
