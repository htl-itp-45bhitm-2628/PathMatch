#!/usr/bin/env python3
"""Holt echte Jobangebote (Jobs, Lehrstellen, Praktika) von der Adzuna-API und schreibt sie als
data/angebote_adzuna.xml, im selben Aufbau wie data/angebote_dummy.xml.

Anleitung (Key holen, Aufruf, Antwort lesen): docs/adzuna-api-anleitung.md

Aufruf (im Ordner frontend):
    python3 tools/adzuna_angebote.py                          Standard: Lehre, Praktikum, Junior-Jobs in OÖ
    python3 tools/adzuna_angebote.py --suche "lehrling|linz"  eigene Suche(n): "Wörter|Ort" (eines der Wörter reicht)
    python3 tools/adzuna_angebote.py --seiten 1 --tage 14     nur 50 Treffer, höchstens 14 Tage alt
    python3 tools/adzuna_angebote.py --neu                    sofort neu abrufen, auch wenn der Cache jung ist
    python3 tools/adzuna_angebote.py --status                 nur anzeigen, wie viele Abrufe verbraucht sind
    python3 tools/adzuna_angebote.py --aus-datei antwort.json eine gespeicherte Adzuna-Antwort umwandeln
                                                              (ohne Key, z. B. von einem curl-Aufruf)

Abrufe sparen (der kostenlose Key hat ein Monatslimit):
    - Ein Lauf braucht Suchen x Seiten Abrufe, Standard 1 x 2 = 2 (100 Inserate).
    - Die Antworten landen in .adzuna-cache.json im Projektordner (nicht im Git). Ist der letzte echte Abruf
      jünger als 3 Tage (--min-tage), nimmt das Skript den Cache und fragt Adzuna nicht. So wird höchstens
      etwa 2-mal pro Woche wirklich abgerufen, man kann das Skript aber beliebig oft starten.
    - Vor jedem Abruf zählt das Skript die Abrufe der letzten 30 Tage. Würde der Lauf das Limit überschreiten
      (Standard 25, --limit oder ADZUNA_LIMIT_MONAT), bricht es ab und nimmt den Cache, auch mit --neu.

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
API = "https://api.adzuna.com/v1/api/jobs/at/search/{seite}"
CACHE = ROOT / ".adzuna-cache.json"

# Standard-Suche: "Wörter|Ort". Adzuna sucht mit what_or, also reicht EINES der Wörter. Damit kommen Lehre, Praktikum
# und Einstiegsjobs mit einem einzigen Abruf pro Seite (50 Inserate).
STANDARD_SUCHEN = ["lehrling lehre praktikum praktikant ferialjob junior|Oberösterreich"]
STANDARD_SEITEN = 2
STANDARD_MIN_TAGE = 3     # frühestens nach 3 Tagen wieder echt abrufen (= etwa 2-mal pro Woche)
STANDARD_LIMIT = 25       # Abrufe pro 30 Tage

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

def einstellung(name):
    """Wert aus der Umgebung oder aus der .env im Projektordner (Umgebung gewinnt)."""
    if os.environ.get(name):
        return os.environ[name]
    env_datei = ROOT / ".env"
    if env_datei.exists():
        for zeile in env_datei.read_text(encoding="utf-8").splitlines():
            if "=" in zeile and not zeile.lstrip().startswith("#"):
                k, v = zeile.split("=", 1)
                if k.strip() == name:
                    return v.strip().strip('"').strip("'") or None
    return None


def zugangsdaten():
    app_id, app_key = einstellung("ADZUNA_APP_ID"), einstellung("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        sys.exit("ADZUNA_APP_ID und ADZUNA_APP_KEY fehlen (Umgebungsvariablen oder .env im Projektordner).\n"
                 "Anleitung: docs/adzuna-api-anleitung.md")
    return app_id, app_key


# ---------- Abruf ----------

def suche(app_id, app_key, was, wo, seite, tage, zaehle_abruf):
    """Eine Seite (50 Inserate) von Adzuna. zaehle_abruf() wird vor JEDEM HTTP-Aufruf aufgerufen (fürs Limit)."""
    parameter = {"app_id": app_id, "app_key": app_key, "results_per_page": 50, "content-type": "application/json"}
    if was:
        parameter["what_or"] = was
    if wo:
        parameter["where"] = wo
    if tage:
        parameter["max_days_old"] = tage
    url = API.format(seite=seite) + "?" + urllib.parse.urlencode(parameter)
    for versuch in range(2):  # höchstens 1 Wiederholung, jeder Versuch zählt als Abruf
        zaehle_abruf()
        try:
            with urllib.request.urlopen(url, timeout=20) as antwort:
                return json.load(antwort)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f"Adzuna antwortet mit HTTP {e.code}: app_id oder app_key falsch?")
            if e.code == 429:
                print("  Adzuna meldet: Limit erreicht (HTTP 429). Abbruch, es wird der Cache verwendet.")
                return None
            if e.code >= 500 and versuch == 0:
                time.sleep(5)  # Adzuna ist kurz überlastet: warten und einmal nochmal
                continue
            print(f"  Warnung: HTTP {e.code} für '{was}|{wo}' Seite {seite}")
            return None
        except urllib.error.URLError as e:
            print(f"  Adzuna nicht erreichbar: {e.reason}")
            return None
    return None


# ---------- Cache und Limit ----------

def lade_cache():
    if CACHE.exists():
        try:
            return json.loads(CACHE.read_text(encoding="utf-8"))
        except ValueError:
            print(f"  Warnung: {CACHE.name} ist kaputt und wird neu angelegt")
    return {"aufrufe": [], "abruf": None}


def speichere_cache(cache):
    CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")


def abrufe_30_tage(cache, jetzt):
    grenze = jetzt - datetime.timedelta(days=30)
    return [t for t in cache["aufrufe"] if datetime.datetime.fromisoformat(t) > grenze]


def hole_antworten(args, suchen):
    """Antworten aus dem Cache oder (wenn erlaubt) frisch von Adzuna. Liste von (Suche, JSON)."""
    jetzt = datetime.datetime.now().replace(microsecond=0)
    cache = lade_cache()
    cache["aufrufe"] = abrufe_30_tage(cache, jetzt)  # ältere Einträge braucht man nicht mehr
    abruf = cache.get("abruf")
    benoetigt = len(suchen) * args.seiten
    verbraucht = len(cache["aufrufe"])
    print(f"Adzuna-Abrufe in den letzten 30 Tagen: {verbraucht} von {args.limit}")

    def aus_cache(grund):
        if not abruf:
            sys.exit(f"{grund}\nEs gibt noch keinen Cache ({CACHE.name}), also auch keine Liste.")
        print(f"{grund}\n-> Nehme den Cache vom {abruf['zeit']} (Suchen: {'; '.join(abruf['suchen'])}).")
        return [tuple(x) for x in abruf["antworten"]]

    if abruf and not args.neu:
        alter = jetzt - datetime.datetime.fromisoformat(abruf["zeit"])
        gleich = abruf["suchen"] == suchen and abruf["seiten"] == args.seiten and abruf.get("tage") == args.tage
        if gleich and alter < datetime.timedelta(days=args.min_tage):
            naechster = datetime.datetime.fromisoformat(abruf["zeit"]) + datetime.timedelta(days=args.min_tage)
            return aus_cache(f"Letzter Abruf ist jünger als {args.min_tage} Tage, Adzuna wird nicht gefragt "
                             f"(nächster echter Abruf ab {naechster:%d.%m. %H:%M}, sofort: --neu).")
    if verbraucht + benoetigt > args.limit:
        return aus_cache(f"Dieser Lauf bräuchte {benoetigt} Abrufe, frei sind nur noch {args.limit - verbraucht} "
                         f"von {args.limit} in 30 Tagen.")

    app_id, app_key = zugangsdaten()

    def zaehle_abruf():
        cache["aufrufe"].append(datetime.datetime.now().replace(microsecond=0).isoformat())
        speichere_cache(cache)  # sofort speichern, damit auch abgebrochene Läufe zählen

    antworten = []
    for s in suchen:
        was, _, wo = s.partition("|")
        for seite in range(1, args.seiten + 1):
            print(f"Abruf: {was.strip() or '(alles)'} in {wo.strip() or 'Österreich'}, Seite {seite} ...")
            antwort = suche(app_id, app_key, was.strip(), wo.strip(), seite, args.tage, zaehle_abruf)
            if antwort is None:
                return aus_cache("Abruf fehlgeschlagen.") if abruf else sys.exit("Abruf fehlgeschlagen, kein Cache.")
            antworten.append((s, antwort))
            if len(antwort.get("results") or []) < 50:
                break  # keine weiteren Seiten, spart Abrufe
            time.sleep(1.5)
    cache["abruf"] = {"zeit": jetzt.isoformat(), "suchen": suchen, "seiten": args.seiten, "tage": args.tage,
                      "antworten": antworten}
    speichere_cache(cache)
    print(f"Adzuna-Abrufe jetzt: {len(cache['aufrufe'])} von {args.limit} in 30 Tagen.")
    return antworten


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
    # angebote_adzuna.xml selbst zuerst lesen: von Hand nachgetragene PLZ gehen beim nächsten Lauf nicht verloren
    for datei in (ZIEL, DATA / "angebote_dummy.xml"):
        if not datei.exists():
            continue
        for o in ET.parse(datei).getroot().iter("Ort"):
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
      bitte von Hand nachtragen (generate_seed.py braucht die PLZ). Nachgetragene PLZ übernimmt das Skript
      beim nächsten Lauf automatisch.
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
    parser.add_argument("--suche", action="append", metavar='"WÖRTER|ORT"',
                        help="eigene Suche, mehrfach möglich; eines der Wörter reicht (Standard: Lehre, Praktikum, "
                             "Junior-Jobs in OÖ)")
    parser.add_argument("--seiten", type=int, default=STANDARD_SEITEN,
                        help=f"Seiten à 50 Inserate pro Suche = Abrufe pro Suche (Standard {STANDARD_SEITEN})")
    parser.add_argument("--tage", type=int, default=30, help="höchstens so viele Tage alte Inserate (Standard 30)")
    parser.add_argument("--neu", action="store_true", help="nicht den Cache nehmen, sondern neu abrufen")
    parser.add_argument("--min-tage", type=float, default=STANDARD_MIN_TAGE,
                        help=f"Cache so viele Tage verwenden, bevor neu abgerufen wird (Standard {STANDARD_MIN_TAGE})")
    parser.add_argument("--limit", type=int, default=int(einstellung("ADZUNA_LIMIT_MONAT") or STANDARD_LIMIT),
                        help=f"höchstens so viele Abrufe in 30 Tagen (Standard {STANDARD_LIMIT})")
    parser.add_argument("--status", action="store_true", help="nur verbrauchte Abrufe und Alter des Caches zeigen")
    parser.add_argument("--aus-datei", type=Path, help="gespeicherte Adzuna-Antwort (JSON) umwandeln, ohne Abruf")
    args = parser.parse_args()
    args.seiten = max(1, args.seiten)

    if args.status:
        cache = lade_cache()
        jetzt = datetime.datetime.now()
        print(f"Adzuna-Abrufe in den letzten 30 Tagen: {len(abrufe_30_tage(cache, jetzt))} von {args.limit}")
        print(f"Letzter echter Abruf: {cache['abruf']['zeit'] if cache.get('abruf') else 'noch keiner'}")
        return

    if args.aus_datei:
        antworten = [("(Datei)", json.loads(args.aus_datei.read_text(encoding="utf-8")))]
    else:
        antworten = hole_antworten(args, args.suche or STANDARD_SUCHEN)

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

    schreibe(angebote, "; ".join(dict.fromkeys(s for s, _ in antworten)))
    ohne_plz = sum(1 for a in angebote if not a["Ort"]["PLZ"])
    print(f"\n{len(angebote)} Angebote -> {ZIEL.relative_to(ROOT)}")
    for art in ("Lehre", "Praktikum", "Job"):
        print(f"  {art}: {sum(1 for a in angebote if a['Art'] == art)}")
    if ohne_plz:
        print(f"  {ohne_plz} ohne PLZ: in der Datei nach 'PLZ fehlt' suchen und von Hand nachtragen")


if __name__ == "__main__":
    main()
