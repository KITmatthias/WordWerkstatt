"""Durchlauf der Webanwendung: Trainer legt an, Lernende melden sich an und geben ab."""
import io
import re

import pytest

from werkstatt.app import create_app
from werkstatt.docx_bauer import Doc, P, baue
from werkstatt import standardaufgaben as std


@pytest.fixture()
def app(tmp_path):
    a = create_app(str(tmp_path / "daten"))
    a.config["TESTING"] = True
    return a


def _csrf(client, url="/"):
    html = client.get(url).get_data(as_text=True)
    return re.search(r'name="csrf" content="([0-9a-f]+)"', html).group(1)


def _trainer(client):
    t = _csrf(client, "/trainer/anmelden")
    r = client.post("/trainer/anmelden", data={"csrf": t, "passwort": "geheim123", "passwort2": "geheim123"})
    assert r.status_code == 302
    return t


def _lernende_anlegen(client, t, name="Lena", code=("1", "4", "7")):
    r = client.post("/trainer/lernende/neu", data={"csrf": t, "name": name, "bild": "🦊",
                                                     "c0": code[0], "c1": code[1], "c2": code[2]})
    assert r.status_code == 302
    return int(r.headers["Location"].rstrip("/").split("/")[-1])


def test_ganzer_ablauf(app):
    c = app.test_client()
    t = _trainer(c)
    assert "Fortschritt" in c.get("/trainer/uebersicht").get_data(as_text=True)
    lid = _lernende_anlegen(c, t)
    assert "🐱 🍌 ☀️" in c.get(f"/trainer/lernende/{lid}").get_data(as_text=True)
    c.get("/trainer/abmelden")

    # Anmeldung mit falschem und richtigem Code
    assert "Lena" in c.get("/").get_data(as_text=True)
    t = _csrf(c, f"/anmelden/{lid}")
    r = c.post(f"/anmelden/{lid}", data={"csrf": t, "code": "1-4-8"}, headers={"X-CSRF": t})
    assert r.status_code == 403 and "nicht der richtige Code" in r.get_json()["fehler"]
    r = c.post(f"/anmelden/{lid}", data={"csrf": t, "code": "1-4-7"}, headers={"X-CSRF": t})
    assert r.get_json()["weiter"] == "/start"

    start = c.get("/start").get_data(as_text=True)
    assert "Ein Wort fett machen" in start and "Los geht" in start
    assert "🔒 Stufe 2" in start           # Stufe 2 noch gesperrt
    assert c.get("/aufgabe/std-06-schriftart").status_code == 302

    seite = c.get("/aufgabe/std-01-fett").get_data(as_text=True)
    assert "Mach „Bello“ in „Er heißt Bello.“ fett." in seite
    t = re.search(r'name="csrf" content="([0-9a-f]+)"', seite).group(1)

    datei = c.get("/aufgabe/std-01-fett/datei")
    assert datei.status_code == 200 and datei.data[:2] == b"PK"
    assert "Lena" in datei.headers["Content-Disposition"]

    # unveränderte Datei abgeben
    r = c.post("/aufgabe/std-01-fett/abgeben", data={"csrf": t, "datei": (io.BytesIO(datei.data), "x.docx")},
               headers={"X-CSRF": t}, content_type="multipart/form-data")
    assert r.status_code == 400 and "noch nichts verändert" in r.get_json()["fehler"]

    # keine Word-Datei
    r = c.post("/aufgabe/std-01-fett/abgeben", data={"csrf": t, "datei": (io.BytesIO(b"hallo"), "x.docx")},
               headers={"X-CSRF": t}, content_type="multipart/form-data")
    assert r.status_code == 400 and "keine Word-Datei" in r.get_json()["fehler"]

    # halb richtig: ganzer Satz fett
    a = next(x for x in std.AUFGABEN if x["id"] == "std-01-fett")
    falsch = baue(Doc([P("Mein Hund"), P(std.HUND, fmt={"fett": True}), P("Am liebsten spielt er mit seinem Ball.")]))
    r = c.post("/aufgabe/std-01-fett/abgeben", data={"csrf": t, "datei": (io.BytesIO(falsch), "x.docx")},
               headers={"X-CSRF": t}, content_type="multipart/form-data")
    weiter = r.get_json()["weiter"]
    erg = c.get(weiter).get_data(as_text=True)
    assert "1 von 2" in erg and "soll aber nicht fett sein" in erg and 'class="markiert"' in erg

    # Hilfe nutzen, dann richtig abgeben
    c.post("/aufgabe/std-01-fett/hilfe", data={"csrf": t, "stufe": "2"}, headers={"X-CSRF": t})
    r = c.post("/aufgabe/std-01-fett/abgeben", data={"csrf": t, "datei": (io.BytesIO(baue(a["loesung"])), "x.docx")},
               headers={"X-CSRF": t}, content_type="multipart/form-data")
    erg = c.get(r.get_json()["weiter"]).get_data(as_text=True)
    assert "data-konfetti" in erg and "Nächste Aufgabe" in erg

    start = c.get("/start").get_data(as_text=True)
    assert "1</strong> Aufgaben geschafft" in start

    # Stufe 2 wird nach 3 geschafften Aufgaben frei
    for aid in ("std-02-kursiv", "std-03-unterstreichen"):
        a = next(x for x in std.AUFGABEN if x["id"] == aid)
        r = c.post(f"/aufgabe/{aid}/abgeben", data={"csrf": t, "datei": (io.BytesIO(baue(a["loesung"])), "x.docx")},
                   headers={"X-CSRF": t}, content_type="multipart/form-data")
        assert "weiter" in r.get_json()
    start = c.get("/start").get_data(as_text=True)
    assert "🔒 Stufe 2" not in start and "🔒 Stufe 3" in start
    assert c.get("/aufgabe/std-06-schriftart").status_code == 200

    # Trainer sieht den Fortschritt
    c.get("/abmelden")
    t = _csrf(c, "/trainer/anmelden")
    c.post("/trainer/anmelden", data={"csrf": t, "passwort": "geheim123"})
    uebersicht = c.get("/trainer/uebersicht").get_data(as_text=True)
    assert "✅" in uebersicht and "Lena" in uebersicht
    detail = c.get(f"/trainer/lernende/{lid}").get_data(as_text=True)
    assert "Wo in Word" in detail and "geschafft" in detail
    vid = int(re.search(r"/trainer/versuch/(\d+)", detail).group(1))
    assert c.get(f"/trainer/versuch/{vid}").status_code == 200
    assert c.get(f"/trainer/versuch/{vid}/datei").data[:2] == b"PK"
    csv = c.get("/trainer/export.csv").get_data(as_text=True)
    assert csv.startswith("﻿Name;Aufgabe") and "Ein Wort fett machen" in csv


