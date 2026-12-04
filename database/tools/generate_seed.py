#!/usr/bin/env python3
"""Erzeugt die Seed-Dateien in database/seed/ aus den Listen im Frontend:

    frontend/data/schulen_ooe.xml             -> Schulen (Oberösterreich)
    frontend/data/hochschulen_oesterreich.xml -> Hochschulen (ganz Österreich)

Ergebnis:
    database/seed/01_stammdaten.sql   Bundesländer, Themen, Schultypen, Hochschultypen, Orte
    database/seed/02_schulen.sql      einrichtung, schule, zweig, zweig_thema
    database/seed/03_hochschulen.sql  einrichtung, hochschule, studium, studium_thema

Aufruf (im Projektordner):
    python3 database/tools/generate_seed.py

Die Listen im Prototyp (XML) und die Datenbank bleiben so aus einer Quelle befüllt.
Nach einer Änderung einer XML: Skript ausführen, die SQL-Dateien committen und die Datenbank neu aufbauen
(./reset-database.sh).
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "frontend" / "data"
SEED = ROOT / "database" / "seed"
SCHULEN_XML = DATA / "schulen_ooe.xml"
HOCHSCHULEN_XML = DATA / "hochschulen_oesterreich.xml"

# Ziffer in der Schulkennzahl bzw. Hochschul-ID = Bundesland
BUNDESLAENDER = {1: "Burgenland", 2: "Kärnten", 3: "Niederösterreich", 4: "Oberösterreich", 5: "Salzburg",
                 6: "Steiermark", 7: "Tirol", 8: "Vorarlberg", 9: "Wien"}
# Schlüssel wie im Frontend (TOPICS in script.js)
THEMEN = {"prog": "Programmieren", "design": "Design & Medien", "tech": "Elektronik & Technik",
          "biz": "Wirtschaft", "sci": "Naturwissenschaften", "lang": "Sprachen"}
DIPLOM_SUFFIX = " (Diplom)"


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


def insert(tabelle, spalten, zeilen):
    if not zeilen:
        return []
    kopf = f"INSERT INTO {tabelle} ({', '.join(spalten)}) VALUES"
    return [kopf, ",\n".join("(" + ", ".join(sql(v) for v in z) + ")" for z in zeilen) + ";", ""]


def bundesland_aus(kennung, datei):
    """Schulkennzahl '410427' -> 4, Hochschul-ID 'HS402' -> 4."""
    ziffer = kennung[2] if kennung.startswith("HS") else kennung[0]
    if not ziffer.isdigit() or int(ziffer) not in BUNDESLAENDER:
        sys.exit(f"{datei.name}: Aus '{kennung}' lässt sich kein Bundesland ableiten (erwartet: Ziffer 1 bis 9)")
    return int(ziffer)


def lies(datei, art):
    """Liest eine Liste und prüft sie. Gibt Einträge als Dicts zurück."""
    eintraege = []
    for nr, s in enumerate(ET.parse(datei).getroot().findall("Schuldaten"), start=1):
        kennung = text(s, "SKZ")
        name = text(s, "Schule")
        typ = text(s, "Schultyp")
        if not kennung or not name or not typ:
            sys.exit(f"{datei.name}: Eintrag Nr. {nr} ohne SKZ, Name oder Schultyp – bitte XML prüfen")
        plz, ort = text(s, "PLZ"), text(s, "Ort")
        if bool(plz) != bool(ort):
            sys.exit(f"{datei.name}: {name}: PLZ und Ort müssen beide angegeben sein oder beide fehlen")
        zweige = []
        for z in s.findall("Zweige/Zweig"):
            bezeichnung = text(z, "Bezeichnung")
            if not bezeichnung:
                continue
            von, bis = text(z, "SchulstufeVon"), text(z, "SchulstufeBis")
            themen = []
            for t in z.findall("Themengebiete/Themengebiet"):
                key = (t.text or "").strip()
                if key not in THEMEN:
                    sys.exit(f"Unbekanntes Themengebiet '{key}' bei {name} / {bezeichnung}")
                if key not in themen:
                    themen.append(key)
            zweige.append({"bezeichnung": bezeichnung, "von": int(von) if von else None,
                           "bis": int(bis) if bis else None, "themen": themen})
        eintraege.append({
            "art": art, "kennung": kennung, "name": name, "typ": typ, "strasse": text(s, "Straße"),
            "plz": plz, "ort": ort, "telefon": text(s, "Telefon"), "fax": text(s, "Fax"),
            "email": text(s, "E-Mail"), "webseite": text(s, "Webseite"),
            "bundesland": bundesland_aus(kennung, datei), "zweige": zweige})
    return eintraege


def pruefe(schulen, hochschulen):
    gesehen = {}
    for e in schulen + hochschulen:
        if e["kennung"] in gesehen:
            sys.exit(f"Kennung {e['kennung']} kommt doppelt vor – bitte XML prüfen")
        gesehen[e["kennung"]] = e["art"]
    # Gleiche Namen innerhalb einer Liste sind erlaubt (z. B. zwei Standorte), über Listen hinweg nicht:
    # sonst stünde eine Hochschule zweimal in der Auswahl.
    namen_schulen = {e["name"].lower() for e in schulen}
    for e in hochschulen:
        if e["name"].lower() in namen_schulen:
            sys.exit(f"'{e['name']}' steht in beiden Listen – bitte nur in einer eintragen")
    # Innerhalb einer Einrichtung darf ein Zweig/Studium nicht doppelt vorkommen (UNIQUE-Schlüssel in der Datenbank)
    for e in schulen + hochschulen:
        namen = [z["bezeichnung"] for z in e["zweige"]]
        for n in set(namen):
            if namen.count(n) > 1:
                sys.exit(f"{e['name']}: '{n}' kommt doppelt vor")


def kopfzeile(datei, inhalt):
    return ["-- AUTOMATISCH ERZEUGT von database/tools/generate_seed.py aus " + datei + ".",
            "-- Nicht von Hand ändern: XML anpassen und das Skript neu ausführen.",
            f"-- {inhalt}", "", "SET NAMES utf8mb4;", ""]


def main():
    schulen = lies(SCHULEN_XML, "SCHULE")
    hochschulen = lies(HOCHSCHULEN_XML, "HOCHSCHULE")
    pruefe(schulen, hochschulen)
    alle = schulen + hochschulen

    # ---- Stammdaten: stabile IDs durch Sortieren ----
    schultypen = {n: i for i, n in enumerate(sorted({e["typ"] for e in schulen}), start=1)}
    hochschultypen = {n: i for i, n in enumerate(sorted({e["typ"] for e in hochschulen}), start=1)}
    orte = {}
    for e in alle:
        if e["plz"]:
            schluessel = (e["plz"], e["ort"])
            if orte.setdefault(schluessel, e["bundesland"]) != e["bundesland"]:
                sys.exit(f"Ort {schluessel} gehört laut Kennungen zu zwei Bundesländern – bitte XML prüfen")
    ort_ids = {k: i for i, k in enumerate(sorted(orte), start=1)}

    stamm = kopfzeile("den beiden XML-Listen",
                      f"{len(BUNDESLAENDER)} Bundesländer, {len(THEMEN)} Themen, {len(schultypen)} Schultypen, "
                      f"{len(hochschultypen)} Hochschultypen, {len(ort_ids)} Orte.")
    stamm += insert("bundesland", ["id", "name"], sorted(BUNDESLAENDER.items()))
    stamm += insert("thema", ["schluessel", "bezeichnung"], list(THEMEN.items()))
    stamm += insert("schultyp", ["id", "name"], [(i, n) for n, i in schultypen.items()])
    stamm += insert("hochschultyp", ["id", "name"], [(i, n) for n, i in hochschultypen.items()])
    stamm += insert("ort", ["id", "plz", "name", "bundesland_id"],
                    [(ort_ids[k], k[0], k[1], orte[k]) for k in sorted(ort_ids)])

    # ---- Einrichtungen: IDs fortlaufend, zuerst Schulen, dann Hochschulen ----
    def einrichtungen(liste, start):
        return [(start + i, e["name"], e["strasse"], ort_ids.get((e["plz"], e["ort"])), e["telefon"], e["fax"],
                 e["email"], e["webseite"]) for i, e in enumerate(liste)]

    spalten_e = ["id", "name", "strasse", "ort_id", "telefon", "fax", "email", "webseite"]
    anzahl = {"zweig": 0, "zweig_thema": 0, "studium": 0, "studium_thema": 0}

    # Schulen
    zeilen_s, zeilen_z, zeilen_zt = [], [], []
    for i, e in enumerate(schulen, start=1):
        zeilen_s.append((i, e["kennung"], schultypen[e["typ"]]))
        for z in e["zweige"]:
            anzahl["zweig"] += 1
            zid = anzahl["zweig"]
            zeilen_z.append((zid, i, z["bezeichnung"], z["von"], z["bis"]))
            for pos, t in enumerate(z["themen"]):
                zeilen_zt.append((zid, pos, t))
    anzahl["zweig_thema"] = len(zeilen_zt)
    datei_s = kopfzeile("frontend/data/schulen_ooe.xml",
                        f"{len(schulen)} Schulen, {anzahl['zweig']} Zweige, {len(zeilen_zt)} Themen-Zuordnungen.")
    datei_s += insert("einrichtung", spalten_e, einrichtungen(schulen, 1))
    datei_s += insert("schule", ["id", "skz", "schultyp_id"], zeilen_s)
    datei_s += insert("zweig", ["id", "schule_id", "bezeichnung", "schulstufe_von", "schulstufe_bis"], zeilen_z)
    datei_s += insert("zweig_thema", ["zweig_id", "reihenfolge", "thema"], zeilen_zt)

    # Hochschulen
    start = len(schulen) + 1
    zeilen_h, zeilen_st, zeilen_stt = [], [], []
    for i, e in enumerate(hochschulen, start=start):
        zeilen_h.append((i, e["kennung"], hochschultypen[e["typ"]]))
        for z in e["zweige"]:
            name, abschluss = z["bezeichnung"], "BACHELOR"
            if name.endswith(DIPLOM_SUFFIX):
                name, abschluss = name[:-len(DIPLOM_SUFFIX)].rstrip(), "DIPLOM"
            anzahl["studium"] += 1
            sid = anzahl["studium"]
            zeilen_st.append((sid, i, name, abschluss))
            for pos, t in enumerate(z["themen"]):
                zeilen_stt.append((sid, pos, t))
    anzahl["studium_thema"] = len(zeilen_stt)
    datei_h = kopfzeile("frontend/data/hochschulen_oesterreich.xml",
                        f"{len(hochschulen)} Hochschulen, {anzahl['studium']} Studien, {len(zeilen_stt)} Themen-Zuordnungen.")
    datei_h += insert("einrichtung", spalten_e, einrichtungen(hochschulen, start))
    datei_h += insert("hochschule", ["id", "kennung", "hochschultyp_id"], zeilen_h)
    datei_h += insert("studium", ["id", "hochschule_id", "bezeichnung", "abschluss"], zeilen_st)
    datei_h += insert("studium_thema", ["studium_id", "reihenfolge", "thema"], zeilen_stt)

    SEED.mkdir(parents=True, exist_ok=True)
    for name, zeilen in (("01_stammdaten.sql", stamm), ("02_schulen.sql", datei_s), ("03_hochschulen.sql", datei_h)):
        (SEED / name).write_text("\n".join(zeilen).rstrip("\n") + "\n", encoding="utf-8")
    print(f"database/seed: {len(schulen)} Schulen ({anzahl['zweig']} Zweige, {anzahl['zweig_thema']} Themen), "
          f"{len(hochschulen)} Hochschulen ({anzahl['studium']} Studien, {anzahl['studium_thema']} Themen), "
          f"{len(ort_ids)} Orte, {len(schultypen)} Schultypen, {len(hochschultypen)} Hochschultypen")


main()
