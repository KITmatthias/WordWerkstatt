"""Tests der Prüflogik mit nachgestellten Schülerabgaben."""
import io
import os
import zipfile

import pytest

from werkstatt.docx_bauer import Doc, P, Tabelle, baue
from werkstatt.docx_model import DocxFehler, lade
from werkstatt.vergleich import ableiten, pruefen
from werkstatt import standardaufgaben as std

F = {"fett": True}
HIER = os.path.dirname(__file__)


def _std(schluessel):
    return next(a for a in std.AUFGABEN if a["id"].endswith(schluessel))


def _pruefe(aufgabe: Doc, loesung: Doc, abgabe, nach=None):
    A, L = lade(baue(aufgabe)), lade(baue(loesung))
    pp = ableiten(A, L)
    daten = abgabe if isinstance(abgabe, bytes) else baue(abgabe)
    if nach:
        daten = nach(daten)
    return pruefen(pp, L, lade(daten), A), pp


def _ersetze(daten: bytes, teil: str, alt: str, neu: str) -> bytes:
    """Ändert einen Teil im Zip – simuliert, wie Word Dinge anders speichert."""
    rein = zipfile.ZipFile(io.BytesIO(daten))
    raus = io.BytesIO()
    with zipfile.ZipFile(raus, "w") as z:
        for n in rein.namelist():
            inhalt = rein.read(n)
            if n == teil:
                s = inhalt.decode("utf-8")
                assert alt in s, f"{alt!r} nicht in {teil}"
                inhalt = s.replace(alt, neu).encode("utf-8")
            z.writestr(n, inhalt)
    return raus.getvalue()


def _ok(ergebnis):
    return {p["eigenschaft"]: p["ok"] for p in ergebnis["pruefpunkte"]}


# ------------------------------------------------------------------ Grundlagen

def test_alle_standardaufgaben_loesung_besteht_aufgabe_nicht():
    for a in std.AUFGABEN:
        A, L = lade(baue(a["aufgabe"])), lade(baue(a["loesung"]))
        pp = ableiten(A, L)
        assert len(pp) >= 2, a["id"]
        assert pruefen(pp, L, L, A)["bestanden"], a["id"]
        assert pruefen(pp, L, A, A)["hinweis"] == "unveraendert", a["id"]


def test_fett_richtig_auch_wenn_word_den_text_anders_aufteilt():
    a = _std("fett")
    abgabe = Doc([P("Mein Hund"), P([("Ich habe einen Hund. Er heißt ", {}), ("Be", F), ("llo", F),
                                     (". Bello ist braun und sehr lustig.", {})]),
                  P("Am liebsten spielt er mit seinem Ball.")])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert erg["bestanden"], erg


def test_fett_vergessen():
    a = _std("fett")
    abgabe = Doc([P("Mein Hund"), P(std.HUND + " "), P("Am liebsten spielt er mit seinem Ball.")])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert not erg["bestanden"]
    assert _ok(erg)["fett"] is False
    assert "noch nicht fett" in erg["pruefpunkte"][0]["meldung"]


def test_falsches_bello_fett():
    """Das zweite „Bello“ statt des ersten fett: Prüfpunkt und Rest schlagen an."""
    a = _std("fett")
    abgabe = Doc([P("Mein Hund"), P([("Ich habe einen Hund. Er heißt Bello. ", {}), ("Bello", F),
                                     (" ist braun und sehr lustig.", {})]),
                  P("Am liebsten spielt er mit seinem Ball.")])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert _ok(erg) == {"fett": False, "rest": False}
    rest = erg["pruefpunkte"][-1]
    assert any("soll aber nicht fett" in f for f in rest["funde"])


def test_ganzer_satz_fett_ist_zu_viel():
    a = _std("fett")
    abgabe = Doc([P("Mein Hund"), P(std.HUND, fmt=F), P("Am liebsten spielt er mit seinem Ball.")])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert _ok(erg) == {"fett": True, "rest": False}
    assert erg["markierungen"], "die zu viel formatierte Stelle wird markiert"


