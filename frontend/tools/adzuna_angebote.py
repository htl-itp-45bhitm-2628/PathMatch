#!/usr/bin/env python3
"""Holt echte Jobangebote (Jobs, Lehrstellen, Praktika) von der Adzuna-API und schreibt sie als
data/angebote_adzuna.xml, im selben Aufbau wie data/angebote_dummy.xml.

Anleitung (Key holen, Aufruf, Antwort lesen): docs/adzuna-api-anleitung.md

Aufruf (im Ordner frontend):
    python3 tools/adzuna_angebote.py                          Standard-Suchen in Oberösterreich (je 6 Treffer)
    python3 tools/adzuna_angebote.py --suche "lehrling|linz"  eigene Suche(n): "Suchbegriff|Ort"
    python3 tools/adzuna_angebote.py --anzahl 5 --tage 14     5 Treffer pro Suche, höchstens 14 Tage alt
    python3 tools/adzuna_angebote.py --aus-datei antwort.json eine gespeicherte Adzuna-Antwort umwandeln
                                                              (ohne Key, z. B. von einem curl-Aufruf)

Zugangsdaten: ADZUNA_APP_ID und ADZUNA_APP_KEY als Umgebungsvariablen oder in der .env im Projektordner.
Braucht nur Python 3 (keine Zusatzpakete).

Regeln der Umwandlung (Adzuna-Feld -> XML-Feld):
    id                        -> Kennung         "adzuna-" + id
    title                     -> Titel           ohne HTML
    contract_time / _type     -> Untertitel      z. B. "Vollzeit, unbefristet"
    title                     -> Art             Lehrling/Lehrstelle -> Lehre, Praktikum/Ferialjob -> Praktikum, sonst Job
    category.tag, title       -> Fachbereich     it-jobs -> Informatik, ...; ohne passende Kategorie entscheidet
                                                 der Titel (Grafik -> Medien & Design, ...), sonst übersprungen
    company.display_name      -> Anbieter
    location.area, lat/lon    -> Ort             PLZ kommt aus den Schul-/Hochschullisten (Adzuna liefert keine)
    created                   -> AktualisiertAm
    title + description       -> Kenntnisse      bekannte Kenntnisse (Java, Excel, ...), die im Text vorkommen
    salary_min / _max         -> Fakt "Gehalt"
    redirect_url              -> Bewerbung       Link zum Inserat (laut Adzuna-Bedingungen Pflicht)
"""
import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

FRONTEND = Path(__file__).resolve().parent.parent
ROOT = FRONTEND.parent
DATA = FRONTEND / "data"
ZIEL = DATA / "angebote_adzuna.xml"
API = "https://api.adzuna.com/v1/api/jobs/at/search/1"

# Standard-Suchen: "Suchbegriff|Ort". Gemischt, damit Lehre, Praktikum und Job in allen vier Fachbereichen vorkommen.
# Einzelne Begriffe finden bei Adzuna deutlich mehr als Wortkombinationen.
STANDARD_SUCHEN = [
    "lehrling|Oberösterreich",
    "lehre|Linz",
    "praktikum|Oberösterreich",
    "praktikum|Linz",
    "software|Linz",
    "junior|Linz",
    "grafik|Oberösterreich",
    "elektrotechnik|Oberösterreich",
]

BUNDESLAENDER = ["Burgenland", "Kärnten", "Niederösterreich", "Oberösterreich", "Salzburg",
                 "Steiermark", "Tirol", "Vorarlberg", "Wien"]

# Adzuna-Kategorie (category.tag) -> Fachbereich. Andere Kategorien (Pflege, Gastro, ...) passen nicht zu PathMatch.
FACHBEREICHE = {
    "it-jobs": "Informatik",
    "creative-design-jobs": "Medien & Design",
    "pr-advertising-marketing-jobs": "Medien & Design",
    "engineering-jobs": "Technik",
    "manufacturing-jobs": "Technik",
    "maintenance-jobs": "Technik",
    "trade-construction-jobs": "Technik",
    "energy-oil-gas-jobs": "Technik",
    "scientific-qa-jobs": "Technik",
    "accounting-finance-jobs": "Wirtschaft",
    "admin-jobs": "Wirtschaft",
    "consultancy-jobs": "Wirtschaft",
    "hr-jobs": "Wirtschaft",
    "sales-jobs": "Wirtschaft",
    "retail-jobs": "Wirtschaft",
    "customer-services-jobs": "Wirtschaft",
    "logistics-warehouse-jobs": "Wirtschaft",
}

