#!/usr/bin/env python3
"""Erzeugt die Seed-Dateien in database/seed/ aus den Listen im Frontend:

    frontend/data/schulen_ooe.xml             -> Schulen (Oberösterreich)
    frontend/data/hochschulen_oesterreich.xml -> Hochschulen (ganz Österreich)
    frontend/data/angebote_dummy.xml          -> Angebote (Studium, Lehre, Praktikum, Job), erfunden
    frontend/data/angebote_adzuna.xml         -> echte Inserate von Adzuna (frontend/tools/adzuna_angebote.py)

Ergebnis:
    database/seed/01_stammdaten.sql   Bundesländer, Themen, Schultypen, Hochschultypen, Orte
    database/seed/02_schulen.sql      einrichtung, schule, zweig, zweig_thema
    database/seed/03_hochschulen.sql  einrichtung, hochschule, studium, studium_thema
    database/seed/04_angebote.sql     angebotsart, fachbereich, kenntnis, anbieter, angebot und Zubehör

Aufruf (im Projektordner):
    python3 database/tools/generate_seed.py

Die Listen im Prototyp (XML) und die Datenbank bleiben so aus einer Quelle befüllt.
Nach einer Änderung einer XML: Skript ausführen, die SQL-Dateien committen und die Datenbank neu aufbauen
(./reset-database.sh).
"""
import datetime
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "frontend" / "data"
SEED = ROOT / "database" / "seed"
SCHULEN_XML = DATA / "schulen_ooe.xml"
HOCHSCHULEN_XML = DATA / "hochschulen_oesterreich.xml"
# Alle Angebotslisten (wie OFFER_SOURCES in frontend/script.js). Kennungen müssen über alle Listen eindeutig sein.
ANGEBOTE_XMLS = [DATA / "angebote_dummy.xml", DATA / "angebote_adzuna.xml"]

# Ziffer in der Schulkennzahl bzw. Hochschul-ID = Bundesland
BUNDESLAENDER = {1: "Burgenland", 2: "Kärnten", 3: "Niederösterreich", 4: "Oberösterreich", 5: "Salzburg",
                 6: "Steiermark", 7: "Tirol", 8: "Vorarlberg", 9: "Wien"}
# Schlüssel wie im Frontend (TOPICS in script.js)
THEMEN = {"prog": "Programmieren", "design": "Design & Medien", "tech": "Elektronik & Technik",
          "biz": "Wirtschaft", "sci": "Naturwissenschaften", "lang": "Sprachen"}
DIPLOM_SUFFIX = " (Diplom)"
ANGEBOTSARTEN = ["Studium", "Lehre", "Praktikum", "Job"]
FACHBEREICHE = ["Informatik", "Medien & Design", "Technik", "Wirtschaft"]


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
    if isinstance(value, float):
        return f"{value:.5f}"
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


def zahl(el, tag, datei, name, von, bis, ganz=False):
    wert = text(el, tag)
    try:
        zahl_ = int(wert) if ganz else float(wert)
    except (TypeError, ValueError):
        sys.exit(f"{datei.name}: {name}: '{tag}' fehlt oder ist keine Zahl")
    if not von <= zahl_ <= bis:
        sys.exit(f"{datei.name}: {name}: '{tag}' muss zwischen {von} und {bis} liegen")
    return zahl_


