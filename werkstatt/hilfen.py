"""Texte in einfacher Sprache: Aufgaben, Rückmeldungen und Hilfen pro Word-Funktion.

Alles, was Lernende lesen, steht hier an einem Ort. Wer Formulierungen ändern
will, muss nur diese Datei anfassen.
"""
from __future__ import annotations

# --------------------------------------------------------------------------
# Kategorien (= Fähigkeiten, die der Lernstand ausweist)
# --------------------------------------------------------------------------
# Schlüssel: (Anzeigename, Symbol, Grundschwierigkeit 1-5)
KATEGORIEN = {
    "text":        ("Text schreiben und verbessern", "✏️", 1),
    "schriftstil": ("Fett, kursiv, unterstrichen", "🅱️", 1),
    "schrift":     ("Schriftart und Schriftgröße", "🔤", 1),
    "ausrichtung": ("Text ausrichten", "↔️", 1),
    "farbe":       ("Farben und Textmarker", "🎨", 2),
    "listen":      ("Listen", "📋", 3),
    "vorlagen":    ("Formatvorlagen", "🏷️", 3),
    "absatz":      ("Abstände und Einzüge", "📏", 3),
    "spezial":     ("Besondere Schrift", "✨", 3),
    "seite":       ("Seite einrichten", "📄", 4),
    "kopf_fuss":   ("Kopf- und Fußzeile", "🔝", 4),
    "tabellen":    ("Tabellen", "▦", 4),
    "bilder":      ("Bilder", "🖼️", 4),
}

EIGENSCHAFT_KATEGORIE = {
    "fett": "schriftstil", "kursiv": "schriftstil", "unterstrichen": "schriftstil",
    "schriftart": "schrift", "groesse": "schrift",
    "farbe": "farbe", "textmarker": "farbe",
    "durchgestrichen": "spezial", "position": "spezial", "grossbuchstaben": "spezial",
    "kapitaelchen": "spezial",
    "ausrichtung": "ausrichtung",
    "einzug_links": "absatz", "einzug_rechts": "absatz", "einzug_erste": "absatz",
    "abstand_vor": "absatz", "abstand_nach": "absatz", "zeilenabstand": "absatz",
    "liste": "listen", "listenebene": "listen",
    "formatvorlage": "vorlagen",
    "text": "text", "absatz_neu": "text", "absatz_weg": "text",
    "ausrichtung_seite": "seite", "seitenraender": "seite", "spalten": "seite",
    "seitenumbruch": "seite",
    "kopfzeile": "kopf_fuss", "fusszeile": "kopf_fuss", "seitenzahl": "kopf_fuss",
    "tabelle": "tabellen", "bilder": "bilder",
    "rest": "text",
}


def kategorie(eigenschaft: str) -> str:
    return EIGENSCHAFT_KATEGORIE.get(eigenschaft, "text")


# --------------------------------------------------------------------------
# Werte lesbar machen
# --------------------------------------------------------------------------

def zahl(x: float) -> str:
    """12.0 -> "12", 1.5 -> "1,5"."""
    if abs(x - round(x)) < 1e-6:
        return str(int(round(x)))
    return f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def cm(twips: int) -> str:
    return zahl(round(twips / 567, 2)) + " cm"


def pt_aus_twips(twips: int) -> str:
    return zahl(round(twips / 20, 1)) + " pt"


# Farben: Name, Hex, Familie (Familie entscheidet über "richtig")
FARBEN = [
    ("schwarz", "000000", "schwarz"), ("weiß", "FFFFFF", "weiß"),
    ("grau", "808080", "grau"), ("hellgrau", "BFBFBF", "grau"), ("dunkelgrau", "404040", "grau"),
    ("rot", "FF0000", "rot"), ("dunkelrot", "C00000", "rot"),
    ("orange", "FFC000", "orange"), ("orange", "ED7D31", "orange"),
    ("gelb", "FFFF00", "gelb"),
    ("hellgrün", "92D050", "grün"), ("grün", "00B050", "grün"), ("grün", "00FF00", "grün"),
    ("grün", "70AD47", "grün"), ("dunkelgrün", "375623", "grün"),
    ("hellblau", "00B0F0", "blau"), ("blau", "0070C0", "blau"), ("blau", "0000FF", "blau"),
    ("blau", "4472C4", "blau"), ("dunkelblau", "002060", "blau"), ("dunkelblau", "0F4761", "blau"),
    ("lila", "7030A0", "lila"), ("pink", "FF00FF", "pink"), ("braun", "833C0B", "braun"),
]


