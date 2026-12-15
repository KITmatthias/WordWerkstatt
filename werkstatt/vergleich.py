"""Herzstück: Prüfpunkte aus Aufgabe + Lösung ableiten und eine Abgabe prüfen.

1. ``ableiten(aufgabe, loesung)``
   Vergleicht die Aufgaben-Datei mit der Lösungs-Datei. Jeder Unterschied wird
   zu einem *Prüfpunkt* ("Mach „Sonne“ fett."). So muss niemand Regeln
   schreiben: zwei Word-Dateien genügen.

2. ``pruefen(pruefpunkte, loesung, abgabe)``
   Prüft die Abgabe gegen die Lösung: jeden Prüfpunkt einzeln (für eine
   genaue Rückmeldung) und zusätzlich den Prüfpunkt „Rest“: Alles andere muss
   ebenfalls wie in der Lösung sein – so fallen versehentliche Änderungen auf.

Absätze werden über ihren Text einander zugeordnet, Zeichen innerhalb eines
Absatzes ebenfalls. Leere Absätze werden ignoriert (zusätzliche Leerzeilen
sind kein Fehler).
"""
from __future__ import annotations

from difflib import SequenceMatcher

from . import hilfen
from .docx_model import ABSATZ_EIGENSCHAFTEN, ZEICHEN_EIGENSCHAFTEN, Dokument

DOKUMENT_EIGENSCHAFTEN = ("ausrichtung_seite", "seitenraender", "spalten", "seitenumbruch",
                          "kopfzeile", "fusszeile", "seitenzahl", "tabelle", "bilder")

VORLAGE_ALIAS = {"standard": "normal", "titel": "title", "untertitel": "subtitle",
                 "listenabsatz": "list paragraph", "zitat": "quote"}


def _norm(t: str) -> str:
    return " ".join((t or "").split())


def _vorlage(n):
    n = (n or "normal").lower()
    if n.startswith("überschrift "):
        return "heading " + n.split()[-1]
    n = VORLAGE_ALIAS.get(n, n)
    return "normal" if n == "list paragraph" else n


def _zeilenabstand(v):
    art, _, x = (v or "faktor:1.0").partition(":")
    return art, float(x or 1)


def gleich(e: str, a, b) -> bool:
    """Vergleicht zwei Werte einer Eigenschaft mit sinnvoller Toleranz."""
    if a == b:
        return True
    if e == "groesse":
        return a is not None and b is not None and abs(a - b) <= 0.25
    if e == "schriftart":
        return (a or "").casefold() == (b or "").casefold()
    if e == "farbe":
        return hilfen.farbe_familie(a) == hilfen.farbe_familie(b)
    if e in ("fett", "kursiv", "durchgestrichen", "grossbuchstaben", "kapitaelchen"):
        return bool(a) == bool(b)
    if e in ("einzug_links", "einzug_rechts", "einzug_erste"):
        return abs((a or 0) - (b or 0)) <= 30
    if e in ("abstand_vor", "abstand_nach"):
        return abs((a or 0) - (b or 0)) <= 20
    if e == "zeilenabstand":
        (aa, ax), (ba, bx) = _zeilenabstand(a), _zeilenabstand(b)
        return aa == ba and abs(ax - bx) <= (0.05 if aa == "faktor" else 0.5)
    if e == "formatvorlage":
        return _vorlage(a) == _vorlage(b)
    return False


# --------------------------------------------------------------------------
# Zuordnung
# --------------------------------------------------------------------------

