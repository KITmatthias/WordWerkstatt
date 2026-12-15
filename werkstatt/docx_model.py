"""Liest eine Word-Datei (.docx) und ermittelt die *wirksame* Formatierung.

Word legt eine Eigenschaft (z. B. "fett") nicht nur direkt am Text ab, sondern
über eine Kaskade:

    Dokument-Standard -> Absatz-Formatvorlage (inkl. basedOn-Kette)
    -> Listenebene -> Zeichen-Formatvorlage -> Direktformatierung

Nur der Endwert ist für die Prüfung interessant. Dieses Modul löst die Kaskade
auf und liefert pro Absatz den Text und pro Zeichen das wirksame Format.

Es wird nur die Python-Standardbibliothek verwendet.
"""
from __future__ import annotations

import io
import posixpath
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
PKG_R = "http://schemas.openxmlformats.org/package/2006/relationships"
PIC_URI = "http://schemas.openxmlformats.org/drawingml/2006/picture"


def w(tag: str) -> str:
    return f"{{{W}}}{tag}"


class DocxFehler(Exception):
    """Datei ist keine lesbare Word-Datei. Die Meldung ist für Lernende formuliert."""


# --------------------------------------------------------------------------
# Datenmodell
# --------------------------------------------------------------------------

ZEICHEN_EIGENSCHAFTEN = (
    "schriftart", "groesse", "fett", "kursiv", "unterstrichen", "durchgestrichen",
    "farbe", "textmarker", "position", "grossbuchstaben", "kapitaelchen",
)

ABSATZ_EIGENSCHAFTEN = (
    "formatvorlage", "ausrichtung", "einzug_links", "einzug_rechts", "einzug_erste",
    "abstand_vor", "abstand_nach", "zeilenabstand", "liste", "listenebene",
)

STANDARD_ZEICHEN = {
    "schriftart": "Times New Roman", "groesse": 10.0, "fett": False, "kursiv": False,
    "unterstrichen": None, "durchgestrichen": False, "farbe": "auto",
    "textmarker": None, "position": None, "grossbuchstaben": False, "kapitaelchen": False,
}

STANDARD_ABSATZ = {
    "formatvorlage": "normal", "ausrichtung": "links", "einzug_links": 0,
    "einzug_rechts": 0, "einzug_erste": 0, "abstand_vor": 0, "abstand_nach": 0,
    "zeilenabstand": "faktor:1.0", "liste": None, "listenebene": 0,
}


@dataclass
class Absatz:
    nr: int                       # Position im Dokument (0-basiert, Leerzeilen zählen mit)
    text: str
    zeichen: list[int]            # pro Zeichen eine Format-Id (Index in Dokument.formate)
    format: dict                  # wirksames Absatzformat
    stil_format: dict             # Absatzformat nur aus Formatvorlage (ohne Direktformat)
    stil_zeichen: dict            # Zeichenformat nur aus Formatvorlage
    tabelle: tuple | None = None  # (Tabelle, Zeile, Spalte) wenn in einer Tabelle

    @property
    def leer(self) -> bool:
        return not self.text.strip()


@dataclass
class Abschnitt:
    breite: int = 11906           # Twips (A4)
    hoehe: int = 16838
    quer: bool = False
    rand_oben: int = 1417
    rand_unten: int = 1134
    rand_links: int = 1417
    rand_rechts: int = 1417
    spalten: int = 1