# Kenntnisse wie in angebote_dummy.xml (Namen wie bei "Kenntnisse" im Frontend)
KENNTNISSE = ["Animation", "Buchhaltung", "C#", "C++", "Englisch", "Excel", "Figma", "Illustrator", "Java", "Linux",
              "Löten", "Marketing", "Mathematik", "Mikrocontroller", "Netzwerktechnik", "Photoshop", "Physik",
              "Präsentieren", "Python", "Robotik", "Schaltungstechnik", "Statistik", "UI/UX-Design", "Videoschnitt",
              "Webdesign"]

LEHRE = re.compile(r"lehrling|lehrstelle|lehrberuf|\blehre\b|apprentice", re.IGNORECASE)
# Stellen für Erfahrene passen nicht zur Zielgruppe (Schüler:innen von 14 bis 20)
ZU_ERFAHREN = re.compile(r"senior|\blead\b|head of|principal|architect|teamleit|abteilungsleit|leitung",
                         re.IGNORECASE)
PRAKTIKUM = re.compile(r"praktik|ferialjob|ferialpraxis|internship|\bintern\b", re.IGNORECASE)
# Adzuna ordnet viele österreichische Inserate keiner Kategorie zu ("unknown"). Dann entscheidet der Titel,
# in dieser Reihenfolge (das erste passende Muster gewinnt, z. B. "Design Engineer" -> Technik).
TITEL_FACHBEREICHE = [
    ("Informatik", re.compile(r"software|informatik|developer|programmier|applikationsentwick|\bIT\b|IT-|"
                              r"netzwerk|systemtechnik|systemadministr|devops|data|web|frontend|backend|fullstack|cloud",
                              re.IGNORECASE)),
    ("Technik", re.compile(r"elektro|mechatron|metall|maschinen|techni|kfz|installat|anlagen|produktion|konstrukt|"
                           r"tischler|schlosser|automatisier|automation|engineer|produktentwick|hkls|kunststoff|zerspan|schweiß|"
                           r"labor|chemie", re.IGNORECASE)),
    ("Medien & Design", re.compile(r"grafik|design|medien|marketing|social media|content|video|foto|werbe|"
                                   r"kommunikation|redakt", re.IGNORECASE)),
    ("Wirtschaft", re.compile(r"büro|kaufm|kauffrau|kaufleute|buchhalt|verkauf|einzelhandel|handel|controlling|"
                              r"finanz|personal|\bhr\b|vertrieb|sales|logistik|lager|bank|versicherung|assistenz|"
                              r"office|steuer|wirtschaft|betriebs", re.IGNORECASE)),
]


# ---------- Zugangsdaten ----------

def zugangsdaten():
    werte = {}
    env_datei = ROOT / ".env"
    if env_datei.exists():
        for zeile in env_datei.read_text(encoding="utf-8").splitlines():
            if "=" in zeile and not zeile.lstrip().startswith("#"):
                k, v = zeile.split("=", 1)
                werte[k.strip()] = v.strip().strip('"').strip("'")
    app_id = os.environ.get("ADZUNA_APP_ID") or werte.get("ADZUNA_APP_ID")
    app_key = os.environ.get("ADZUNA_APP_KEY") or werte.get("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        sys.exit("ADZUNA_APP_ID und ADZUNA_APP_KEY fehlen (Umgebungsvariablen oder .env im Projektordner).\n"
                 "Anleitung: docs/adzuna-api-anleitung.md")
    return app_id, app_key


# ---------- Abruf ----------