def absaetze_paaren(a: Dokument, b: Dokument) -> list[tuple[int | None, int | None]]:
    """Ordnet die nicht-leeren Absätze zweier Dokumente einander zu."""
    ia = [x.nr for x in a.absaetze if not x.leer]
    ib = [x.nr for x in b.absaetze if not x.leer]
    ta = [_norm(a.absaetze[i].text) for i in ia]
    tb = [_norm(b.absaetze[i].text) for i in ib]
    paare: list[tuple[int | None, int | None]] = []
    sm = SequenceMatcher(None, ta, tb, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            paare.extend((ia[i], ib[j]) for i, j in zip(range(i1, i2), range(j1, j2)))
            continue
        j = j1
        for i in range(i1, i2):
            bester = None
            for k in range(j, j2):
                r = SequenceMatcher(None, ta[i], tb[k], autojunk=False).ratio()
                if r >= 0.5 and (bester is None or r > bester[1]):
                    bester = (k, r)
            if bester is None:
                paare.append((ia[i], None))
                continue
            for k in range(j, bester[0]):
                paare.append((None, ib[k]))
            paare.append((ia[i], ib[bester[0]]))
            j = bester[0] + 1
        for k in range(j, j2):
            paare.append((None, ib[k]))
    return paare


def zeichen_zuordnen(ta: str, tb: str) -> list[int | None]:
    """Für jedes Zeichen in ta: Index des passenden Zeichens in tb (oder None)."""
    m: list[int | None] = [None] * len(ta)
    if ta == tb:
        return list(range(len(ta)))
    for blk in SequenceMatcher(None, ta, tb, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            m[blk.a + k] = blk.b + k
    return m


def _bereiche(indizes: list[int], text: str) -> list[list[int]]:
    """Fasst Zeichenpositionen zu Bereichen zusammen (Leerzeichen dazwischen erlaubt)."""
    out: list[list[int]] = []
    for j in sorted(indizes):
        if out and all(text[x].isspace() for x in range(out[-1][1], j)):
            out[-1][1] = j + 1
        else:
            out.append([j, j + 1])
    return out


def _ganz(text: str, von: int, bis: int) -> bool:
    s = len(text) - len(text.lstrip())
    e = len(text.rstrip())
    return von <= s and bis >= e


def _schluessel(v):
    return repr(v)


# --------------------------------------------------------------------------
# 1. Prüfpunkte ableiten
# --------------------------------------------------------------------------

def ableiten(aufgabe: Dokument, loesung: Dokument) -> list[dict]:
    L = loesung
    paare = absaetze_paaren(aufgabe, L)
    nichtleer = [x.nr for x in L.absaetze if not x.leer]
    position = {nr: k for k, nr in enumerate(nichtleer)}

    zeichen_diffs: dict[tuple, list[int]] = {}
    zeichen_vorher: dict[tuple, object] = {}
    absatz_diffs: list[tuple] = []          # (il, e, wert, vorher)
    text_pp: list[dict] = []
    neu: list[int] = []
    weg: list[str] = []

    def zeichen_vergleichen(il, ref_fmt_fn, stil_wechsel):
        la = L.absaetze[il]
        for j, ch in enumerate(la.text):
            if ch.isspace():
                continue
            fa = ref_fmt_fn(j)
            if fa is None:
                continue
            fl = L.fmt(la, j)
            for e in ZEICHEN_EIGENSCHAFTEN:
                if gleich(e, fa[e], fl[e]):
                    continue
                if stil_wechsel and gleich(e, fl[e], la.stil_zeichen[e]):
                    continue        # kommt automatisch mit der Formatvorlage
                k = (il, e, _schluessel(fl[e]))
                zeichen_diffs.setdefault(k, []).append(j)
                zeichen_vorher.setdefault(k, fa[e])

    for ia, il in paare:
        if il is None:
            weg.append(aufgabe.absaetze[ia].text)
            continue
        la = L.absaetze[il]
        if ia is None:
            neu.append(il)
            # Formatierung der neuen Zeile gegenüber ihrer Formatvorlage
            zeichen_vergleichen(il, lambda j, la=la: la.stil_zeichen, False)
            for e in ("formatvorlage", "liste", "ausrichtung"):
                if not gleich(e, la.format[e], la.stil_format[e] if e != "formatvorlage" else "normal"):
                    absatz_diffs.append((il, e, la.format[e], la.stil_format.get(e)))
            continue
        a = aufgabe.absaetze[ia]
        if _norm(a.text) != _norm(la.text):
            text_pp.append({"eigenschaft": "text", "art": "absatz", "absaetze": [il],
                            "wert": la.text, "vorher": a.text, "ziel_texte": [la.text]})
        stil_wechsel = not gleich("formatvorlage", a.format["formatvorlage"], la.format["formatvorlage"])
        m = zeichen_zuordnen(la.text, a.text)
        zeichen_vergleichen(il, lambda j, a=a, m=m: aufgabe.fmt(a, m[j]) if m[j] is not None else None,
                            stil_wechsel)
        liste_neu = a.format["liste"] != la.format["liste"]
        for e in ABSATZ_EIGENSCHAFTEN:
            va, vl = a.format[e], la.format[e]
            if gleich(e, va, vl):
                continue
            if e == "listenebene" and (liste_neu or not la.format["liste"]):
                continue
            if liste_neu and e.startswith("einzug_"):
                continue
            if stil_wechsel and e != "formatvorlage" and gleich(e, vl, la.stil_format[e]):
                continue
            absatz_diffs.append((il, e, vl, va))

    pp: list[dict] = []
    pp.extend(text_pp)

    # neue / gelöschte Zeilen, zusammenhängende zusammenfassen
    if neu:
        gruppe = [neu[0]]
        for il in neu[1:]:
            if position[il] == position[gruppe[-1]] + 1:
                gruppe.append(il)
            else:
                pp.append(_neu_pp(L, gruppe))
                gruppe = [il]
        pp.append(_neu_pp(L, gruppe))
    for t in weg:
        if t.strip():
            pp.append({"eigenschaft": "absatz_weg", "art": "absatz", "absaetze": [],
                       "wert": t, "ziel_texte": [t]})

    # Absatz-Unterschiede: aufeinanderfolgende Absätze mit gleichem Ziel zusammenfassen
    absatz_diffs.sort(key=lambda d: (d[1], position[d[0]]))
    offen: dict | None = None
    for il, e, wert, vorher in absatz_diffs:
        if (offen and offen["eigenschaft"] == e and _schluessel(offen["wert"]) == _schluessel(wert)
                and position[il] == position[offen["absaetze"][-1]] + 1):
            offen["absaetze"].append(il)
            offen["ziel_texte"].append(L.absaetze[il].text)
            continue
        offen = {"eigenschaft": e, "art": "absatz", "absaetze": [il], "wert": wert,
                 "vorher": vorher, "ziel_texte": [L.absaetze[il].text]}
        pp.append(offen)

    # Zeichen-Unterschiede: Bereiche bilden, ganze Absätze zusammenfassen
    spannen = []
    for (il, e, _), js in zeichen_diffs.items():
        la = L.absaetze[il]
        for von, bis in _bereiche(js, la.text):
            wert = L.fmt(la, von)[e]
            spannen.append((position[il], von, bis, il, e, wert, zeichen_vorher[(il, e, _schluessel(wert))]))
    spannen.sort(key=lambda s: (s[4], s[0], s[1]))
    offen = None
    for pos, von, bis, il, e, wert, vorher in spannen:
        la = L.absaetze[il]
        ganz = _ganz(la.text, von, bis)
        if (offen and offen["eigenschaft"] == e and _schluessel(offen["wert"]) == _schluessel(wert)
                and ganz and offen["_ganz"] and pos == offen["_pos"] + 1):
            offen["bereiche"].append([il, von, bis])
            offen["ziel_texte"].append(la.text[von:bis])
            offen["_pos"] = pos
            continue
        offen = {"eigenschaft": e, "art": "zeichen", "bereiche": [[il, von, bis]], "wert": wert,
                 "vorher": vorher, "ziel_texte": [la.text[von:bis].strip()], "_ganz": ganz, "_pos": pos}
        pp.append(offen)

    # Dokument-Ebene
    pp.extend(_dokument_unterschiede(aufgabe, L))

    # Aufräumen, Texte, Kategorien
    alle_absaetze = len(nichtleer)
    for p in pp:
        if p["art"] == "zeichen":
            ganz = p.pop("_ganz")
            p.pop("_pos")
            p["ganzer_text"] = bool(ganz and alle_absaetze > 1 and len(p["bereiche"]) == alle_absaetze)
            p["text"] = p["ziel_texte"][0]
            if len(p["bereiche"]) == 1 and not ganz:
                il, von, bis = p["bereiche"][0]
                k = _kontext(L.absaetze[il].text, von, bis)
                if k:
                    p["kontext"] = k
    pp.sort(key=lambda p: _sortierung(p, position))
    pp.append({"eigenschaft": "rest", "art": "rest", "wert": None, "ziel_texte": []})
    for n, p in enumerate(pp, 1):
        p["id"] = f"p{n}"
        p["kategorie"] = hilfen.kategorie(p["eigenschaft"])
        p["beschreibung"] = hilfen.aufgabe_text(p)
        p["aktiv"] = True
    return pp


def _kontext(text: str, von: int, bis: int) -> str | None:
    """Satz rund um eine Textstelle – nur wenn die Stelle sonst nicht eindeutig ist."""
    stueck = text[von:bis].strip()
    if len(stueck) > 3 and text.count(stueck) == 1:
        return None
    anfang = max(text.rfind(z, 0, von) for z in ".!?")
    anfang = 0 if anfang < 0 else anfang + 1
    enden = [i for i in (text.find(z, bis) for z in ".!?") if i >= 0]
    ende = min(enden) + 1 if enden else len(text)
    satz = text[anfang:ende].strip()
    if satz.count(stueck) > 1:
        woerter_davor = text[:von].split()[-2:]
        woerter_danach = text[bis:].split()[:2]
        satz = " ".join(woerter_davor + [stueck] + woerter_danach)
    return satz if satz != stueck else None


def _neu_pp(L, gruppe):
    texte = [L.absaetze[i].text for i in gruppe]
    return {"eigenschaft": "absatz_neu", "art": "absatz", "absaetze": list(gruppe),
            "wert": texte[0] if len(texte) == 1 else " / ".join(_norm(t) for t in texte),
            "ziel_texte": texte}


def _sortierung(p, position):
    if p["art"] == "zeichen":
        return (0, position.get(p["bereiche"][0][0], 0), p["bereiche"][0][1])
    if p["art"] == "absatz" and p.get("absaetze"):
        return (0, position.get(p["absaetze"][0], 0), -1)
    if p["art"] == "absatz":
        return (0, 10**6, 0)
    return (1, DOKUMENT_EIGENSCHAFTEN.index(p["eigenschaft"]), 0)


def _raender(ab):
    return [ab.rand_oben, ab.rand_unten, ab.rand_links, ab.rand_rechts]


def _hat_seitenzahl(d: Dokument) -> bool:
    import re
    return any(re.search(r"\bPAGE\b", f) for f in d.kopf_felder + d.fuss_felder)


def _dokument_unterschiede(A: Dokument, L: Dokument) -> list[dict]:
    pp = []
    sa, sl = A.abschnitte[0], L.abschnitte[0]
    if sa.quer != sl.quer:
        pp.append({"eigenschaft": "ausrichtung_seite", "art": "dokument", "wert": sl.quer, "vorher": sa.quer})
    ra, rl = _raender(sa), _raender(sl)
    if any(abs(x - y) > 60 for x, y in zip(ra, rl)):
        # Beim Wechsel ins Querformat dreht Word die Ränder mit – das ist keine Änderung.
        gedreht = (sa.quer or sl.quer) and all(abs(x - y) <= 60 for x, y in zip(sorted(ra), sorted(rl)))
        if not gedreht:
            pp.append({"eigenschaft": "seitenraender", "art": "dokument", "wert": rl, "vorher": ra})
    if sa.spalten != sl.spalten:
        pp.append({"eigenschaft": "spalten", "art": "dokument", "wert": sl.spalten, "vorher": sa.spalten})
    if L.seitenumbrueche > A.seitenumbrueche:
        pp.append({"eigenschaft": "seitenumbruch", "art": "dokument", "wert": L.seitenumbrueche,
                   "vorher": A.seitenumbrueche})
    if _norm(A.kopfzeile) != _norm(L.kopfzeile):
        pp.append({"eigenschaft": "kopfzeile", "art": "dokument", "wert": L.kopfzeile, "vorher": A.kopfzeile})
    if _norm(A.fusszeile) != _norm(L.fusszeile):
        pp.append({"eigenschaft": "fusszeile", "art": "dokument", "wert": L.fusszeile, "vorher": A.fusszeile})
    if _hat_seitenzahl(L) and not _hat_seitenzahl(A):
        pp.append({"eigenschaft": "seitenzahl", "art": "dokument", "wert": True, "vorher": False})
    for k, dim in enumerate(L.tabellen):
        if k >= len(A.tabellen) or tuple(A.tabellen[k]) != tuple(dim):
            pp.append({"eigenschaft": "tabelle", "art": "dokument", "wert": list(dim), "index": k})
    if L.bilder > A.bilder:
        pp.append({"eigenschaft": "bilder", "art": "dokument", "wert": L.bilder - A.bilder,
                   "vorher": A.bilder, "gesamt": L.bilder})
    for p in pp:
        p.setdefault("ziel_texte", [])
    return pp


def stufe_schaetzen(pruefpunkte: list[dict]) -> int:
    """Schwierigkeit 1-5 aus Art und Anzahl der Prüfpunkte."""
    aktiv = [p for p in pruefpunkte if p.get("aktiv", True) and p["eigenschaft"] != "rest"]
    if not aktiv:
        return 1
    kat = {p["kategorie"] for p in aktiv}
    stufe = max(hilfen.KATEGORIEN[k][2] for k in kat)
    if len(kat) >= 3:
        stufe += 1
    if len(aktiv) >= 8:
        stufe += 1
    return max(1, min(5, stufe))


# --------------------------------------------------------------------------
# 2. Abgabe prüfen
# --------------------------------------------------------------------------

def _ziel(pp, gross=False):
    t = hilfen.ziel_text(pp)
    return t[0].upper() + t[1:] if gross else t


class _Pruefung:
    def __init__(self, L: Dokument, B: Dokument):
        self.L, self.B = L, B
        self.paare = absaetze_paaren(L, B)
        self.l2b = {il: ib for il, ib in self.paare if il is not None and ib is not None}
        self.b_frei = [ib for il, ib in self.paare if il is None]
        self.l_fehlt = [il for il, ib in self.paare if ib is None]
        self._maps: dict[int, list] = {}
        self.z_ok: set = set()        # (il, j, e) bereits durch einen Prüfpunkt abgedeckt
        self.a_ok: set = set()        # (il, e)
        self.t_ok: set = set()        # il
        self.b_ok: set = set()        # ib (z. B. erwartete gelöschte Zeile)
        self.doc_ok: set = set()
        self.marken: list[list[int]] = []

    def zmap(self, il):
        if il not in self._maps:
            ib = self.l2b[il]
            self._maps[il] = zeichen_zuordnen(self.L.absaetze[il].text, self.B.absaetze[ib].text)
        return self._maps[il]

    def markiere(self, ib, positionen):
        for von, bis in _bereiche(positionen, self.B.absaetze[ib].text):
            self.marken.append([ib, von, bis])

    def markiere_absatz(self, ib):
        self.marken.append([ib, 0, len(self.B.absaetze[ib].text)])

    # --- einzelne Prüfpunkt-Arten ---
    def zeichen(self, pp):
        e, soll = pp["eigenschaft"], pp["wert"]
        gesamt = fehlt = falsch = 0
        ist_beispiel = None
        for il, von, bis in pp["bereiche"]:
            la = self.L.absaetze[il]
            ib = self.l2b.get(il)
            m = self.zmap(il) if ib is not None else None
            falsche = []
            for j in range(von, min(bis, len(la.text))):
                if la.text[j].isspace():
                    continue
                gesamt += 1
                self.z_ok.add((il, j, e))
                if m is None or m[j] is None:
                    fehlt += 1
                    continue
                ist = self.B.fmt(self.B.absaetze[ib], m[j])[e]
                if not gleich(e, soll, ist):
                    falsch += 1
                    falsche.append(m[j])
                    ist_beispiel = ist
            if falsche:
                self.markiere(ib, falsche)
        if gesamt and not fehlt and not falsch:
            return True, f"{_ziel(pp, True)} ist {hilfen.zustand(e, soll)}."
        if fehlt == gesamt:
            return False, f"Ich finde {_ziel(pp)} nicht mehr im Text. Hast du den Text verändert?"
        if fehlt + falsch == gesamt:
            if gleich(e, ist_beispiel, pp.get("vorher")):
                return False, f"{_ziel(pp, True)} ist noch {hilfen.zustand(e, ist_beispiel)}."
            return False, (f"{_ziel(pp, True)} ist {hilfen.zustand(e, ist_beispiel)}. "
                           f"Richtig wäre: {hilfen.zustand(e, soll)}.")
        return False, f"Nur ein Teil von {_ziel(pp)} ist {hilfen.zustand(e, soll)}. Es muss alles sein."

    def absatz(self, pp):
        e, soll = pp["eigenschaft"], pp["wert"]
        if e == "text":
            return self.text(pp)
        if e == "absatz_neu":
            return self.neu(pp)
        if e == "absatz_weg":
            return self.weg(pp)
        fehler = 0
        ist_beispiel = None
        gefunden = False
        for il in pp["absaetze"]:
            self.a_ok.add((il, e))
            if e == "liste":
                self.a_ok.update({(il, "listenebene"), (il, "einzug_links"), (il, "einzug_erste"),
                                  (il, "formatvorlage")})
            ib = self.l2b.get(il)
            if ib is None:
                fehler += 1
                continue
            ist = self.B.absaetze[ib].format[e]
            if not gleich(e, soll, ist):
                fehler += 1
                ist_beispiel = ist
                gefunden = True
                self.markiere_absatz(ib)
        if not fehler:
            return True, f"{_ziel(pp, True)}: {hilfen.zustand(e, soll)}."
        if not gefunden:
            return False, f"Ich finde {_ziel(pp)} nicht mehr im Text."
        teil = "" if fehler == len(pp["absaetze"]) else " (noch nicht bei allen Zeilen)"
        return False, f"{_ziel(pp, True)}: jetzt {hilfen.zustand(e, ist_beispiel)}, richtig wäre {hilfen.zustand(e, soll)}{teil}."

    def text(self, pp):
        il = pp["absaetze"][0]
        self.t_ok.add(il)
        ib = self.l2b.get(il)
        if ib is None:
            return False, f"Ich finde die Zeile „{hilfen.kurz(pp['wert'])}“ nicht."
        ist = self.B.absaetze[ib].text
        if _norm(ist) == _norm(pp["wert"]):
            return True, "Der Text stimmt."
        self._text_markieren(il, ib)
        x, y = hilfen.diff_ausschnitt(ist, pp["wert"])
        return False, f"Da steht: „{x}“ – richtig wäre: „{y}“"

    def neu(self, pp):
        fehlt = []
        for il in pp["absaetze"]:
            self.t_ok.add(il)
            ib = self.l2b.get(il)
            if ib is None:
                fehlt.append(self.L.absaetze[il].text)
            elif _norm(self.B.absaetze[ib].text) != _norm(self.L.absaetze[il].text):
                self._text_markieren(il, ib)
                x, y = hilfen.diff_ausschnitt(self.B.absaetze[ib].text, self.L.absaetze[il].text)
                return False, f"Da steht: „{x}“ – richtig wäre: „{y}“"
        if fehlt:
            return False, f"Die Zeile „{hilfen.kurz(fehlt[0])}“ fehlt noch."
        return True, "Die neue Zeile ist da." if len(pp["absaetze"]) == 1 else "Die neuen Zeilen sind da."

    def weg(self, pp):
        weg = _norm(pp["wert"])
        for ib in self.b_frei:
            t = _norm(self.B.absaetze[ib].text)
            if t and SequenceMatcher(None, t, weg, autojunk=False).ratio() >= 0.8:
                self.b_ok.add(ib)
                self.markiere_absatz(ib)
                return False, f"Die Zeile „{hilfen.kurz(pp['wert'])}“ ist noch da."
        return True, "Die Zeile ist gelöscht."

    def _text_markieren(self, il, ib):
        lt, bt = self.L.absaetze[il].text, self.B.absaetze[ib].text
        pos = []
        for op, i1, i2, j1, j2 in SequenceMatcher(None, lt, bt, autojunk=False).get_opcodes():
            if op != "equal":
                pos.extend(range(j1, j2) if j2 > j1 else [max(0, min(j1, len(bt) - 1))])
        pos = [p for p in pos if 0 <= p < len(bt)]
        if pos:
            self.markiere(ib, pos)

    def dokument(self, pp):
        e, soll = pp["eigenschaft"], pp["wert"]
        self.doc_ok.add(e)
        B = self.B
        ab = B.abschnitte[0]
        if e == "ausrichtung_seite":
            ok = ab.quer == soll
            return ok, ("Das Querformat stimmt." if soll else "Das Hochformat stimmt.") if ok else \
                ("Die Seite steht noch im Hochformat." if soll else "Die Seite steht noch im Querformat.")
        if e == "seitenraender":
            ist = _raender(ab)
            ok = all(abs(x - y) <= 60 for x, y in zip(ist, soll)) or (
                ab.quer and all(abs(x - y) <= 60 for x, y in zip(sorted(ist), sorted(soll))))
            if ok:
                return True, "Die Seitenränder stimmen."
            namen = ["oben", "unten", "links", "rechts"]
            falsch = [f"{n} {hilfen.cm(i)} statt {hilfen.cm(s)}" for n, i, s in zip(namen, ist, soll) if abs(i - s) > 60]
            return False, "Seitenränder: " + ", ".join(falsch) + "."
        if e == "spalten":
            ok = ab.spalten == soll
            return ok, f"Der Text steht in {soll} Spalten." if ok else f"Der Text steht in {ab.spalten} Spalte(n), richtig wären {soll}."
        if e == "seitenumbruch":
            ok = B.seitenumbrueche >= soll
            return ok, "Der Seitenumbruch ist da." if ok else "Es fehlt noch ein Seitenumbruch."
        if e in ("kopfzeile", "fusszeile"):
            ist = B.kopfzeile if e == "kopfzeile" else B.fusszeile
            name = "Kopfzeile" if e == "kopfzeile" else "Fußzeile"
            if _norm(ist) == _norm(soll):
                return True, f"Die {name} stimmt."
            if not ist.strip():
                return False, f"In der {name} steht noch nichts."
            return False, f"In der {name} steht: „{hilfen.kurz(ist)}“ – richtig wäre: „{hilfen.kurz(soll)}“"
        if e == "seitenzahl":
            ok = _hat_seitenzahl(B)
            return ok, "Die Seitenzahlen sind da." if ok else "Es fehlen noch die Seitenzahlen."
        if e == "tabelle":
            z, s = soll
            if any(tuple(t) == (z, s) for t in B.tabellen):
                return True, f"Die Tabelle mit {s} Spalten und {z} Zeilen ist da."
            if not B.tabellen:
                return False, "Ich finde noch keine Tabelle."
            bz, bs = B.tabellen[min(pp.get("index", 0), len(B.tabellen) - 1)]
            return False, f"Die Tabelle hat {bs} Spalten und {bz} Zeilen. Richtig wären {s} Spalten und {z} Zeilen."
        if e == "bilder":
            ok = B.bilder >= pp.get("gesamt", soll)
            return ok, "Das Bild ist da." if ok else "Es fehlt noch ein Bild."
        return True, ""

    def rest(self):
        L, B = self.L, self.B
        funde: list[str] = []
        for ib in self.b_frei:
            if ib in self.b_ok or B.absaetze[ib].leer:
                continue
            funde.append(f"„{hilfen.kurz(B.absaetze[ib].text)}“ gehört nicht in das Dokument.")
            self.markiere_absatz(ib)
        for il in self.l_fehlt:
            if il not in self.t_ok:
                funde.append(f"Es fehlt die Zeile „{hilfen.kurz(L.absaetze[il].text)}“.")
        for il, ib in self.l2b.items():
            la, ba = L.absaetze[il], B.absaetze[ib]
            if il not in self.t_ok and _norm(la.text) != _norm(ba.text):
                x, y = hilfen.diff_ausschnitt(ba.text, la.text)
                funde.append(f"Text verändert: Da steht „{x}“ – richtig wäre „{y}“.")
                self._text_markieren(il, ib)
            m = self.zmap(il)
            # Andere Formatvorlage: Unterschiede, die nur von der Vorlage kommen, nicht extra melden
            stil_anders = not gleich("formatvorlage", la.format["formatvorlage"], ba.format["formatvorlage"])
            gruppen: dict[tuple, list[int]] = {}
            for j, ch in enumerate(la.text):
                if ch.isspace() or m[j] is None:
                    continue
                fl, fb = L.fmt(la, j), B.fmt(ba, m[j])
                for e in ZEICHEN_EIGENSCHAFTEN:
                    if (il, j, e) in self.z_ok or gleich(e, fl[e], fb[e]):
                        continue
                    if stil_anders and gleich(e, fl[e], la.stil_zeichen[e]) and gleich(e, fb[e], ba.stil_zeichen[e]):
                        continue
                    gruppen.setdefault((e, _schluessel(fb[e]), _schluessel(fl[e])), []).append(j)
            for (e, _, _), js in gruppen.items():
                for von, bis in _bereiche(js, la.text):
                    fl, fb = L.fmt(la, von), B.fmt(ba, m[von])
                    funde.append(f"„{hilfen.kurz(la.text[von:bis].strip(), 40)}“ ist {hilfen.zustand(e, fb[e])}, "
                                 f"soll aber {hilfen.zustand(e, fl[e])} sein.")
                self.markiere(ib, [m[j] for j in js])
            for e in ABSATZ_EIGENSCHAFTEN:
                if (il, e) in self.a_ok:
                    continue
                if e == "listenebene" and not (la.format["liste"] and ba.format["liste"]):
                    continue
                if e.startswith("einzug_") and (la.format["liste"] or ba.format["liste"]) \
                        and la.format["liste"] != ba.format["liste"]:
                    continue
                if stil_anders and e != "formatvorlage" and gleich(e, la.format[e], la.stil_format[e]) \
                        and gleich(e, ba.format[e], ba.stil_format[e]):
                    continue
                if not gleich(e, la.format[e], ba.format[e]):
                    funde.append(f"Die Zeile „{hilfen.kurz(la.text, 40)}“ ist {hilfen.zustand(e, ba.format[e])}, "
                                 f"soll aber {hilfen.zustand(e, la.format[e])} sein.")
                    self.markiere_absatz(ib)
        # Dokument-Ebene
        for pp in _dokument_unterschiede(L, B):
            if pp["eigenschaft"] not in self.doc_ok:
                funde.append(_doc_fund(pp))
        if B.seitenumbrueche > L.seitenumbrueche and "seitenumbruch" not in self.doc_ok:
            funde.append("Im Dokument ist ein Seitenumbruch zu viel.")
        if B.bilder > L.bilder and "bilder" not in self.doc_ok:
            funde.append("Im Dokument ist ein Bild zu viel.")
        if len(B.tabellen) > len(L.tabellen) and "tabelle" not in self.doc_ok:
            funde.append("Im Dokument ist eine Tabelle zu viel.")
        if funde:
            return False, "Da ist noch etwas anders als in der Lösung.", funde
        return True, "Sonst ist alles wie in der Lösung.", []


def _doc_fund(pp) -> str:
    e, soll = pp["eigenschaft"], pp["wert"]
    if e == "ausrichtung_seite":
        return "Die Seite soll im Hochformat bleiben." if not soll else "Die Seite soll im Querformat sein."
    if e == "seitenraender":
        return "Die Seitenränder wurden verändert."
    if e == "spalten":
        return "Die Anzahl der Spalten wurde verändert."
    if e == "kopfzeile":
        return "In der Kopfzeile wurde etwas verändert."
    if e == "fusszeile":
        return "In der Fußzeile wurde etwas verändert."
    if e == "seitenzahl":
        return "Seitenzahlen wurden eingefügt, die nicht gebraucht werden."
    if e == "tabelle":
        return "Eine Tabelle ist anders als in der Lösung."
    if e == "bilder":
        return "Bei den Bildern ist etwas anders."
    if e == "seitenumbruch":
        return "Ein Seitenumbruch ist zu viel oder fehlt."
    return "Im Dokument ist etwas anders."


def pruefen(pruefpunkte: list[dict], loesung: Dokument, abgabe: Dokument,
            aufgabe: Dokument | None = None) -> dict:
    """Prüft eine Abgabe. Liefert ein JSON-fähiges Ergebnis."""
    if aufgabe is not None and abgabe.inhalt_gleich(aufgabe):
        return {"hinweis": "unveraendert", "punkte": 0, "bestanden": False, "pruefpunkte": [], "markierungen": []}
    lt, bt = _norm(loesung.text), _norm(abgabe.text)
    if lt and bt and SequenceMatcher(None, lt[:3000], bt[:3000], autojunk=False).ratio() < 0.35:
        return {"hinweis": "falsche_datei", "punkte": 0, "bestanden": False, "pruefpunkte": [], "markierungen": []}
    if not bt and lt:
        return {"hinweis": "leer", "punkte": 0, "bestanden": False, "pruefpunkte": [], "markierungen": []}

    pr = _Pruefung(loesung, abgabe)
    ergebnisse = []
    aktiv = [p for p in pruefpunkte if p.get("aktiv", True)]
    for pp in aktiv:
        if pp["art"] == "rest":
            continue
        if pp["art"] == "zeichen":
            ok, meldung = pr.zeichen(pp)
        elif pp["art"] == "absatz":
            ok, meldung = pr.absatz(pp)
        else:
            ok, meldung = pr.dokument(pp)
        ergebnisse.append(_eintrag(pp, ok, meldung))
    # Abgeschaltete Prüfpunkte: der Rest soll sie nicht doch wieder anmahnen
    for pp in pruefpunkte:
        if not pp.get("aktiv", True) and pp["art"] != "rest":
            vorher = len(pr.marken)
            if pp["art"] == "zeichen":
                pr.zeichen(pp)
            elif pp["art"] == "absatz":
                pr.absatz(pp)
            else:
                pr.dokument(pp)
            del pr.marken[vorher:]
    rest = next((p for p in aktiv if p["art"] == "rest"), None)
    if rest:
        ok, meldung, funde = pr.rest()
        eintrag = _eintrag(rest, ok, meldung)
        eintrag["funde"] = funde[:8] + ([f"… und {len(funde) - 8} weitere Stellen."] if len(funde) > 8 else [])
        ergebnisse.append(eintrag)
    richtig = sum(1 for x in ergebnisse if x["ok"])
    punkte = round(100 * richtig / len(ergebnisse)) if ergebnisse else 100
    return {"hinweis": None, "punkte": punkte, "bestanden": richtig == len(ergebnisse),
            "pruefpunkte": ergebnisse, "markierungen": pr.marken}


def _eintrag(pp, ok, meldung):
    return {"id": pp["id"], "eigenschaft": pp["eigenschaft"], "kategorie": pp["kategorie"],
            "beschreibung": pp["beschreibung"], "ok": bool(ok), "meldung": meldung}