@dataclass
class Dokument:
    absaetze: list[Absatz] = field(default_factory=list)
    formate: list[dict] = field(default_factory=list)
    abschnitte: list[Abschnitt] = field(default_factory=list)
    kopfzeile: str = ""
    fusszeile: str = ""
    kopf_felder: list[str] = field(default_factory=list)
    fuss_felder: list[str] = field(default_factory=list)
    tabellen: list[tuple[int, int]] = field(default_factory=list)   # (Zeilen, Spalten)
    bilder: int = 0
    seitenumbrueche: int = 0
    felder: list[str] = field(default_factory=list)

    def fmt(self, absatz: Absatz, i: int) -> dict:
        return self.formate[absatz.zeichen[i]]

    @property
    def text(self) -> str:
        return "\n".join(a.text for a in self.absaetze)

    def inhalt_gleich(self, anderes: "Dokument") -> bool:
        """Gleicher Text, gleiche Formatierung, gleiche Struktur (für "nichts geändert")."""
        if len(self.absaetze) != len(anderes.absaetze):
            return False
        for a, b in zip(self.absaetze, anderes.absaetze):
            if a.text != b.text or a.format != b.format:
                return False
            if [self.formate[x] for x in a.zeichen] != [anderes.formate[x] for x in b.zeichen]:
                return False
        return (self.tabellen == anderes.tabellen and self.bilder == anderes.bilder
                and self.kopfzeile == anderes.kopfzeile and self.fusszeile == anderes.fusszeile
                and [vars(x) for x in self.abschnitte] == [vars(x) for x in anderes.abschnitte]
                and self.seitenumbrueche == anderes.seitenumbrueche)


# --------------------------------------------------------------------------
# Hilfsfunktionen für XML
# --------------------------------------------------------------------------

def _wert(el, attr="val"):
    return None if el is None else el.get(w(attr))


def _schalter(el):
    """Ein/Aus-Eigenschaft (<w:b/>, <w:b w:val="0"/>). None = nicht gesetzt."""
    if el is None:
        return None
    v = el.get(w("val"))
    return v not in ("0", "false", "off")


def _int(v, standard=None):
    if v is None:
        return standard
    try:
        return int(float(v))
    except ValueError:
        return standard


def _xml(zf: zipfile.ZipFile, name: str):
    try:
        daten = zf.read(name)
    except KeyError:
        return None
    try:
        return ET.fromstring(daten)
    except ET.ParseError:
        return None


def _rels(zf: zipfile.ZipFile, teil: str) -> dict[str, str]:
    """Beziehungen eines Teils: rId -> Pfad im Paket."""
    ordner, name = posixpath.split(teil)
    root = _xml(zf, posixpath.join(ordner, "_rels", name + ".rels"))
    out = {}
    if root is None:
        return out
    for rel in root:
        ziel = rel.get("Target", "")
        if rel.get("TargetMode") == "External":
            continue
        pfad = ziel.lstrip("/") if ziel.startswith("/") else posixpath.normpath(posixpath.join(ordner, ziel))
        out[rel.get("Id")] = pfad
    return out


# --------------------------------------------------------------------------
# Formatvorlagen, Design-Schriften, Listen
# --------------------------------------------------------------------------