def _rgb(hexwert: str):
    try:
        return tuple(int(hexwert[i:i + 2], 16) for i in (0, 2, 4))
    except (ValueError, TypeError):
        return (0, 0, 0)


def _naechste_farbe(hexwert: str):
    if not hexwert or hexwert == "auto":
        return FARBEN[0]
    r, g, b = _rgb(hexwert)
    return min(FARBEN, key=lambda f: sum((x - y) ** 2 for x, y in zip((r, g, b), _rgb(f[1]))))


def farbe_name(hexwert: str) -> str:
    if not hexwert or hexwert == "auto":
        return "schwarz (automatisch)"
    return _naechste_farbe(hexwert)[0]


def farbe_familie(hexwert: str) -> str:
    return _naechste_farbe(hexwert)[2]


TEXTMARKER = {
    "yellow": "gelb", "green": "hellgrün", "cyan": "türkis", "magenta": "pink",
    "blue": "blau", "red": "rot", "darkBlue": "dunkelblau", "darkCyan": "blaugrün",
    "darkGreen": "grün", "darkMagenta": "violett", "darkRed": "dunkelrot",
    "darkYellow": "dunkelgelb", "darkGray": "dunkelgrau", "lightGray": "hellgrau",
    "black": "schwarz", "white": "weiß",
}

VORLAGEN = {
    "normal": "Standard", "title": "Titel", "subtitle": "Untertitel",
    "list paragraph": "Listenabsatz", "quote": "Zitat", "intense quote": "Intensives Zitat",
    "no spacing": "Kein Leerraum", "caption": "Beschriftung",
}


def vorlage_name(name: str | None) -> str:
    if not name:
        return "Standard"
    n = name.lower()
    if n.startswith("heading "):
        return "Überschrift " + n.split()[-1]
    return VORLAGEN.get(n, name)


AUSRICHTUNG = {"links": "linksbündig", "zentriert": "zentriert", "rechts": "rechtsbündig",
               "blocksatz": "im Blocksatz"}

UNTERSTRICHEN = {"single": "unterstrichen", "double": "doppelt unterstrichen",
                 "thick": "dick unterstrichen", "dotted": "gepunktet unterstrichen",
                 "dash": "gestrichelt unterstrichen", "wave": "wellig unterstrichen",
                 "words": "wortweise unterstrichen"}


def zeilenabstand_text(wert: str) -> str:
    art, _, zahlwert = (wert or "faktor:1.0").partition(":")
    x = float(zahlwert or 1)
    if art == "faktor":
        namen = {1.0: "einfach", 1.15: "1,15", 1.5: "1,5-fach", 2.0: "doppelt"}
        for k, v in namen.items():
            if abs(x - k) < 0.03:
                return v
        return zahl(x) + "-fach"
    return ("genau " if art == "genau" else "mindestens ") + zahl(x) + " pt"