def suche(app_id, app_key, was, wo, anzahl, tage):
    parameter = {"app_id": app_id, "app_key": app_key, "results_per_page": anzahl, "content-type": "application/json"}
    if was:
        parameter["what"] = was
    if wo:
        parameter["where"] = wo
    if tage:
        parameter["max_days_old"] = tage
    url = API + "?" + urllib.parse.urlencode(parameter)
    for versuch in range(3):
        try:
            with urllib.request.urlopen(url, timeout=20) as antwort:
                return json.load(antwort)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f"Adzuna antwortet mit HTTP {e.code}: app_id oder app_key falsch?")
            if e.code >= 500 or e.code == 429:
                time.sleep(3 * (versuch + 1))  # Adzuna ist kurz überlastet: warten und nochmal
                continue
            print(f"  Warnung: HTTP {e.code} für '{was}|{wo}', Suche übersprungen")
            return {}
        except urllib.error.URLError as e:
            sys.exit(f"Adzuna nicht erreichbar: {e.reason}")
    print(f"  Warnung: Adzuna antwortet für '{was}|{wo}' nicht, Suche übersprungen")
    return {}


# ---------- Umwandlung ----------

def ohne_html(text):
    text = re.sub(r"<[^>]*>", "", text or "")
    for alt, neu in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'"), ("&nbsp;", " ")):
        text = text.replace(alt, neu)
    return " ".join(text.split())


def kuerzen(text, laenge):
    return text if text is None or len(text) <= laenge else text[:laenge - 1].rstrip() + "…"


def plz_verzeichnis():
    """Ortsname -> PLZ aus den vorhandenen Listen (Adzuna liefert keine PLZ). Bei mehreren PLZ die häufigste."""
    zaehler = {}
    for datei, ort_tag in (("schulen_ooe.xml", "Ort"), ("hochschulen_oesterreich.xml", "Ort")):
        pfad = DATA / datei
        if not pfad.exists():
            continue
        for el in ET.parse(pfad).getroot().iter():
            plz, ort = el.findtext("PLZ"), el.findtext(ort_tag)
            if plz and ort and not list(el.find(ort_tag)):
                zaehler.setdefault(ort.strip(), {}).setdefault(plz.strip(), 0)
                zaehler[ort.strip()][plz.strip()] += 1
    for o in ET.parse(DATA / "angebote_dummy.xml").getroot().iter("Ort"):
        plz, ort = o.findtext("PLZ"), o.findtext("Name")
        if plz and ort:
            zaehler.setdefault(ort, {}).setdefault(plz, 0)
            zaehler[ort][plz] += 1
    return {ort: max(plzs, key=plzs.get) for ort, plzs in zaehler.items()}


def angebotsart(titel):
    if LEHRE.search(titel):
        return "Lehre"
    if PRAKTIKUM.search(titel):
        return "Praktikum"
    return "Job"


def fachbereich(inserat, titel):
    bereich = FACHBEREICHE.get((inserat.get("category") or {}).get("tag"))
    if bereich is None:
        bereich = next((name for name, muster in TITEL_FACHBEREICHE if muster.search(titel)), None)
    return bereich


def untertitel(inserat):
    teile = []
    teile += {"full_time": ["Vollzeit"], "part_time": ["Teilzeit"]}.get(inserat.get("contract_time"), [])
    teile += {"permanent": ["unbefristet"], "contract": ["befristet"]}.get(inserat.get("contract_type"), [])
    return ", ".join(teile) or None


def kenntnisse(text):
    gefunden = []
    for k in KENNTNISSE:
        if re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", text, re.IGNORECASE):
            gefunden.append(k)
    return gefunden


def gehalt(inserat):
    def euro(betrag):
        return f"{round(float(betrag)):,}".replace(",", ".")
    lo, hi = inserat.get("salary_min"), inserat.get("salary_max")
    if lo is None and hi is None:
        return None
    if lo is not None and hi is not None and float(lo) != float(hi):
        text = f"{euro(lo)} – {euro(hi)} €"
    elif lo is not None:
        text = ("ab " if hi is None else "") + f"{euro(lo)} €"
    else:
        text = f"bis {euro(hi)} €"
    if str(inserat.get("salary_is_predicted")) == "1":
        text += " (geschätzt)"
    return text