class _Stile:
    def __init__(self, styles, theme, numbering):
        self.styles = {}
        self.standard_absatz = None
        self.standard_zeichen = None
        self.def_rpr = None
        self.def_ppr = None
        self.schrift_minor = "Calibri"
        self.schrift_major = "Calibri Light"
        self._memo_p: dict = {}
        self._memo_r: dict = {}

        if theme is not None:
            for wurzel, attr in ((".//{%s}minorFont/{%s}latin" % (A, A), "minor"),
                                 (".//{%s}majorFont/{%s}latin" % (A, A), "major")):
                el = theme.find(wurzel)
                if el is not None and el.get("typeface"):
                    setattr(self, "schrift_" + attr, el.get("typeface"))

        if styles is not None:
            dd = styles.find(w("docDefaults"))
            if dd is not None:
                self.def_rpr = dd.find(f"{w('rPrDefault')}/{w('rPr')}")
                self.def_ppr = dd.find(f"{w('pPrDefault')}/{w('pPr')}")
            for st in styles.findall(w("style")):
                sid = st.get(w("styleId"))
                self.styles[sid] = st
                if _schalter_attr(st.get(w("default"))):
                    if st.get(w("type")) == "paragraph":
                        self.standard_absatz = sid
                    elif st.get(w("type")) == "character":
                        self.standard_zeichen = sid

        # Listen
        self.nums: dict[str, tuple[str, dict]] = {}
        self.abstract: dict[str, ET.Element] = {}
        if numbering is not None:
            for an in numbering.findall(w("abstractNum")):
                self.abstract[an.get(w("abstractNumId"))] = an
            for num in numbering.findall(w("num")):
                overrides = {}
                for lo in num.findall(w("lvlOverride")):
                    lvl = lo.find(w("lvl"))
                    if lvl is not None:
                        overrides[lo.get(w("ilvl"))] = lvl
                self.nums[num.get(w("numId"))] = (_wert(num.find(w("abstractNumId"))), overrides)

    # --- Namen ---
    def name(self, sid) -> str:
        st = self.styles.get(sid)
        if st is None:
            return (sid or "normal").lower()
        return (_wert(st.find(w("name"))) or sid).lower()

    def _kette(self, sid) -> list:
        kette, gesehen = [], set()
        while sid and sid in self.styles and sid not in gesehen:
            gesehen.add(sid)
            kette.append(self.styles[sid])
            sid = _wert(self.styles[sid].find(w("basedOn")))
        return list(reversed(kette))

    def schrift(self, rfonts) -> str | None:
        thema = rfonts.get(w("asciiTheme")) or rfonts.get(w("hAnsiTheme"))
        if thema:
            return self.schrift_major if thema.startswith("major") else self.schrift_minor
        return rfonts.get(w("ascii")) or rfonts.get(w("hAnsi"))

    # --- Zeichenformat ---
    def rpr_anwenden(self, fmt: dict, rpr) -> None:
        if rpr is None:
            return
        for kind in rpr:
            tag = kind.tag.split("}")[-1]
            if tag == "rFonts":
                s = self.schrift(kind)
                if s:
                    fmt["schriftart"] = s
            elif tag == "sz":
                v = _int(kind.get(w("val")))
                if v:
                    fmt["groesse"] = v / 2
            elif tag in ("b", "i", "strike", "dstrike", "caps", "smallCaps"):
                v = _schalter(kind)
                schluessel = {"b": "fett", "i": "kursiv", "strike": "durchgestrichen",
                              "dstrike": "durchgestrichen", "caps": "grossbuchstaben",
                              "smallCaps": "kapitaelchen"}[tag]
                fmt[schluessel] = v
            elif tag == "u":
                v = kind.get(w("val"), "single")
                fmt["unterstrichen"] = None if v == "none" else v
            elif tag == "color":
                v = kind.get(w("val"))
                if v:
                    fmt["farbe"] = v.upper() if v.lower() != "auto" else "auto"
            elif tag == "highlight":
                v = kind.get(w("val"))
                fmt["textmarker"] = None if (v is None or v == "none") else v
            elif tag == "vertAlign":
                v = kind.get(w("val"))
                fmt["position"] = None if v in (None, "baseline") else v

    def rpr_stil(self, sid) -> dict:
        """Zeichenformat aus Dokument-Standard + Absatz-Formatvorlage."""
        if sid in self._memo_r:
            return dict(self._memo_r[sid])
        fmt = dict(STANDARD_ZEICHEN)
        fmt["schriftart"] = self.schrift_minor
        self.rpr_anwenden(fmt, self.def_rpr)
        for st in self._kette(sid):
            self.rpr_anwenden(fmt, st.find(w("rPr")))
        self._memo_r[sid] = dict(fmt)
        return fmt

    def zeichenstil_anwenden(self, fmt: dict, sid) -> None:
        for st in self._kette(sid):
            if st.get(w("type")) == "character":
                self.rpr_anwenden(fmt, st.find(w("rPr")))

    # --- Absatzformat ---
    def ppr_anwenden(self, fmt: dict, ppr, roh: dict) -> None:
        if ppr is None:
            return
        for kind in ppr:
            tag = kind.tag.split("}")[-1]
            if tag == "jc":
                v = kind.get(w("val"), "left")
                fmt["ausrichtung"] = {"left": "links", "start": "links", "center": "zentriert",
                                      "right": "rechts", "end": "rechts"}.get(v, "blocksatz")
            elif tag == "ind":
                for attr, ziel in (("left", "einzug_links"), ("start", "einzug_links"),
                                   ("right", "einzug_rechts"), ("end", "einzug_rechts")):
                    v = _int(kind.get(w(attr)))
                    if v is not None:
                        fmt[ziel] = v
                v = _int(kind.get(w("firstLine")))
                if v is not None:
                    fmt["einzug_erste"] = v
                v = _int(kind.get(w("hanging")))
                if v is not None:
                    fmt["einzug_erste"] = -v
            elif tag == "spacing":
                v = _int(kind.get(w("before")))
                if v is not None:
                    fmt["abstand_vor"] = v
                v = _int(kind.get(w("after")))
                if v is not None:
                    fmt["abstand_nach"] = v
                zeile = _int(kind.get(w("line")))
                if zeile is not None:
                    regel = kind.get(w("lineRule"), "auto")
                    if regel == "auto":
                        fmt["zeilenabstand"] = f"faktor:{round(zeile / 240, 2)}"
                    else:
                        art = "genau" if regel == "exact" else "mindestens"
                        fmt["zeilenabstand"] = f"{art}:{round(zeile / 20, 1)}"
            elif tag == "numPr":
                ilvl = _wert(kind.find(w("ilvl")))
                num = _wert(kind.find(w("numId")))
                if num is not None:
                    roh["numId"] = num
                if ilvl is not None:
                    roh["ilvl"] = ilvl

    def ppr_stil(self, sid) -> tuple[dict, dict]:
        if sid in self._memo_p:
            f, r = self._memo_p[sid]
            return dict(f), dict(r)
        fmt = dict(STANDARD_ABSATZ)
        roh: dict = {}
        self.ppr_anwenden(fmt, self.def_ppr, roh)
        for st in self._kette(sid):
            self.ppr_anwenden(fmt, st.find(w("pPr")), roh)
        fmt["formatvorlage"] = self.name(sid) if sid else "normal"
        self._memo_p[sid] = (dict(fmt), dict(roh))
        return fmt, roh

    def listenebene(self, num_id, ilvl):
        """Liefert (Art, lvl-Element) oder (None, None)."""
        if not num_id or num_id == "0" or num_id not in self.nums:
            return None, None
        abs_id, overrides = self.nums[num_id]
        lvl = overrides.get(str(ilvl))
        if lvl is None:
            an = self.abstract.get(abs_id)
            if an is None:
                return None, None
            link = _wert(an.find(w("numStyleLink")))
            if link and link in self.styles:
                ppr = self.styles[link].find(w("pPr"))
                np_ = ppr.find(w("numPr")) if ppr is not None else None
                if np_ is not None:
                    return self.listenebene(_wert(np_.find(w("numId"))), ilvl)
            for l in an.findall(w("lvl")):
                if l.get(w("ilvl")) == str(ilvl):
                    lvl = l
                    break
        if lvl is None:
            return None, None
        fmt = _wert(lvl.find(w("numFmt"))) or "decimal"
        if fmt == "none":
            return None, None
        art = "aufzaehlung" if fmt == "bullet" else "nummerierung"
        return art, lvl