def zustand(eigenschaft: str, wert) -> str:
    """Beschreibt einen Wert so, dass er in "… ist ___" passt."""
    e = eigenschaft
    if e == "fett":
        return "fett" if wert else "nicht fett"
    if e == "kursiv":
        return "kursiv (schräg)" if wert else "nicht kursiv"
    if e == "unterstrichen":
        return UNTERSTRICHEN.get(wert, "unterstrichen") if wert else "nicht unterstrichen"
    if e == "durchgestrichen":
        return "durchgestrichen" if wert else "nicht durchgestrichen"
    if e == "grossbuchstaben":
        return "in Großbuchstaben" if wert else "nicht in Großbuchstaben"
    if e == "kapitaelchen":
        return "in Kapitälchen" if wert else "nicht in Kapitälchen"
    if e == "groesse":
        return f"in Schriftgröße {zahl(wert)}"
    if e == "schriftart":
        return f"in der Schriftart {wert}"
    if e == "farbe":
        return farbe_name(wert)
    if e == "textmarker":
        return f"mit Textmarker in {TEXTMARKER.get(wert, wert)} markiert" if wert else "nicht mit Textmarker markiert"
    if e == "position":
        return {"superscript": "hochgestellt", "subscript": "tiefgestellt"}.get(wert, "normal (nicht hoch- oder tiefgestellt)")
    if e == "ausrichtung":
        return AUSRICHTUNG.get(wert, wert)
    if e == "formatvorlage":
        return f"in der Formatvorlage „{vorlage_name(wert)}“"
    if e == "liste":
        return {"aufzaehlung": "eine Aufzählung (mit Punkten)",
                "nummerierung": "eine Nummerierung (1, 2, 3)"}.get(wert, "keine Liste")
    if e == "listenebene":
        return f"auf Listenebene {int(wert) + 1}"
    if e == "zeilenabstand":
        return f"mit Zeilenabstand {zeilenabstand_text(wert)}"
    if e in ("einzug_links", "einzug_rechts"):
        seite = "links" if e == "einzug_links" else "rechts"
        return f"{seite} {cm(wert)} eingerückt" if wert else f"{seite} nicht eingerückt"
    if e == "einzug_erste":
        if wert > 0:
            return f"mit Erstzeileneinzug {cm(wert)}"
        if wert < 0:
            return f"mit hängendem Einzug {cm(-wert)}"
        return "ohne Erstzeileneinzug"
    if e == "abstand_vor":
        return f"mit Abstand vor {pt_aus_twips(wert)}"
    if e == "abstand_nach":
        return f"mit Abstand nach {pt_aus_twips(wert)}"
    return str(wert)


# --------------------------------------------------------------------------
# Aufgabentexte (was zu tun ist)
# --------------------------------------------------------------------------

def kurz(text: str, laenge: int = 45) -> str:
    t = " ".join((text or "").split())
    return t if len(t) <= laenge else t[: laenge - 1].rstrip() + "…"


def ziel_text(pp: dict, fall: str = "akk") -> str:
    """„Wort“ / die Zeilen von „…“ bis „…“ / den ganzen Text (fall: akk oder dat)."""
    if pp.get("ganzer_text"):
        return "den ganzen Text" if fall == "akk" else "dem ganzen Text"
    texte = pp.get("ziel_texte") or [pp.get("text", "")]
    if len(texte) == 1:
        if pp.get("kontext"):
            return f"„{kurz(texte[0], 30)}“ in „{kurz(pp['kontext'], 50)}“"
        return f"„{kurz(texte[0])}“"
    artikel = "die" if fall == "akk" else "den"
    return f"{artikel} Zeilen von „{kurz(texte[0], 30)}“ bis „{kurz(texte[-1], 30)}“"


