"""Erzeugt Word-Dateien aus einer einfachen Beschreibung.

Grundlage ist eine echte, mit Word gespeicherte Datei (Ordner ``vorlage``):
Formatvorlagen, Design und Einstellungen stammen 1:1 aus Word. Nur der
Dokumentinhalt (und bei Bedarf Listen, Kopf- und Fußzeile) wird erzeugt.

Verwendet von den Standardaufgaben und den Tests.

Beispiel::

    doc = Doc([
        P("Mein Hund", stil="berschrift1"),
        P([("Bello ist ", {}), ("sehr", {"fett": True}), (" lieb.", {})]),
        P("Futter", liste="punkte"),
        Tabelle([["Name", "Alter"], ["Bello", "3"]]),
    ], fuss_seitenzahl=True)
    data = baue(doc)          # bytes einer .docx-Datei
"""
from __future__ import annotations

import io
import os
import zipfile
from dataclasses import dataclass, field
from xml.sax.saxutils import escape

VORLAGE = os.path.join(os.path.dirname(__file__), "vorlage")
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
      'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" mc:Ignorable="w14"')


@dataclass
class P:
    inhalt: object = ""                 # str oder Liste von (Text, Format-dict)
    stil: str | None = None             # Formatvorlagen-Id, z. B. "berschrift1"
    ausrichtung: str | None = None      # left / center / right / both
    liste: str | None = None            # "punkte" / "zahlen"
    ebene: int = 0
    zeilenabstand: float | None = None  # Faktor, z. B. 1.5
    abstand_vor: int | None = None      # pt
    abstand_nach: int | None = None     # pt
    einzug_links: int | None = None     # Twips
    einzug_erste: int | None = None     # Twips (negativ = hängend)
    seitenumbruch_davor: bool = False
    fmt: dict = field(default_factory=dict)   # Format für den ganzen Absatz (wenn inhalt str)


@dataclass
class Tabelle:
    zeilen: list[list[str]]


@dataclass
class Doc:
    bloecke: list
    kopf: str | None = None
    fuss: str | None = None
    fuss_seitenzahl: bool = False
    quer: bool = False
    raender: tuple | None = None        # (oben, unten, links, rechts) in Twips
    spalten: int = 1


def _rpr(f: dict) -> str:
    if not f:
        return ""
    t = []
    if f.get("schriftart"):
        s = escape(f["schriftart"], {'"': "&quot;"})
        t.append(f'<w:rFonts w:ascii="{s}" w:hAnsi="{s}" w:cs="{s}"/>')
    if f.get("fett"):
        t.append("<w:b/><w:bCs/>")
    if f.get("kursiv"):
        t.append("<w:i/><w:iCs/>")
    if f.get("grossbuchstaben"):
        t.append("<w:caps/>")
    if f.get("durchgestrichen"):
        t.append("<w:strike/>")
    if f.get("farbe"):
        t.append(f'<w:color w:val="{f["farbe"]}"/>')
    if f.get("groesse"):
        hp = int(round(f["groesse"] * 2))
        t.append(f'<w:sz w:val="{hp}"/><w:szCs w:val="{hp}"/>')
    if f.get("textmarker"):
        t.append(f'<w:highlight w:val="{f["textmarker"]}"/>')
    if f.get("unterstrichen"):
        u = f["unterstrichen"] if isinstance(f["unterstrichen"], str) else "single"
        t.append(f'<w:u w:val="{u}"/>')
    if f.get("position"):
        t.append(f'<w:vertAlign w:val="{f["position"]}"/>')
    return "<w:rPr>" + "".join(t) + "</w:rPr>" if t else ""


def _lauf(text: str, f: dict) -> str:
    teile = text.split("\t")
    inner = []
    for k, teil in enumerate(teile):
        if k:
            inner.append("<w:tab/>")
        if teil:
            inner.append(f'<w:t xml:space="preserve">{escape(teil)}</w:t>')
    return f"<w:r>{_rpr(f)}{''.join(inner)}</w:r>"