def _schalter_attr(v):
    return v in ("1", "true", "on")


# --------------------------------------------------------------------------
# Lesen
# --------------------------------------------------------------------------

class _Leser:
    def __init__(self, zf: zipfile.ZipFile):
        self.zf = zf
        doc_teil = "word/document.xml"
        haupt = _rels(zf, "")
        for rid, pfad in haupt.items():
            if pfad.endswith("document.xml"):
                doc_teil = pfad
        self.doc_teil = doc_teil
        self.rels = _rels(zf, doc_teil)
        ordner = posixpath.dirname(doc_teil)

        def teil(endung, standard):
            for pfad in self.rels.values():
                if pfad.endswith(endung):
                    return pfad
            return posixpath.join(ordner, standard)

        self.stile = _Stile(_xml(zf, teil("styles.xml", "styles.xml")),
                            _xml(zf, teil("theme1.xml", "theme/theme1.xml")),
                            _xml(zf, teil("numbering.xml", "numbering.xml")))
        self.dok = Dokument()
        self._format_ids: dict = {}
        self._ohne_felder = False   # in Kopf-/Fußzeile Feldergebnisse (z. B. Seitenzahl "1") weglassen

    def format_id(self, fmt: dict) -> int:
        schluessel = tuple(fmt[k] for k in ZEICHEN_EIGENSCHAFTEN)
        fid = self._format_ids.get(schluessel)
        if fid is None:
            fid = len(self.dok.formate)
            self._format_ids[schluessel] = fid
            self.dok.formate.append({k: fmt[k] for k in ZEICHEN_EIGENSCHAFTEN})
        return fid

    # --- Hauptdokument ---
    def lesen(self) -> Dokument:
        root = _xml(self.zf, self.doc_teil)
        if root is None:
            raise DocxFehler("Die Datei ist beschädigt. Öffne sie in Word und speichere sie neu.")
        body = root.find(w("body"))
        if body is None:
            raise DocxFehler("In der Datei wurde kein Text gefunden.")
        self._block(body, self.dok.absaetze, None, zaehlen=True)
        sect = body.find(w("sectPr"))
        if sect is not None:
            self._abschnitt(sect)
        if not self.dok.abschnitte:
            self.dok.abschnitte.append(Abschnitt())
        return self.dok

    def _block(self, el, ziel: list, tabelle, zaehlen: bool):
        for kind in el:
            tag = kind.tag.split("}")[-1]
            if tag == "p":
                ziel.append(self._absatz(kind, len(ziel), tabelle, zaehlen))
            elif tag == "tbl":
                self._tabelle(kind, ziel, zaehlen)
            elif tag == "sdt":
                inhalt = kind.find(w("sdtContent"))
                if inhalt is not None:
                    self._block(inhalt, ziel, tabelle, zaehlen)
            elif tag == "customXml":
                self._block(kind, ziel, tabelle, zaehlen)
            elif tag == "AlternateContent":
                wahl = kind[0] if len(kind) else None
                if wahl is not None:
                    self._block(wahl, ziel, tabelle, zaehlen)

    def _tabelle(self, tbl, ziel, zaehlen):
        zeilen = tbl.findall(w("tr"))
        grid = tbl.find(w("tblGrid"))
        spalten = len(grid.findall(w("gridCol"))) if grid is not None else 0
        if not spalten:
            spalten = max((len(z.findall(w("tc"))) for z in zeilen), default=0)
        t_nr = len(self.dok.tabellen)
        if zaehlen:
            self.dok.tabellen.append((len(zeilen), spalten))
        for zi, zeile in enumerate(zeilen):
            for si, zelle in enumerate(zeile.findall(w("tc"))):
                self._block(zelle, ziel, (t_nr, zi, si), zaehlen)

    def _absatz(self, p, nr, tabelle, zaehlen) -> Absatz:
        stile = self.stile
        ppr = p.find(w("pPr"))
        sid = _wert(ppr.find(w("pStyle"))) if ppr is not None else None
        if sid is None or sid not in stile.styles:
            sid = stile.standard_absatz
        pfmt, roh = stile.ppr_stil(sid)
        stil_pfmt = dict(pfmt)
        direkt_roh: dict = {}
        if ppr is not None:
            np_ = ppr.find(w("numPr"))
            if np_ is not None:
                stile.ppr_anwenden({}, ppr, direkt_roh)
        num_id = direkt_roh.get("numId", roh.get("numId"))
        ilvl = direkt_roh.get("ilvl", roh.get("ilvl", "0"))
        art, lvl = stile.listenebene(num_id, ilvl)
        if art:
            pfmt["liste"] = art
            pfmt["listenebene"] = _int(ilvl, 0)
            stile.ppr_anwenden(pfmt, lvl.find(w("pPr")), {})
        else:
            pfmt["liste"] = None
            pfmt["listenebene"] = 0
        if ppr is not None:
            stile.ppr_anwenden(pfmt, ppr, {})
            if ppr.find(w("pageBreakBefore")) is not None and _schalter(ppr.find(w("pageBreakBefore"))) and zaehlen:
                self.dok.seitenumbrueche += 1
            sect = ppr.find(w("sectPr"))
            if sect is not None and zaehlen:
                self._abschnitt(sect)

        basis = stile.rpr_stil(sid)
        text: list[str] = []
        zeichen: list[int] = []
        self._inhalt(p, basis, text, zeichen, [], zaehlen)
        return Absatz(nr=nr, text="".join(text), zeichen=zeichen, format=pfmt,
                      stil_format=stil_pfmt, stil_zeichen=dict(basis), tabelle=tabelle)

    def _inhalt(self, el, basis, text, zeichen, feldstapel, zaehlen):
        for kind in el:
            tag = kind.tag.split("}")[-1]
            if tag == "r":
                self._lauf(kind, basis, text, zeichen, feldstapel, zaehlen)
            elif tag in ("hyperlink", "smartTag", "ins", "customXml", "moveTo", "dir", "bdo"):
                self._inhalt(kind, basis, text, zeichen, feldstapel, zaehlen)
            elif tag == "fldSimple":
                instr = (kind.get(w("instr")) or "").strip()
                if zaehlen:
                    self.dok.felder.append(instr)
                if not self._ohne_felder:
                    self._inhalt(kind, basis, text, zeichen, feldstapel, zaehlen)
            elif tag == "sdt":
                inhalt = kind.find(w("sdtContent"))
                if inhalt is not None:
                    self._inhalt(inhalt, basis, text, zeichen, feldstapel, zaehlen)
            elif tag == "AlternateContent":
                if len(kind):
                    self._inhalt(kind[0], basis, text, zeichen, feldstapel, zaehlen)

    def _lauf(self, r, basis, text, zeichen, feldstapel, zaehlen):
        fmt = dict(basis)
        rpr = r.find(w("rPr"))
        if rpr is not None:
            rs = _wert(rpr.find(w("rStyle")))
            if rs:
                self.stile.zeichenstil_anwenden(fmt, rs)
            self.stile.rpr_anwenden(fmt, rpr)
        elif self.stile.standard_zeichen:
            self.stile.zeichenstil_anwenden(fmt, self.stile.standard_zeichen)
        fid = None

        def schreibe(s: str):
            nonlocal fid
            if feldstapel and (feldstapel[-1][0] == "instr" or self._ohne_felder):
                return
            if fid is None:
                fid = self.format_id(fmt)
            text.append(s)
            zeichen.extend([fid] * len(s))

        for kind in r:
            tag = kind.tag.split("}")[-1]
            if tag == "t":
                schreibe(kind.text or "")
            elif tag == "tab":
                schreibe("\t")
            elif tag in ("br", "cr"):
                if kind.get(w("type")) == "page":
                    if zaehlen:
                        self.dok.seitenumbrueche += 1
                elif kind.get(w("type")) != "column":
                    schreibe("\n")
            elif tag == "noBreakHyphen":
                schreibe("-")
            elif tag == "sym":
                schreibe("•")
            elif tag == "fldChar":
                art = kind.get(w("fldCharType"))
                if art == "begin":
                    feldstapel.append(["instr", ""])
                elif art == "separate" and feldstapel:
                    feldstapel[-1][0] = "ergebnis"
                elif art == "end" and feldstapel:
                    _, instr = feldstapel.pop()
                    if zaehlen:
                        self.dok.felder.append(instr.strip())
            elif tag == "instrText":
                if feldstapel:
                    feldstapel[-1][1] += kind.text or ""
            elif tag in ("drawing", "pict", "object"):
                if zaehlen and self._ist_bild(kind):
                    self.dok.bilder += 1
            elif tag == "AlternateContent":
                if len(kind) and zaehlen:
                    for d in kind[0]:
                        if d.tag.split("}")[-1] in ("drawing", "pict") and self._ist_bild(d):
                            self.dok.bilder += 1

    @staticmethod
    def _ist_bild(el) -> bool:
        for gd in el.iter(f"{{{A}}}graphicData"):
            if gd.get("uri") == PIC_URI:
                return True
        for _ in el.iter("{urn:schemas-microsoft-com:vml}imagedata"):
            return True
        return False

    def _abschnitt(self, sect):
        ab = Abschnitt()
        sz = sect.find(w("pgSz"))
        if sz is not None:
            ab.breite = _int(sz.get(w("w")), ab.breite)
            ab.hoehe = _int(sz.get(w("h")), ab.hoehe)
            ab.quer = sz.get(w("orient")) == "landscape" or ab.breite > ab.hoehe
        mar = sect.find(w("pgMar"))
        if mar is not None:
            ab.rand_oben = abs(_int(mar.get(w("top")), ab.rand_oben))
            ab.rand_unten = abs(_int(mar.get(w("bottom")), ab.rand_unten))
            ab.rand_links = _int(mar.get(w("left")), ab.rand_links)
            ab.rand_rechts = _int(mar.get(w("right")), ab.rand_rechts)
        cols = sect.find(w("cols"))
        if cols is not None:
            ab.spalten = _int(cols.get(w("num")), 1) or 1
        self.dok.abschnitte.append(ab)
        for ref_tag, ziel in (("headerReference", "kopf"), ("footerReference", "fuss")):
            for ref in sect.findall(w(ref_tag)):
                pfad = self.rels.get(ref.get(f"{{{R}}}id"))
                if not pfad:
                    continue
                self._kopf_fuss(pfad, ziel)

    def _kopf_fuss(self, pfad, ziel):
        root = _xml(self.zf, pfad)
        if root is None:
            return
        absaetze: list[Absatz] = []
        vorher = len(self.dok.felder)
        self._ohne_felder = True
        try:
            self._block(root, absaetze, None, zaehlen=False)
        finally:
            self._ohne_felder = False
        # Felder (z. B. PAGE) separat einsammeln
        felder = []
        for f in root.iter(w("fldSimple")):
            felder.append((f.get(w("instr")) or "").strip())
        instr = "".join(t.text or "" for t in root.iter(w("instrText")))
        if instr.strip():
            felder.append(" ".join(instr.split()))
        del self.dok.felder[vorher:]
        text = "\n".join(a.text for a in absaetze if a.text.strip())
        if ziel == "kopf":
            if text and text not in self.dok.kopfzeile:
                self.dok.kopfzeile = (self.dok.kopfzeile + "\n" + text).strip()
            self.dok.kopf_felder.extend(felder)
        else:
            if text and text not in self.dok.fusszeile:
                self.dok.fusszeile = (self.dok.fusszeile + "\n" + text).strip()
            self.dok.fuss_felder.extend(felder)


def lade(quelle) -> Dokument:
    """Liest eine .docx-Datei (Pfad, bytes oder Dateiobjekt)."""
    if isinstance(quelle, (bytes, bytearray)):
        quelle = io.BytesIO(quelle)
    try:
        with zipfile.ZipFile(quelle) as zf:
            namen = set(zf.namelist())
            if "[Content_Types].xml" not in namen:
                raise DocxFehler("Das ist keine Word-Datei. Bitte gib die .docx-Datei ab.")
            if not any(n.endswith("document.xml") for n in namen):
                raise DocxFehler("Das ist keine Word-Datei. Bitte gib die .docx-Datei ab.")
            return _Leser(zf).lesen()
    except zipfile.BadZipFile:
        raise DocxFehler("Das ist keine Word-Datei (.docx). Speichere in Word als „Word-Dokument“.")