def aufgabe_text(pp: dict) -> str:
    e, wert, ziel = pp["eigenschaft"], pp.get("wert"), ziel_text(pp)
    dat = ziel_text(pp, "dat")
    Z = ziel[0].upper() + ziel[1:] if ziel.startswith("d") else ziel
    if e == "fett":
        return f"Mach {ziel} fett." if wert else f"{Z} soll nicht mehr fett sein."
    if e == "kursiv":
        return f"Mach {ziel} kursiv (schräg)." if wert else f"{Z} soll nicht mehr kursiv sein."
    if e == "unterstrichen":
        if not wert:
            return f"{Z} soll nicht mehr unterstrichen sein."
        art = UNTERSTRICHEN.get(wert, "unterstrichen")
        return f"Unterstreiche {ziel}." if wert == "single" else f"Mach {ziel} {art}."
    if e == "durchgestrichen":
        return f"Streiche {ziel} durch." if wert else f"{Z} soll nicht mehr durchgestrichen sein."
    if e == "groesse":
        return f"Stell bei {dat} die Schriftgröße {zahl(wert)} ein."
    if e == "schriftart":
        return f"Stell bei {dat} die Schriftart „{wert}“ ein."
    if e == "farbe":
        return f"Färbe {ziel} {farbe_name(wert)}." if wert != "auto" else f"Stell bei {dat} die Schriftfarbe wieder auf „Automatisch“."
    if e == "textmarker":
        if not wert:
            return f"Entferne den Textmarker bei {dat}."
        return f"Markiere {ziel} mit dem Textmarker in {TEXTMARKER.get(wert, wert)}."
    if e == "position":
        if wert == "superscript":
            return f"Stell {ziel} hoch (hochgestellt)."
        if wert == "subscript":
            return f"Stell {ziel} tief (tiefgestellt)."
        return f"{Z} soll normal stehen, nicht hoch oder tief."
    if e == "grossbuchstaben":
        return f"Stell bei {dat} „Großbuchstaben“ ein." if wert else f"Schalte bei {dat} „Großbuchstaben“ aus."
    if e == "kapitaelchen":
        return f"Stell bei {dat} „Kapitälchen“ ein." if wert else f"Schalte bei {dat} „Kapitälchen“ aus."
    if e == "ausrichtung":
        return f"Richte {ziel} {AUSRICHTUNG.get(wert, wert)} aus." if wert != "blocksatz" else f"Setze {ziel} in den Blocksatz."
    if e == "formatvorlage":
        return f"Gib {dat} die Formatvorlage „{vorlage_name(wert)}“."
    if e == "liste":
        if wert == "aufzaehlung":
            return f"Mach aus {dat} eine Aufzählung mit Punkten."
        if wert == "nummerierung":
            return f"Mach aus {dat} eine Nummerierung (1, 2, 3)."
        return f"Bei {dat} soll keine Liste mehr sein."
    if e == "listenebene":
        return f"Stell {ziel} auf Listenebene {int(wert) + 1} (Einzug vergrößern)."
    if e == "zeilenabstand":
        return f"Stell bei {dat} den Zeilenabstand {zeilenabstand_text(wert)} ein."
    if e == "einzug_links":
        return f"Rücke {ziel} links um {cm(wert)} ein." if wert else f"{Z} soll links nicht eingerückt sein."
    if e == "einzug_rechts":
        return f"Rücke {ziel} rechts um {cm(wert)} ein." if wert else f"{Z} soll rechts nicht eingerückt sein."
    if e == "einzug_erste":
        if wert > 0:
            return f"Gib {dat} einen Erstzeileneinzug von {cm(wert)}."
        if wert < 0:
            return f"Gib {dat} einen hängenden Einzug von {cm(-wert)}."
        return f"Entferne bei {dat} den Einzug der ersten Zeile."
    if e == "abstand_vor":
        return f"Stell bei {dat} den Abstand vor auf {pt_aus_twips(wert)}."
    if e == "abstand_nach":
        return f"Stell bei {dat} den Abstand nach auf {pt_aus_twips(wert)}."
    if e == "text":
        return text_aenderung(pp.get("vorher", ""), wert or "")
    if e == "absatz_neu":
        texte = pp.get("ziel_texte") or [wert]
        if len(texte) > 1:
            return "Schreib diese Zeilen dazu: " + ", ".join(f"„{kurz(t, 40)}“" for t in texte)
        return f"Schreib diese Zeile dazu: „{kurz(texte[0], 80)}“"
    if e == "absatz_weg":
        return f"Lösche die Zeile „{kurz(wert, 60)}“."
    if e == "ausrichtung_seite":
        return "Stell die Seite auf Querformat um." if wert else "Stell die Seite auf Hochformat um."
    if e == "seitenraender":
        o, u, l, r = wert
        return f"Stell die Seitenränder ein: oben {cm(o)}, unten {cm(u)}, links {cm(l)}, rechts {cm(r)}."
    if e == "spalten":
        return f"Teile den Text in {wert} Spalten." if wert > 1 else "Der Text soll wieder in einer Spalte stehen."
    if e == "seitenumbruch":
        return "Füge einen Seitenumbruch ein." if wert == 1 else f"Füge {wert} Seitenumbrüche ein."
    if e == "kopfzeile":
        return f"Schreib in die Kopfzeile: „{kurz(wert, 60)}“" if wert else "Lösche den Text in der Kopfzeile."
    if e == "fusszeile":
        return f"Schreib in die Fußzeile: „{kurz(wert, 60)}“" if wert else "Lösche den Text in der Fußzeile."
    if e == "seitenzahl":
        return "Füge Seitenzahlen ein (unten auf der Seite)."
    if e == "tabelle":
        z, s = wert
        return f"Füge eine Tabelle mit {s} Spalten und {z} Zeilen ein."
    if e == "bilder":
        return "Füge ein Bild ein." if wert == 1 else f"Füge {wert} Bilder ein."
    if e == "rest":
        return "Der Rest bleibt genau so, wie er war."
    return f"{ziel}: {zustand(e, wert)}"