def _absatz(p: P) -> str:
    ppr = []
    stil = p.stil or ("Listenabsatz" if p.liste else None)
    if stil:
        ppr.append(f'<w:pStyle w:val="{stil}"/>')
    if p.seitenumbruch_davor:
        pass  # wird als eigener Umbruch-Lauf erzeugt (so macht es Word mit Strg+Enter)
    if p.liste:
        num = 1 if p.liste == "punkte" else 2
        ppr.append(f'<w:numPr><w:ilvl w:val="{p.ebene}"/><w:numId w:val="{num}"/></w:numPr>')
    sp = []
    if p.abstand_vor is not None:
        sp.append(f'w:before="{p.abstand_vor * 20}"')
    if p.abstand_nach is not None:
        sp.append(f'w:after="{p.abstand_nach * 20}"')
    if p.zeilenabstand is not None:
        sp.append(f'w:line="{int(round(p.zeilenabstand * 240))}" w:lineRule="auto"')
    if sp:
        ppr.append(f"<w:spacing {' '.join(sp)}/>")
    ind = []
    if p.einzug_links is not None:
        ind.append(f'w:left="{p.einzug_links}"')
    if p.einzug_erste is not None:
        ind.append(f'w:firstLine="{p.einzug_erste}"' if p.einzug_erste >= 0 else f'w:hanging="{-p.einzug_erste}"')
    if ind:
        ppr.append(f"<w:ind {' '.join(ind)}/>")
    if p.liste:
        ppr.append("<w:contextualSpacing/>")
    if p.ausrichtung:
        ppr.append(f'<w:jc w:val="{p.ausrichtung}"/>')
    ppr_xml = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    if isinstance(p.inhalt, str):
        laeufe = _lauf(p.inhalt, p.fmt) if p.inhalt else ""
    else:
        laeufe = "".join(_lauf(t, f) for t, f in p.inhalt)
    umbruch = '<w:r><w:br w:type="page"/></w:r>' if p.seitenumbruch_davor else ""
    return f"<w:p>{ppr_xml}{umbruch}{laeufe}</w:p>"


def _tabelle(t: Tabelle) -> str:
    spalten = max(len(z) for z in t.zeilen)
    breite = 9062 // spalten
    rand = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
                   for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    out = [f'<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders>{rand}</w:tblBorders>'
           f'<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" '
           f'w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>']
    out.append("".join(f'<w:gridCol w:w="{breite}"/>' for _ in range(spalten)))
    out.append("</w:tblGrid>")
    for zeile in t.zeilen:
        out.append("<w:tr>")
        for k in range(spalten):
            text = zeile[k] if k < len(zeile) else ""
            inhalt = _lauf(text, {}) if text else ""
            out.append(f'<w:tc><w:tcPr><w:tcW w:w="{breite}" w:type="dxa"/></w:tcPr>'
                       f'<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>{inhalt}</w:p></w:tc>')
        out.append("</w:tr>")
    out.append("</w:tbl>")
    # Word verlangt nach einer Tabelle einen Absatz
    return "".join(out)


_PUNKTE = [("\uf0b7", "Symbol"), ("o", "Courier New"), ("\uf0a7", "Wingdings")]
_ZAHLEN = ["decimal", "lowerLetter", "lowerRoman"]
_LVL_PUNKT = ('<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="{c}"/>'
              '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="{links}" w:hanging="360"/></w:pPr>'
              '<w:rPr><w:rFonts w:ascii="{f}" w:hAnsi="{f}" w:hint="default"/></w:rPr></w:lvl>')
_LVL_ZAHL = ('<w:lvl w:ilvl="{i}"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:lvlText w:val="%{n}."/>'
             '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="{links}" w:hanging="360"/></w:pPr></w:lvl>')
_PUNKT_EBENEN = "".join(_LVL_PUNKT.format(i=i, c=c, f=f, links=720 + 720 * i) for i, (c, f) in enumerate(_PUNKTE))
_ZAHL_EBENEN = "".join(_LVL_ZAHL.format(i=i, fmt=fmt, n=i + 1, links=720 + 720 * i) for i, fmt in enumerate(_ZAHLEN))