def test_trainer_laedt_eigene_aufgabe_hoch(app):
    c = app.test_client()
    t = _trainer(c)
    aufg = baue(Doc([P("Mein Brief"), P("Hallo Max, wie geht es dir?")]))
    loes = baue(Doc([P("Mein Brief", ausrichtung="center", fmt={"fett": True}), P("Hallo Max, wie geht es dir?")]))
    r = c.post("/trainer/aufgaben/neu", data={"csrf": t, "titel": "Brief an Max", "stufe": "0", "anleitung": "Los!",
                                               "aufgabe": (io.BytesIO(aufg), "Aufgabe.docx"),
                                               "loesung": (io.BytesIO(loes), "Lösung.docx")},
               content_type="multipart/form-data")
    assert r.status_code == 302
    seite = c.get(r.headers["Location"]).get_data(as_text=True)
    assert "Richte „Mein Brief“ zentriert aus." in seite and "Mach „Mein Brief“ fett." in seite

    # Testen ohne Speichern
    r = c.post("/trainer/aufgaben/brief-an-max/testen", data={"csrf": t, "datei": (io.BytesIO(loes), "l.docx")},
               content_type="multipart/form-data")
    seite = c.get(r.headers["Location"].split("#")[0]).get_data(as_text=True)
    assert "100 %" in seite

    # einen Prüfpunkt abschalten und Stufe setzen
    a = app.extensions["katalog"].hole("brief-an-max")
    daten = {"csrf": t, "aktion": "einstellungen", "titel": "Brief an Max", "stufe": "1", "anleitung": "", "aktiv": "1"}
    for p in a.pruefpunkte:
        if p["eigenschaft"] != "fett":
            daten["pp_" + p["id"]] = "1"
    c.post("/trainer/aufgaben/brief-an-max", data=daten)
    a = app.extensions["katalog"].hole("brief-an-max")
    assert a.stufe == 1 and [p["eigenschaft"] for p in a.aktive_pruefpunkte] == ["ausrichtung", "rest"]
    assert "Brief an Max" in c.get("/trainer/aufgaben").get_data(as_text=True)


def test_csrf_schutz(app):
    c = app.test_client()
    r = c.post("/trainer/anmelden", data={"passwort": "x"})
    assert r.status_code == 302 and "/trainer/anmelden" in r.headers["Location"]


def test_ohne_code_direkt_anmelden(app):
    c = app.test_client()
    t = _trainer(c)
    r = c.post("/trainer/lernende/neu", data={"csrf": t, "name": "Tom", "bild": "🐼", "ohne_code": "1"})
    lid = int(r.headers["Location"].split("/")[-1])
    c.get("/trainer/abmelden")
    r = c.get(f"/anmelden/{lid}")
    assert r.status_code == 302 and r.headers["Location"].endswith("/start")


def test_alle_seiten_rendern(app):
    """Jede Standardaufgabe öffnet sich ohne Fehler (Lernende mit allen Stufen frei)."""
    c = app.test_client()
    t = _trainer(c)
    lid = _lernende_anlegen(c, t)
    c.post(f"/trainer/lernende/{lid}/bearbeiten", data={"csrf": t, "aktion": "stufe", "stufe": "5"})
    for a in std.AUFGABEN:
        assert c.get(f"/trainer/aufgaben/{a['id']}").status_code == 200
    c.get("/trainer/abmelden")
    t = _csrf(c, f"/anmelden/{lid}")
    c.post(f"/anmelden/{lid}", data={"csrf": t, "code": "1-4-7"}, headers={"X-CSRF": t})
    for a in std.AUFGABEN:
        r = c.get(f"/aufgabe/{a['id']}")
        assert r.status_code == 200, a["id"]