def lies_angebote(datei):
    """Liest die Angebotsliste und prüft sie."""
    bundesland_ids = {name: i for i, name in BUNDESLAENDER.items()}
    angebote = []
    for nr, a in enumerate(ET.parse(datei).getroot().findall("Angebot"), start=1):
        kennung, titel = text(a, "Kennung"), text(a, "Titel")
        if not kennung or not titel:
            sys.exit(f"{datei.name}: Angebot Nr. {nr} ohne Kennung oder Titel")
        pflicht = {tag: text(a, tag) for tag in ("Art", "Fachbereich", "Anbieter", "AktualisiertAm")}
        for tag, wert in pflicht.items():
            if not wert:
                sys.exit(f"{datei.name}: {kennung}: '{tag}' fehlt")
        if pflicht["Art"] not in ANGEBOTSARTEN:
            sys.exit(f"{datei.name}: {kennung}: Art '{pflicht['Art']}' unbekannt (erlaubt: {', '.join(ANGEBOTSARTEN)})")
        if pflicht["Fachbereich"] not in FACHBEREICHE:
            sys.exit(f"{datei.name}: {kennung}: Fachbereich '{pflicht['Fachbereich']}' unbekannt (erlaubt: {', '.join(FACHBEREICHE)})")
        try:
            datetime.date.fromisoformat(pflicht["AktualisiertAm"])
        except ValueError:
            sys.exit(f"{datei.name}: {kennung}: AktualisiertAm muss JJJJ-MM-TT sein")
        o = a.find("Ort")
        if o is None or not text(o, "PLZ") or not text(o, "Name"):
            sys.exit(f"{datei.name}: {kennung}: Ort mit PLZ und Name fehlt")
        bundesland = text(o, "Bundesland")
        if bundesland not in bundesland_ids:
            sys.exit(f"{datei.name}: {kennung}: Bundesland '{bundesland}' unbekannt")

        def liste(wrap, item):
            return [" ".join((x.text or "").split()) for x in a.findall(f"{wrap}/{item}") if (x.text or "").strip()]

        kenntnisse = liste("Kenntnisse", "Kenntnis")
        if len(set(kenntnisse)) != len(kenntnisse):
            sys.exit(f"{datei.name}: {kennung}: eine Kenntnis kommt doppelt vor")
        fakten = []
        for f in a.findall("Fakten/Fakt"):
            bez, wert = text(f, "Bezeichnung"), text(f, "Wert")
            if not bez or not wert:
                sys.exit(f"{datei.name}: {kennung}: Fakt ohne Bezeichnung oder Wert")
            fakten.append((bez, wert))
        angebote.append({
            "kennung": kennung, "titel": titel, "untertitel": text(a, "Untertitel"), "art": pflicht["Art"],
            "fachbereich": pflicht["Fachbereich"], "anbieter": pflicht["Anbieter"],
            "plz": text(o, "PLZ"), "ort": text(o, "Name"), "bundesland": bundesland_ids[bundesland],
            "breitengrad": zahl(o, "Breitengrad", datei, kennung, -90, 90),
            "laengengrad": zahl(o, "Laengengrad", datei, kennung, -180, 180),
            "aktualisiert": pflicht["AktualisiertAm"],
            "match_basis": zahl(a, "MatchBasis", datei, kennung, 0, 100, ganz=True),
            "kenntnisse": kenntnisse,
            "hinweise": [("GRUND", t) for t in liste("Gruende", "Grund")]
                        + [("ERFUELLT", t) for t in liste("Erfuellt", "Punkt")]
                        + [("FEHLT", t) for t in liste("Fehlt", "Punkt")],
            "fakten": fakten, "bewerbung": text(a, "Bewerbung")})
        for feld, maximal in (("titel", 200), ("untertitel", 100), ("anbieter", 200), ("bewerbung", 255)):
            if len(angebote[-1][feld] or "") > maximal:
                sys.exit(f"{datei.name}: {kennung}: '{feld}' ist länger als {maximal} Zeichen (Spalte in der Datenbank)")
    kennungen = [a["kennung"] for a in angebote]
    for k in set(kennungen):
        if kennungen.count(k) > 1:
            sys.exit(f"{datei.name}: Kennung '{k}' kommt doppelt vor")
    return angebote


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
    angebote = [a for datei in ANGEBOTE_XMLS for a in lies_angebote(datei)]
    kennungen = [a["kennung"] for a in angebote]
    for k in sorted(set(kennungen)):
        if kennungen.count(k) > 1:
            sys.exit(f"Angebot '{k}' steht in mehreren Angebotslisten – Kennungen müssen eindeutig sein")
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
    # Orte der Angebote: Koordinaten merken; neue Orte kommen dazu. Die Datenbank speichert pro Ort nur einen Punkt.
    # Die Adzuna-Inserate haben oft leicht andere Koordinaten für denselben Ort (z. B. Linz): dann gilt der erste
    # Punkt (Listen in der Reihenfolge von ANGEBOTE_XMLS). Für die Entfernung macht das nur wenige hundert Meter aus.
    koordinaten, abweichend = {}, 0
    for a in angebote:
        schluessel = (a["plz"], a["ort"])
        if orte.setdefault(schluessel, a["bundesland"]) != a["bundesland"]:
            sys.exit(f"Ort {schluessel} ({a['kennung']}) gehört schon zu einem anderen Bundesland")
        punkt = (a["breitengrad"], a["laengengrad"])
        if koordinaten.setdefault(schluessel, punkt) != punkt:
            abweichend += 1
    if abweichend:
        print(f"Hinweis: {abweichend} Angebote haben für ihren Ort andere Koordinaten; es gilt jeweils der erste Punkt.")
    ort_ids = {k: i for i, k in enumerate(sorted(orte), start=1)}

    stamm = kopfzeile("den beiden XML-Listen",
                      f"{len(BUNDESLAENDER)} Bundesländer, {len(THEMEN)} Themen, {len(schultypen)} Schultypen, "
                      f"{len(hochschultypen)} Hochschultypen, {len(ort_ids)} Orte.")
    stamm += insert("bundesland", ["id", "name"], sorted(BUNDESLAENDER.items()))
    stamm += insert("thema", ["schluessel", "bezeichnung"], list(THEMEN.items()))
    stamm += insert("schultyp", ["id", "name"], [(i, n) for n, i in schultypen.items()])
    stamm += insert("hochschultyp", ["id", "name"], [(i, n) for n, i in hochschultypen.items()])
    stamm += insert("ort", ["id", "plz", "name", "bundesland_id", "breitengrad", "laengengrad"],
                    [(ort_ids[k], k[0], k[1], orte[k], *koordinaten.get(k, (None, None))) for k in sorted(ort_ids)])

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

    # Angebote
    arten = {n: i for i, n in enumerate(ANGEBOTSARTEN, start=1)}
    bereiche = {n: i for i, n in enumerate(FACHBEREICHE, start=1)}
    kenntnisse = {n: i for i, n in enumerate(sorted({k for a in angebote for k in a["kenntnisse"]}), start=1)}
    anbieter = {n: i for i, n in enumerate(sorted({a["anbieter"] for a in angebote}), start=1)}
    z_a, z_k, z_h, z_f = [], [], [], []
    for i, a in enumerate(angebote, start=1):
        z_a.append((i, a["kennung"], a["titel"], a["untertitel"], arten[a["art"]], bereiche[a["fachbereich"]],
                    anbieter[a["anbieter"]], ort_ids[(a["plz"], a["ort"])], a["aktualisiert"], a["match_basis"], a["bewerbung"]))
        z_k += [(i, pos, kenntnisse[k]) for pos, k in enumerate(a["kenntnisse"])]
        z_h += [(i, pos, art, t) for pos, (art, t) in enumerate(a["hinweise"])]
        z_f += [(i, pos, bez, wert) for pos, (bez, wert) in enumerate(a["fakten"])]
    datei_a = kopfzeile(" und ".join("frontend/data/" + d.name for d in ANGEBOTE_XMLS),
                        f"{len(angebote)} Angebote, {len(kenntnisse)} Kenntnisse, {len(anbieter)} Anbieter, "
                        f"{len(z_k)} Kenntnis-Zuordnungen, {len(z_h)} Hinweise, {len(z_f)} Fakten.")
    datei_a += insert("angebotsart", ["id", "name"], [(i, n) for n, i in arten.items()])
    datei_a += insert("fachbereich", ["id", "name"], [(i, n) for n, i in bereiche.items()])
    datei_a += insert("kenntnis", ["id", "name"], [(i, n) for n, i in kenntnisse.items()])
    datei_a += insert("anbieter", ["id", "name"], [(i, n) for n, i in anbieter.items()])
    datei_a += insert("angebot", ["id", "kennung", "titel", "untertitel", "angebotsart_id", "fachbereich_id", "anbieter_id",
                                  "ort_id", "aktualisiert_am", "match_basis", "bewerbung"], z_a)
    datei_a += insert("angebot_kenntnis", ["angebot_id", "reihenfolge", "kenntnis_id"], z_k)
    datei_a += insert("angebot_hinweis", ["angebot_id", "reihenfolge", "art", "text"], z_h)
    datei_a += insert("angebot_fakt", ["angebot_id", "reihenfolge", "bezeichnung", "wert"], z_f)

    SEED.mkdir(parents=True, exist_ok=True)
    for name, zeilen in (("01_stammdaten.sql", stamm), ("02_schulen.sql", datei_s), ("03_hochschulen.sql", datei_h),
                         ("04_angebote.sql", datei_a)):
        (SEED / name).write_text("\n".join(zeilen).rstrip("\n") + "\n", encoding="utf-8")
    print(f"database/seed: {len(schulen)} Schulen ({anzahl['zweig']} Zweige, {anzahl['zweig_thema']} Themen), "
          f"{len(hochschulen)} Hochschulen ({anzahl['studium']} Studien, {anzahl['studium_thema']} Themen), "
          f"{len(ort_ids)} Orte, {len(schultypen)} Schultypen, {len(hochschultypen)} Hochschultypen, "
          f"{len(angebote)} Angebote ({len(z_k)} Kenntnisse, {len(z_h)} Hinweise, {len(z_f)} Fakten)")


main()