NUMBERING = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering {NS}>
<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/>{_PUNKT_EBENEN}</w:abstractNum>
<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="hybridMultilevel"/>{_ZAHL_EBENEN}</w:abstractNum>
<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>
</w:numbering>"""


def _kopf_fuss(tag: str, text: str | None, seitenzahl: bool) -> str:
    stil = "Kopfzeile" if tag == "hdr" else "Fuzeile"
    inhalt = _lauf(text, {}) if text else ""
    feld = ""
    if seitenzahl:
        feld = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
                '<w:r><w:instrText xml:space="preserve"> PAGE   \\* MERGEFORMAT </w:instrText></w:r>'
                '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r>'
                '<w:r><w:fldChar w:fldCharType="end"/></w:r>')
    jc = '<w:jc w:val="center"/>' if seitenzahl and not text else ""
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:{tag} {NS}>'
            f'<w:p><w:pPr><w:pStyle w:val="{stil}"/>{jc}</w:pPr>{inhalt}{feld}</w:p></w:{tag}>')


KOPF_FUSS_STILE = """<w:style w:type="paragraph" w:styleId="Kopfzeile"><w:name w:val="header"/><w:basedOn w:val="Standard"/><w:link w:val="KopfzeileZchn"/><w:uiPriority w:val="99"/><w:unhideWhenUsed/><w:pPr><w:tabs><w:tab w:val="center" w:pos="4536"/><w:tab w:val="right" w:pos="9072"/></w:tabs><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:style><w:style w:type="character" w:customStyle="1" w:styleId="KopfzeileZchn"><w:name w:val="Kopfzeile Zchn"/><w:basedOn w:val="Absatz-Standardschriftart"/><w:link w:val="Kopfzeile"/><w:uiPriority w:val="99"/></w:style><w:style w:type="paragraph" w:styleId="Fuzeile"><w:name w:val="footer"/><w:basedOn w:val="Standard"/><w:link w:val="FuzeileZchn"/><w:uiPriority w:val="99"/><w:unhideWhenUsed/><w:pPr><w:tabs><w:tab w:val="center" w:pos="4536"/><w:tab w:val="right" w:pos="9072"/></w:tabs><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:style><w:style w:type="character" w:customStyle="1" w:styleId="FuzeileZchn"><w:name w:val="Fußzeile Zchn"/><w:basedOn w:val="Absatz-Standardschriftart"/><w:link w:val="Fuzeile"/><w:uiPriority w:val="99"/></w:style>"""


def _lies_vorlage() -> dict[str, bytes]:
    teile = {}
    for wurzel, _, dateien in os.walk(VORLAGE):
        for d in dateien:
            pfad = os.path.join(wurzel, d)
            name = os.path.relpath(pfad, VORLAGE).replace(os.sep, "/")
            with open(pfad, "rb") as f:
                teile[name] = f.read()
    return teile


def baue(doc: Doc) -> bytes:
    teile = _lies_vorlage()
    rels = teile["word/_rels/document.xml.rels"].decode("utf-8")
    ct = teile["[Content_Types].xml"].decode("utf-8")
    styles = teile["word/styles.xml"].decode("utf-8")

    body = []
    for b in doc.bloecke:
        if isinstance(b, Tabelle):
            body.append(_tabelle(b))
            body.append("<w:p/>")
        else:
            body.append(_absatz(b))

    def neue_rel(rid, typ, ziel):
        nonlocal rels
        rels = rels.replace("</Relationships>",
                            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/{typ}" Target="{ziel}"/></Relationships>')

    def neuer_ct(teil, typ):
        nonlocal ct
        ct = ct.replace("</Types>", f'<Override PartName="/word/{teil}" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.{typ}+xml"/></Types>')

    if any(isinstance(b, P) and b.liste for b in doc.bloecke):
        teile["word/numbering.xml"] = NUMBERING.encode("utf-8")
        neue_rel("rId20", "numbering", "numbering.xml")
        neuer_ct("numbering.xml", "numbering")

    refs = ""
    if doc.kopf or doc.fuss or doc.fuss_seitenzahl:
        styles = styles.replace("</w:styles>", KOPF_FUSS_STILE + "</w:styles>")
    if doc.kopf:
        teile["word/header1.xml"] = _kopf_fuss("hdr", doc.kopf, False).encode("utf-8")
        neue_rel("rId21", "header", "header1.xml")
        neuer_ct("header1.xml", "header")
        refs += '<w:headerReference w:type="default" r:id="rId21"/>'
    if doc.fuss or doc.fuss_seitenzahl:
        teile["word/footer1.xml"] = _kopf_fuss("ftr", doc.fuss, doc.fuss_seitenzahl).encode("utf-8")
        neue_rel("rId22", "footer", "footer1.xml")
        neuer_ct("footer1.xml", "footer")
        refs += '<w:footerReference w:type="default" r:id="rId22"/>'

    o, u, l, r = doc.raender or (1417, 1134, 1417, 1417)
    if doc.quer:
        groesse = '<w:pgSz w:w="16838" w:h="11906" w:orient="landscape"/>'
    else:
        groesse = '<w:pgSz w:w="11906" w:h="16838"/>'
    spalten = f'<w:cols w:num="{doc.spalten}" w:space="708"/>' if doc.spalten > 1 else '<w:cols w:space="708"/>'
    sect = (f'<w:sectPr>{refs}{groesse}<w:pgMar w:top="{o}" w:right="{r}" w:bottom="{u}" w:left="{l}" '
            f'w:header="708" w:footer="708" w:gutter="0"/>{spalten}<w:docGrid w:linePitch="360"/></w:sectPr>')
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document {NS}>'
                f'<w:body>{"".join(body)}{sect}</w:body></w:document>')
    teile["word/document.xml"] = document.encode("utf-8")
    teile["word/_rels/document.xml.rels"] = rels.encode("utf-8")
    teile["[Content_Types].xml"] = ct.encode("utf-8")
    teile["word/styles.xml"] = styles.encode("utf-8")

    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", teile.pop("[Content_Types].xml"))
        zf.writestr("_rels/.rels", teile.pop("_rels/.rels"))
        for name in sorted(teile):
            zf.writestr(name, teile[name])
    return puffer.getvalue()