def test_versehentlicher_tippfehler_faellt_auf():
    a = _std("fett")
    abgabe = Doc([P("Mein Hundd"), P([("Ich habe einen Hund. Er heißt ", {}), ("Bello", F),
                                      (". Bello ist braun und sehr lustig.", {})]),
                  P("Am liebsten spielt er mit seinem Ball.")])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert _ok(erg) == {"fett": True, "rest": False}
    assert "Text verändert" in erg["pruefpunkte"][-1]["funde"][0]


def test_zusaetzliche_leerzeilen_sind_egal():
    a = _std("zentrieren")
    abgabe = Doc([P(""), P("Einladung", ausrichtung="center"), P(""), P(""),
                  P("Ich lade dich zu meiner Feier ein. Sie ist am Samstag um 15 Uhr.")])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert erg["bestanden"], erg


def test_schriftgroesse_falsch():
    a = _std("schriftgroesse")
    abgabe = Doc([P("Mein Lieblingsessen", fmt={"groesse": 18}), a["aufgabe"].bloecke[1]])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert not erg["bestanden"]
    assert "Schriftgröße 18" in erg["pruefpunkte"][0]["meldung"]
    assert "Schriftgröße 20" in erg["pruefpunkte"][0]["meldung"]


def test_farbe_aehnlicher_ton_zaehlt():
    a = _std("farbe")
    abgabe = Doc([P("Die Ampel"), P([("Wenn die Ampel ", {}), ("rot", {"farbe": "C00000"}),
                                     (" ist, bleibe ich stehen. Wenn sie ", {}), ("grün", {"farbe": "92D050"}),
                                     (" ist, darf ich gehen.", {})])])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert erg["bestanden"], erg


def test_tippfehler_korrigiert():
    a = _std("fehler")
    erg, pp = _pruefe(a["aufgabe"], a["loesung"], a["loesung"])
    assert erg["bestanden"]
    halb = Doc([P("Schwimmen"), P("Ich gehe gerne schwimmen."), P("Im Sommer ist das Waser im See warm.")])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], halb)
    assert [p["ok"] for p in erg["pruefpunkte"]] == [True, False, True]
    assert erg["punkte"] == 67


# ------------------------------------------------------------------ Formatvorlagen und Listen

def test_ueberschrift_nur_von_hand_formatiert_reicht_nicht():
    a = _std("ueberschriften")
    abgabe = Doc([P("Mein Hobby", fmt={"fett": True, "groesse": 20}), P(std.HOBBY),
                  P("Warum ich es mag", stil="berschrift2"), P(std.WARUM)])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    ok = [p["ok"] for p in erg["pruefpunkte"]]
    assert ok[0] is False and ok[1] is True
    assert "Überschrift 1" in erg["pruefpunkte"][0]["meldung"]


def test_liste_mit_anderer_word_nummerierung():
    """Word legt eigene Listen-Definitionen an (andere numId) – muss trotzdem passen."""
    a = _std("aufzaehlung")

    def andere_liste(d):
        d = _ersetze(d, "word/numbering.xml", '<w:num w:numId="1">', '<w:num w:numId="7">')
        return _ersetze(d, "word/document.xml", 'w:numId w:val="1"', 'w:numId w:val="7"')
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], a["loesung"], nach=andere_liste)
    assert erg["bestanden"], erg


def test_nummerierung_statt_aufzaehlung():
    a = _std("aufzaehlung")
    abgabe = Doc([P("Einkaufsliste")] + [P(x, liste="zahlen") for x in std.EINKAUF])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert not erg["bestanden"]
    assert "Nummerierung" in erg["pruefpunkte"][0]["meldung"]


def test_liste_nur_teilweise():
    a = _std("aufzaehlung")
    abgabe = Doc([P("Einkaufsliste")] + [P(x, liste="punkte") for x in std.EINKAUF[:2]]
                 + [P(x) for x in std.EINKAUF[2:]])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], abgabe)
    assert "noch nicht bei allen" in erg["pruefpunkte"][0]["meldung"]