def umwandeln(inserat, plz_von):
    """Ein Adzuna-Inserat -> dict mit den Feldern von angebote_dummy.xml, oder (None, Grund) zum Überspringen."""
    if not inserat.get("id") or not inserat.get("title"):
        return None, "ohne ID oder Titel"
    titel = kuerzen(ohne_html(inserat["title"]), 200)
    if ZU_ERFAHREN.search(titel):
        return None, "Stelle für Erfahrene"
    bereich = fachbereich(inserat, titel)
    if bereich is None:
        kategorie = (inserat.get("category") or {}).get("label") or "?"
        return None, f"Kategorie '{kategorie}', Titel passt zu keinem Fachbereich"
    lage = inserat.get("location") or {}
    area = lage.get("area") or []
    ort = area[-1] if len(area) >= 3 else (lage.get("display_name") or "").split(",")[0].strip()
    bundesland = area[1] if len(area) >= 2 and area[1] in BUNDESLAENDER else None
    try:
        datum = datetime.datetime.fromisoformat(inserat["created"].replace("Z", "+00:00")).date().isoformat()
    except (KeyError, ValueError, AttributeError):
        datum = datetime.date.today().isoformat()
    fakten = []
    if gehalt(inserat):
        fakten.append(("Gehalt (brutto/Jahr)", gehalt(inserat)))
    fakten.append(("Quelle", "Adzuna"))
    return {
        "Kennung": "adzuna-" + str(inserat["id"]),
        "Titel": titel,
        "Untertitel": untertitel(inserat),
        "Art": angebotsart(titel),
        "Fachbereich": bereich,
        "Anbieter": kuerzen(ohne_html((inserat.get("company") or {}).get("display_name")) or "Unbekannte Firma", 200),
        "Ort": {"PLZ": plz_von.get(ort), "Name": ort or None, "Bundesland": bundesland,
                "Breitengrad": inserat.get("latitude"), "Laengengrad": inserat.get("longitude")},
        "AktualisiertAm": datum,
        "MatchBasis": 0,
        "Kenntnisse": kenntnisse(titel + " " + ohne_html(inserat.get("description"))),
        "Fakten": fakten,
        "Bewerbung": inserat.get("redirect_url"),
    }, None


# ---------- XML schreiben ----------

KOPF = """<?xml version="1.0" encoding="UTF-8"?>
<!--
  ECHTE ANGEBOTE von Adzuna (https://www.adzuna.at), abgerufen am {datum}.
  Erzeugt mit tools/adzuna_angebote.py, Suchen: {aufruf}
  Aufbau wie angebote_dummy.xml. Anleitung und Feld-Zuordnung: docs/adzuna-api-anleitung.md

  Hinweise:
    - MatchBasis ist 0: echte Inserate haben keine Demo-Übereinstimmung, die rechnet später das Matching.
    - Gruende, Erfuellt und Fehlt liefert Adzuna nicht.
    - Bewerbung ist der Link zum Inserat bei Adzuna (laut Adzuna-Bedingungen muss man sich darüber bewerben,
      und neben den Angeboten muss ein verlinktes Adzuna-Logo stehen).
    - Orte, deren PLZ nicht in unseren Listen steht, sind mit dem Kommentar "PLZ fehlt" markiert:
      bitte von Hand nachtragen (generate_seed.py braucht die PLZ).
-->
"""


def element(eltern, tag, wert):
    if wert is not None and wert != "":
        ET.SubElement(eltern, tag).text = str(wert)