def diff_ausschnitt(ist: str, soll: str, umfeld: int = 3) -> tuple[str, str]:
    """Kurze Ausschnitte rund um den ersten Unterschied zweier Texte."""
    from difflib import SequenceMatcher
    a, b = ist.split(), soll.split()
    ops = [o for o in SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    if not ops:
        return kurz(ist, 70), kurz(soll, 70)
    _, i1, i2, j1, j2 = ops[0]
    _, _, i2, _, j2 = ops[-1] if ops[-1][1] - i1 < 12 else ops[0]
    def stueck(w, von, bis):
        anfang, ende = max(0, von - umfeld), min(len(w), bis + umfeld)
        t = " ".join(w[anfang:ende])
        return ("…" if anfang > 0 else "") + t + ("…" if ende < len(w) else "")
    return stueck(a, i1, i2), stueck(b, j1, j2)


def text_aenderung(alt: str, neu: str) -> str:
    """Formuliert eine Textänderung möglichst konkret."""
    from difflib import SequenceMatcher
    a, b = alt.split(), neu.split()
    ops = [o for o in SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    if len(ops) == 1:
        op, i1, i2, j1, j2 = ops[0]
        weg, dazu = " ".join(a[i1:i2]), " ".join(b[j1:j2])
        while weg and dazu and weg[-1] == dazu[-1] and not weg[-1].isalnum():
            weg, dazu = weg[:-1], dazu[:-1]
        if op == "replace":
            if i2 - i1 == 1 and j2 - j1 == 1:
                if dazu.startswith(weg):
                    return f"Schreib „{dazu[len(weg):]}“ direkt hinter „{weg}“."
                if dazu.endswith(weg):
                    return f"Schreib „{dazu[:-len(weg)]}“ direkt vor „{weg}“."
                if weg.lower() == dazu.lower():
                    return f"Verbessere die Groß- und Kleinschreibung: „{weg}“ wird zu „{dazu}“."
            return f"Ersetze „{kurz(weg, 40)}“ durch „{kurz(dazu, 40)}“."
        if op == "delete":
            return f"Lösche „{kurz(weg, 40)}“."
        if op == "insert":
            davor = a[i1 - 1] if i1 > 0 else None
            if davor:
                return f"Schreib „{kurz(dazu, 40)}“ nach „{davor}“ dazu."
            return f"Schreib „{kurz(dazu, 40)}“ an den Anfang dazu."
    return f"Ändere den Text so, dass dort steht: „{kurz(neu, 90)}“"


# --------------------------------------------------------------------------
# Hilfen: wo in Word, Schritt für Schritt, Tastenkürzel
# --------------------------------------------------------------------------
MARKIEREN = "Markiere den Text: Klicke vor das erste Zeichen, halte die linke Maustaste gedrückt und zieh bis zum Ende."
IN_ABSATZ = "Klicke mit der Maus in die Zeile (den Absatz). Bei mehreren Zeilen: alle markieren."
SCHRIFT_DIALOG = "Öffne das Fenster „Schriftart“: Register Start → kleiner Pfeil rechts unten in der Gruppe „Schriftart“ (oder Strg + D)."
ABSATZ_DIALOG = "Öffne das Fenster „Absatz“: Register Start → kleiner Pfeil rechts unten in der Gruppe „Absatz“."

HILFE = {
    "fett": {"wo": "Start → Schriftart → Knopf F",
             "schritte": [MARKIEREN, "Klicke oben auf das Register „Start“.", "Klicke auf den Knopf „F“ (fett)."],
             "kuerzel": "Strg + Umschalt + F"},
    "kursiv": {"wo": "Start → Schriftart → Knopf K",
               "schritte": [MARKIEREN, "Klicke oben auf „Start“.", "Klicke auf den Knopf „K“ (kursiv)."],
               "kuerzel": "Strg + Umschalt + K"},
    "unterstrichen": {"wo": "Start → Schriftart → Knopf U",
                      "schritte": [MARKIEREN, "Klicke oben auf „Start“.", "Klicke auf den Knopf „U“. Für andere Linien: auf den kleinen Pfeil neben „U“."],
                      "kuerzel": "Strg + Umschalt + U"},
    "durchgestrichen": {"wo": "Start → Schriftart → Knopf ab (durchgestrichen)",
                        "schritte": [MARKIEREN, "Klicke oben auf „Start“.", "Klicke auf den Knopf mit dem durchgestrichenen „ab“."],
                        "kuerzel": ""},
    "groesse": {"wo": "Start → Schriftart → Feld mit der Zahl (z. B. 12)",
                "schritte": [MARKIEREN, "Klicke oben auf „Start“.", "Klicke in das Feld mit der Zahl neben dem Schriftnamen.", "Wähle die richtige Zahl aus oder tippe sie ein und drücke Enter."],
                "kuerzel": "Strg + Umschalt + > (größer) / Strg + Umschalt + < (kleiner)"},
    "schriftart": {"wo": "Start → Schriftart → Feld mit dem Schriftnamen (z. B. Aptos)",
                   "schritte": [MARKIEREN, "Klicke oben auf „Start“.", "Klicke in das Feld mit dem Namen der Schrift.", "Such die Schrift in der Liste und klicke darauf."],
                   "kuerzel": ""},
    "farbe": {"wo": "Start → Schriftart → Knopf A mit Farbbalken",
              "schritte": [MARKIEREN, "Klicke oben auf „Start“.", "Klicke auf den kleinen Pfeil neben dem „A“ mit dem Farbbalken.", "Klicke auf die richtige Farbe."],
              "kuerzel": ""},
    "textmarker": {"wo": "Start → Schriftart → Textmarker (Stift)",
                   "schritte": [MARKIEREN, "Klicke oben auf „Start“.", "Klicke auf den kleinen Pfeil neben dem Stift (Textmarker).", "Klicke auf die richtige Farbe."],
                   "kuerzel": ""},
    "position": {"wo": "Start → Schriftart → Knöpfe x² (hoch) und x₂ (tief)",
                 "schritte": [MARKIEREN, "Klicke oben auf „Start“.", "Klicke auf „x²“ für hochgestellt oder „x₂“ für tiefgestellt."],
                 "kuerzel": "Hoch: Strg + Umschalt + +   ·   Tief: Strg + #"},
    "grossbuchstaben": {"wo": "Start → Schriftart-Fenster → Großbuchstaben",
                        "schritte": [MARKIEREN, SCHRIFT_DIALOG, "Setze den Haken bei „Großbuchstaben“ und klicke auf OK."],
                        "kuerzel": ""},
    "kapitaelchen": {"wo": "Start → Schriftart-Fenster → Kapitälchen",
                     "schritte": [MARKIEREN, SCHRIFT_DIALOG, "Setze den Haken bei „Kapitälchen“ und klicke auf OK."],
                     "kuerzel": ""},
    "ausrichtung": {"wo": "Start → Absatz → Knöpfe mit den Linien",
                    "schritte": [IN_ABSATZ, "Klicke oben auf „Start“.", "In der Gruppe „Absatz“ gibt es vier Knöpfe mit Linien: links, zentriert, rechts, Blocksatz. Klicke auf den richtigen."],
                    "kuerzel": "Links: Strg + L · Zentriert: Strg + E · Rechts: Strg + R · Blocksatz: Strg + B"},
    "liste": {"wo": "Start → Absatz → Aufzählungszeichen (Punkte) oder Nummerierung (1, 2, 3)",
              "schritte": ["Markiere alle Zeilen, die zur Liste gehören.", "Klicke oben auf „Start“.", "Klicke in der Gruppe „Absatz“ auf den Knopf mit den Punkten (Aufzählung) oder mit 1, 2, 3 (Nummerierung)."],
              "kuerzel": ""},
    "listenebene": {"wo": "Start → Absatz → Einzug vergrößern",
                    "schritte": ["Klicke in die Zeile der Liste.", "Drück die Tabulator-Taste (Tab) – oder klicke auf „Einzug vergrößern“."],
                    "kuerzel": "Tab (eine Ebene tiefer) · Umschalt + Tab (eine Ebene höher)"},
    "formatvorlage": {"wo": "Start → Formatvorlagen",
                      "schritte": [IN_ABSATZ, "Klicke oben auf „Start“.", "Klicke rechts in der Gruppe „Formatvorlagen“ auf die richtige Vorlage (z. B. „Überschrift 1“)."],
                      "kuerzel": "Überschrift 1: Strg + Alt + 1 · Überschrift 2: Strg + Alt + 2"},
    "zeilenabstand": {"wo": "Start → Absatz → Zeilen- und Absatzabstand",
                      "schritte": [IN_ABSATZ, "Klicke oben auf „Start“.", "Klicke auf den Knopf mit den Linien und den zwei Pfeilen (Zeilenabstand).", "Wähle die richtige Zahl."],
                      "kuerzel": "Einfach: Strg + 1 · 1,5-fach: Strg + 5 · Doppelt: Strg + 2"},
    "abstand_vor": {"wo": "Layout → Abstand → Vor",
                    "schritte": [IN_ABSATZ, "Klicke oben auf „Layout“.", "Stell bei „Abstand – Vor“ die richtige Zahl ein."],
                    "kuerzel": ""},
    "abstand_nach": {"wo": "Layout → Abstand → Nach",
                     "schritte": [IN_ABSATZ, "Klicke oben auf „Layout“.", "Stell bei „Abstand – Nach“ die richtige Zahl ein."],
                     "kuerzel": ""},
    "einzug_links": {"wo": "Layout → Einzug → Links",
                     "schritte": [IN_ABSATZ, "Klicke oben auf „Layout“.", "Stell bei „Einzug – Links“ die richtige Zahl ein."],
                     "kuerzel": ""},
    "einzug_rechts": {"wo": "Layout → Einzug → Rechts",
                      "schritte": [IN_ABSATZ, "Klicke oben auf „Layout“.", "Stell bei „Einzug – Rechts“ die richtige Zahl ein."],
                      "kuerzel": ""},
    "einzug_erste": {"wo": "Start → Absatz-Fenster → Sondereinzug",
                     "schritte": [IN_ABSATZ, ABSATZ_DIALOG, "Wähle bei „Sondereinzug“: „Erste Zeile“ oder „Hängend“.", "Stell rechts daneben die Zahl ein und klicke auf OK."],
                     "kuerzel": ""},
    "text": {"wo": "direkt im Text",
             "schritte": ["Klicke mit der Maus an die Stelle im Text.", "Lösche falsche Buchstaben mit der Rück-Taste (←) oder Entf.", "Tippe die richtigen Buchstaben ein."],
             "kuerzel": ""},
    "absatz_neu": {"wo": "direkt im Text",
                   "schritte": ["Klicke an das Ende der Zeile davor.", "Drück Enter. Jetzt bist du in einer neuen Zeile.", "Tippe den Text genau ab."],
                   "kuerzel": ""},
    "absatz_weg": {"wo": "direkt im Text",
                   "schritte": ["Markiere die ganze Zeile.", "Drück die Entf-Taste."],
                   "kuerzel": ""},
    "ausrichtung_seite": {"wo": "Layout → Ausrichtung",
                          "schritte": ["Klicke oben auf „Layout“.", "Klicke auf „Ausrichtung“.", "Wähle „Hochformat“ oder „Querformat“."],
                          "kuerzel": ""},
    "seitenraender": {"wo": "Layout → Seitenränder → Benutzerdefinierte Seitenränder",
                      "schritte": ["Klicke oben auf „Layout“.", "Klicke auf „Seitenränder“ und ganz unten auf „Benutzerdefinierte Seitenränder“.", "Trage oben, unten, links und rechts die Zahlen ein und klicke auf OK."],
                      "kuerzel": ""},
    "spalten": {"wo": "Layout → Spalten",
                "schritte": ["Markiere den Text (oder alles mit Strg + A).", "Klicke oben auf „Layout“.", "Klicke auf „Spalten“ und wähle die Anzahl."],
                "kuerzel": ""},
    "seitenumbruch": {"wo": "Einfügen → Seitenumbruch",
                      "schritte": ["Klicke an die Stelle, ab der eine neue Seite anfangen soll.", "Klicke oben auf „Einfügen“.", "Klicke auf „Seitenumbruch“."],
                      "kuerzel": "Strg + Enter"},
    "kopfzeile": {"wo": "Einfügen → Kopfzeile",
                  "schritte": ["Klicke doppelt ganz oben auf die Seite (oder: Einfügen → Kopfzeile → Kopfzeile bearbeiten).", "Tippe den Text.", "Klicke auf „Kopf- und Fußzeile schließen“."],
                  "kuerzel": ""},
    "fusszeile": {"wo": "Einfügen → Fußzeile",
                  "schritte": ["Klicke doppelt ganz unten auf die Seite (oder: Einfügen → Fußzeile → Fußzeile bearbeiten).", "Tippe den Text.", "Klicke auf „Kopf- und Fußzeile schließen“."],
                  "kuerzel": ""},
    "seitenzahl": {"wo": "Einfügen → Seitenzahl",
                   "schritte": ["Klicke oben auf „Einfügen“.", "Klicke auf „Seitenzahl“ → „Seitenende“.", "Wähle eine Vorlage aus, zum Beispiel „Einfache Zahl 2“."],
                   "kuerzel": ""},
    "tabelle": {"wo": "Einfügen → Tabelle",
                "schritte": ["Klicke an die Stelle, wo die Tabelle hin soll.", "Klicke oben auf „Einfügen“ und dann auf „Tabelle“.", "Fahre mit der Maus über die Kästchen, bis die richtige Anzahl Spalten und Zeilen orange ist. Dann klicken."],
                "kuerzel": ""},
    "bilder": {"wo": "Einfügen → Bilder",
               "schritte": ["Klicke an die Stelle, wo das Bild hin soll.", "Klicke oben auf „Einfügen“ und dann auf „Bilder“.", "Wähle ein Bild aus und klicke auf „Einfügen“."],
               "kuerzel": ""},
    "rest": {"wo": "überall im Dokument",
             "schritte": ["Schau dir die gelb markierten Stellen in der Vorschau an.", "Mach dort rückgängig, was nicht verändert werden sollte (Strg + Z hilft)."],
             "kuerzel": "Rückgängig: Strg + Z"},
}


def hilfe(eigenschaft: str) -> dict:
    return HILFE.get(eigenschaft, {"wo": "", "schritte": [], "kuerzel": ""})


# Lob- und Ermutigungstexte
LOB = ["Super gemacht!", "Toll, alles richtig!", "Klasse!", "Spitze, du kannst das!"]
FAST = ["Fast geschafft!", "Du bist auf einem guten Weg!", "Schon einiges richtig!"]
NOCH = ["Noch nicht ganz – du schaffst das!", "Bleib dran, das wird!", "Probier es nochmal – Schritt für Schritt."]