# ------------------------------------------------------------------ Seite, Kopf/Fuß, Tabelle

def test_querformat_mit_gedrehten_raendern():
    a = _std("querformat")
    gedreht = Doc(a["loesung"].bloecke, quer=True, raender=(1134, 1134, 1134, 1134))
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], gedreht)
    assert erg["bestanden"]
    nur_quer = Doc(a["loesung"].bloecke, quer=True)
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], nur_quer)
    assert _ok(erg)["ausrichtung_seite"] and not _ok(erg)["seitenraender"]


def test_seitenzahl_wie_word_sie_einfuegt():
    """Word setzt Seitenzahlen in ein Inhaltssteuerelement mit komplexem Feld."""
    a = _std("kopf-fuss")

    def word_seitenzahl(d):
        return _ersetze(d, "word/footer1.xml", '<w:p><w:pPr>',
                        '<w:sdt><w:sdtPr><w:docPartObj><w:docPartGallery w:val="Page Numbers (Bottom of Page)"/>'
                        '</w:docPartObj></w:sdtPr><w:sdtContent><w:p><w:pPr>').replace(b"", b"")

    def fertig(d):
        d = word_seitenzahl(d)
        return _ersetze(d, "word/footer1.xml", "</w:p></w:ftr>", "</w:p></w:sdtContent></w:sdt></w:ftr>")
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], a["loesung"], nach=fertig)
    assert erg["bestanden"], erg
    ohne = Doc(a["loesung"].bloecke, kopf="Word-Kurs")
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], ohne)
    assert _ok(erg) == {"kopfzeile": True, "seitenzahl": False, "rest": True}


def test_tabelle():
    a = _std("tabelle")
    falsch = Doc([P("Mein Stundenplan"), Tabelle([["Montag", "Dienstag"], ["", ""]])])
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], falsch)
    assert "2 Spalten" in [p for p in erg["pruefpunkte"] if p["eigenschaft"] == "tabelle"][0]["meldung"]
    assert not erg["bestanden"]


# ------------------------------------------------------------------ Sonderfälle

def test_falsche_datei_wird_erkannt():
    a, b = _std("fett"), _std("tabelle")
    erg, _ = _pruefe(a["aufgabe"], a["loesung"], b["loesung"])
    assert erg["hinweis"] == "falsche_datei"


def test_keine_word_datei():
    with pytest.raises(DocxFehler):
        lade(b"das ist kein zip")


def test_echte_word_dateien_aus_dem_projekt():
    """Mit Word 365 gespeicherte Dateien (Ordner Struktur aus dem Projekt)."""
    ordner = os.path.join(HIER, "word_dateien")
    vorgabe = lade(os.path.join(ordner, "Vorgabe.docx"))
    abgabe = lade(os.path.join(ordner, "Abgabe.docx"))
    pp = ableiten(abgabe, vorgabe)
    assert [p["eigenschaft"] for p in pp] == ["text", "rest"]
    assert pp[0]["beschreibung"] == "Schreib „.“ direkt hinter „Matthias“."
    assert pruefen(pp, vorgabe, vorgabe, abgabe)["bestanden"]
    assert pruefen(pp, vorgabe, abgabe, abgabe)["hinweis"] == "unveraendert"
    absatz = vorgabe.absaetze[0]
    assert vorgabe.fmt(absatz, 0)["schriftart"] == "Aptos"     # Design-Schrift aufgelöst
    assert vorgabe.fmt(absatz, 0)["groesse"] == 12.0


def test_abgeschalteter_pruefpunkt_wird_nicht_gewertet():
    a = _std("fett-kursiv")
    A, L = lade(baue(a["aufgabe"])), lade(baue(a["loesung"]))
    pp = ableiten(A, L)
    pp[1]["aktiv"] = False          # kursiv nicht prüfen
    nur_fett = Doc([P("Pizza backen"), P([("Für eine ", {}), ("Pizza", F), (" brauche ich Teig, Tomaten, Käse und Salami.", {})])])
    erg = pruefen(pp, L, lade(baue(nur_fett)), A)
    assert erg["bestanden"], erg
