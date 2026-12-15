"""Zeigt ein Word-Dokument als HTML-Seite an – mit seiner Formatierung.

Dient als Hilfe („So soll es aussehen“) und im Ergebnis („Hier stimmt noch
etwas nicht“ – markierte Stellen). Es ist eine vereinfachte Darstellung, kein
exaktes Abbild.
"""
from __future__ import annotations

from html import escape

from markupsafe import Markup

from .docx_model import Dokument

TEXTMARKER_CSS = {
    "yellow": "#ffff00", "green": "#00ff00", "cyan": "#00ffff", "magenta": "#ff00ff", "blue": "#0000ff",
    "red": "#ff0000", "darkBlue": "#000080", "darkCyan": "#008080", "darkGreen": "#008000",
    "darkMagenta": "#800080", "darkRed": "#800000", "darkYellow": "#808000", "darkGray": "#808080",
    "lightGray": "#c0c0c0", "black": "#000000", "white": "#ffffff",
}


def _zeichen_css(f: dict) -> str:
    css = [f"font-family:'{f['schriftart']}',sans-serif", f"font-size:{f['groesse']}pt"]
    if f["fett"]:
        css.append("font-weight:bold")
    if f["kursiv"]:
        css.append("font-style:italic")
    deko = []
    if f["unterstrichen"]:
        deko.append("underline")
    if f["durchgestrichen"]:
        deko.append("line-through")
    if deko:
        css.append("text-decoration:" + " ".join(deko))
        if f["unterstrichen"] == "double":
            css.append("text-decoration-style:double")
    if f["farbe"] and f["farbe"] != "auto":
        css.append(f"color:#{f['farbe']}")
    if f["textmarker"]:
        css.append(f"background:{TEXTMARKER_CSS.get(f['textmarker'], '#ffff00')}")
    if f["position"] == "superscript":
        css.append("vertical-align:super;font-size:" + str(round(f["groesse"] * 0.65, 1)) + "pt")
    elif f["position"] == "subscript":
        css.append("vertical-align:sub;font-size:" + str(round(f["groesse"] * 0.65, 1)) + "pt")
    if f["grossbuchstaben"]:
        css.append("text-transform:uppercase")
    if f["kapitaelchen"]:
        css.append("font-variant:small-caps")
    return ";".join(css)


def _absatz_css(p) -> str:
    f = p.format
    css = [f"text-align:{ {'links': 'left', 'zentriert': 'center', 'rechts': 'right', 'blocksatz': 'justify'}.get(f['ausrichtung'], 'left')}"]
    css.append(f"margin:{f['abstand_vor'] / 20}pt {f['einzug_rechts'] / 20}pt {f['abstand_nach'] / 20}pt {f['einzug_links'] / 20}pt")
    if f["einzug_erste"]:
        css.append(f"text-indent:{f['einzug_erste'] / 20}pt")
    art, _, wert = f["zeilenabstand"].partition(":")
    if art == "faktor":
        css.append(f"line-height:{round(float(wert) * 1.2, 2)}")
    else:
        css.append(f"line-height:{wert}pt")
    if not p.text.strip() and p.zeichen == []:
        css.append("min-height:1em")
    return ";".join(css)


def _absatz_html(dok: Dokument, p, marken: list, nummer: int | None) -> str:
    teile = []
    if p.format["liste"]:
        zeichen = "•" if p.format["liste"] == "aufzaehlung" else f"{nummer}."
        teile.append(f'<span class="listenzeichen">{zeichen}</span>')
    i = 0
    text = p.text
    while i < len(text):
        fid = p.zeichen[i]
        markiert = any(v <= i < b for v, b in marken)
        j = i + 1
        while j < len(text) and p.zeichen[j] == fid and any(v <= j < b for v, b in marken) == markiert:
            j += 1
        stueck = escape(text[i:j]).replace("\n", "<br>").replace("\t", "&emsp;")
        klasse = ' class="markiert"' if markiert else ""
        teile.append(f'<span style="{_zeichen_css(dok.formate[fid])}"{klasse}>{stueck}</span>')
        i = j
    if not text:
        teile.append("&nbsp;")
    klasse = ' class="liste"' if p.format["liste"] else ""
    if any(b <= 0 or (v == 0 and b >= len(text)) for v, b in marken) and not text.strip():
        klasse = ' class="markiert-absatz"'
    return f'<p{klasse} style="{_absatz_css(p)}">{"".join(teile)}</p>'


def als_html(dok: Dokument, markierungen: list | None = None) -> Markup:
    marken: dict[int, list] = {}
    for nr, von, bis in markierungen or []:
        marken.setdefault(nr, []).append((von, bis))
    ab = dok.abschnitte[0]
    klasse = "seite quer" if ab.quer else "seite"
    rand = f"padding:{ab.rand_oben / 1440 * 0.9}in {ab.rand_rechts / 1440 * 0.9}in {ab.rand_unten / 1440 * 0.9}in {ab.rand_links / 1440 * 0.9}in"
    html = [f'<div class="{klasse}" style="{rand}">']
    if dok.kopfzeile:
        html.append(f'<div class="kopfzeile">{escape(dok.kopfzeile)}</div>')
    spalten = f' style="column-count:{ab.spalten}"' if ab.spalten > 1 else ""
    html.append(f'<div class="inhalt"{spalten}>')

    zaehler: dict[int, int] = {}
    tabelle_offen = None
    zeile_offen = None
    for p in dok.absaetze:
        if p.format["liste"] == "nummerierung":
            ebene = p.format["listenebene"]
            zaehler[ebene] = zaehler.get(ebene, 0) + 1
            for tiefer in [e for e in zaehler if e > ebene]:
                del zaehler[tiefer]
            nummer = zaehler[ebene]
        else:
            if not p.format["liste"] and p.text.strip():
                zaehler.clear()
            nummer = None
        if p.tabelle is not None:
            t, z, s = p.tabelle
            if tabelle_offen != t:
                if tabelle_offen is not None:
                    html.append("</td></tr></table>")
                html.append('<table class="tabelle"><tr><td>')
                tabelle_offen, zeile_offen, spalte = t, 0, 0
            elif z != zeile_offen:
                html.append("</td></tr><tr><td>")
                zeile_offen, spalte = z, 0
            elif s != spalte:
                html.append("</td><td>")
            spalte = s
        elif tabelle_offen is not None:
            html.append("</td></tr></table>")
            tabelle_offen = None
        html.append(_absatz_html(dok, p, marken.get(p.nr, []), nummer))
    if tabelle_offen is not None:
        html.append("</td></tr></table>")
    html.append("</div>")
    if dok.fusszeile or any("PAGE" in f for f in dok.fuss_felder):
        fuss = escape(dok.fusszeile) if dok.fusszeile else ""
        if any("PAGE" in f for f in dok.fuss_felder):
            fuss = (fuss + " " if fuss else "") + "‹Seitenzahl›"
        html.append(f'<div class="fusszeile">{fuss}</div>')
    html.append("</div>")
    return Markup("".join(html))