def schreibe(angebote, aufruf):
    wurzel = ET.Element("Angebote")
    for a in angebote:
        el = ET.SubElement(wurzel, "Angebot")
        for tag in ("Kennung", "Titel", "Untertitel", "Art", "Fachbereich", "Anbieter"):
            element(el, tag, a[tag])
        ort = ET.SubElement(el, "Ort")
        if not a["Ort"]["PLZ"]:
            ort.append(ET.Comment(" PLZ fehlt "))
        for tag in ("PLZ", "Name", "Bundesland", "Breitengrad", "Laengengrad"):
            element(ort, tag, a["Ort"][tag])
        element(el, "AktualisiertAm", a["AktualisiertAm"])
        element(el, "MatchBasis", a["MatchBasis"])
        if a["Kenntnisse"]:
            k = ET.SubElement(el, "Kenntnisse")
            for name in a["Kenntnisse"]:
                element(k, "Kenntnis", name)
        f = ET.SubElement(el, "Fakten")
        for bez, wert in a["Fakten"]:
            fakt = ET.SubElement(f, "Fakt")
            element(fakt, "Bezeichnung", bez)
            element(fakt, "Wert", wert)
        element(el, "Bewerbung", a["Bewerbung"])
    ET.indent(wurzel, space="  ")
    # "--" ist in XML-Kommentaren verboten
    text = KOPF.format(datum=datetime.date.today().isoformat(), aufruf=aufruf.replace("--", "–"))
    ZIEL.write_text(text + ET.tostring(wurzel, encoding="unicode") + "\n", encoding="utf-8")


# ---------- Hauptprogramm ----------

def main():
    parser = argparse.ArgumentParser(description="Echte Jobangebote von Adzuna als data/angebote_adzuna.xml")
    parser.add_argument("--suche", action="append", metavar='"BEGRIFF|ORT"',
                        help="eigene Suche, mehrfach möglich (Standard: Mischung aus Lehre, Praktikum, Job in OÖ)")
    parser.add_argument("--anzahl", type=int, default=6, help="Treffer pro Suche (max. 50, Standard 6)")
    parser.add_argument("--tage", type=int, default=30, help="höchstens so viele Tage alt (Standard 30)")
    parser.add_argument("--aus-datei", type=Path, help="gespeicherte Adzuna-Antwort (JSON) umwandeln, ohne Abruf")
    args = parser.parse_args()

    if args.aus_datei:
        antworten = [("(Datei)", json.loads(args.aus_datei.read_text(encoding="utf-8")))]
    else:
        app_id, app_key = zugangsdaten()
        antworten = []
        for s in args.suche or STANDARD_SUCHEN:
            was, _, wo = s.partition("|")
            print(f"Suche: {was.strip() or '(alles)'} in {wo.strip() or 'Österreich'} ...")
            antworten.append((s, suche(app_id, app_key, was.strip(), wo.strip(), min(args.anzahl, 50), args.tage)))
            time.sleep(1.5)  # Adzuna nicht zu schnell hintereinander abfragen

    plz_von = plz_verzeichnis()
    angebote, gesehen = [], set()
    for s, antwort in antworten:
        for inserat in antwort.get("results") or []:
            angebot, grund = umwandeln(inserat, plz_von)
            if angebot is None:
                print(f"  übersprungen: {ohne_html(inserat.get('title'))[:60]} ({grund})")
                continue
            # Firmen stellen dieselbe Stelle oft mehrmals ein: gleiche ID oder gleicher Titel/Firma/Ort nur einmal
            schluessel = {angebot["Kennung"], (angebot["Titel"].lower(), angebot["Anbieter"], angebot["Ort"]["Name"])}
            if schluessel & gesehen:
                continue
            gesehen |= schluessel
            angebote.append(angebot)

    schreibe(angebote, "; ".join(s for s, _ in antworten))
    ohne_plz = sum(1 for a in angebote if not a["Ort"]["PLZ"])
    print(f"\n{len(angebote)} Angebote -> {ZIEL.relative_to(ROOT)}")
    for art in ("Lehre", "Praktikum", "Job"):
        print(f"  {art}: {sum(1 for a in angebote if a['Art'] == art)}")
    if ohne_plz:
        print(f"  {ohne_plz} ohne PLZ: in der Datei nach 'PLZ fehlt' suchen und von Hand nachtragen")


if __name__ == "__main__":
    main()
