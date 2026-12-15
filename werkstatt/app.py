"""Word-Werkstatt – die Webanwendung.

Lernende:  Name antippen → Bild-Code → Aufgabe holen → in Word bearbeiten →
           Datei abgeben → sofort Rückmeldung.
Trainer:   Lernende anlegen, Fortschritt ansehen, Aufgaben hochladen/prüfen.
"""
from __future__ import annotations

import csv
import io
import json
import os
import random
import secrets
import time
from datetime import datetime
from functools import wraps
from urllib.parse import quote

from flask import (Flask, Response, abort, flash, g, jsonify, redirect, render_template, request,
                   send_file, session, url_for)

from . import hilfen
from .aufgaben import Katalog
from .docx_model import DocxFehler, lade
from .lernstand import AVATARE, CODE_BILDER, CODE_NAMEN, Lernstand
from .vergleich import pruefen
from .vorschau import als_html

BASIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LERNENDE_ABMELDEN_NACH = 45 * 60      # Sekunden ohne Aktivität
TRAINER_ABMELDEN_NACH = 3 * 60 * 60
MAX_DATEI = 20 * 1024 * 1024


def create_app(daten_ordner: str | None = None) -> Flask:
    daten = os.path.abspath(daten_ordner or os.environ.get("WORDWERKSTATT_DATEN") or os.path.join(BASIS, "daten"))
    os.makedirs(daten, exist_ok=True)

    app = Flask(__name__, template_folder=os.path.join(BASIS, "templates"),
                static_folder=os.path.join(BASIS, "static"))
    app.config["MAX_CONTENT_LENGTH"] = MAX_DATEI
    app.config["DATEN"] = daten
    stand = Lernstand(os.path.join(daten, "lernstand.db"))
    katalog = Katalog(os.path.join(BASIS, "standardaufgaben"), os.path.join(daten, "aufgaben"),
                      stand.aufgabe_einstellungen)
    app.secret_key = stand.geheimnis()
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
    app.extensions["lernstand"] = stand
    app.extensions["katalog"] = katalog
    abgaben_ordner = os.path.join(daten, "abgaben")

    # ------------------------------------------------------------------ Hilfsfunktionen
    def csrf_token():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        return session["csrf"]

    @app.context_processor
    def vorlagen_helfer():
        return {"csrf_token": csrf_token, "KATEGORIEN": hilfen.KATEGORIEN, "CODE_BILDER": CODE_BILDER,
                "CODE_NAMEN": CODE_NAMEN, "AVATARE": AVATARE, "vorlage_name": hilfen.vorlage_name}

    @app.template_filter("datum")
    def datum(wert):
        if not wert:
            return ""
        try:
            return datetime.fromisoformat(wert).strftime("%d.%m.%Y %H:%M")
        except ValueError:
            return wert

    @app.template_filter("fromjson")
    def fromjson(text):
        return json.loads(text) if text else {}

    @app.template_filter("code_bilder")
    def code_bilder(code):
        if not code:
            return "–"
        return " ".join(CODE_BILDER[int(x)] for x in code.split("-"))

    @app.before_request
    def vorher():
        jetzt = time.time()
        if request.method == "POST":
            token = request.form.get("csrf") or request.headers.get("X-CSRF")
            if not token or token != session.get("csrf"):
                if request.accept_mimetypes.best == "application/json" or request.headers.get("X-CSRF") is not None:
                    return jsonify({"fehler": "Die Seite war zu lange offen. Lade sie neu (F5)."}), 400
                flash("Die Seite war zu lange offen. Bitte nochmal versuchen.")
                return redirect(request.path)
        g.lernender = None
        lid = session.get("lernender")
        if lid:
            if jetzt - session.get("zuletzt", 0) > LERNENDE_ABMELDEN_NACH:
                session.pop("lernender", None)
            else:
                g.lernender = stand.lernender(lid)
                if g.lernender is None or not g.lernender["aktiv"]:
                    session.pop("lernender", None)
                    g.lernender = None
                else:
                    session["zuletzt"] = jetzt
        g.trainer = bool(session.get("trainer")) and jetzt - session.get("trainer_zeit", 0) < TRAINER_ABMELDEN_NACH
        if g.trainer:
            session["trainer_zeit"] = jetzt

    def lernend(f):
        @wraps(f)
        def innen(*a, **k):
            if g.lernender is None:
                return redirect(url_for("anmeldung"))
            return f(*a, **k)
        return innen

    def trainer(f):
        @wraps(f)
        def innen(*a, **k):
            if not g.trainer:
                return redirect(url_for("trainer_anmelden", weiter=request.path))
            return f(*a, **k)
        return innen

    def aufgabe_oder_404(aid, nur_aktiv=True):
        a = katalog.hole(aid)
        if a is None or (nur_aktiv and not a.aktiv):
            abort(404)
        return a

    def datei_aus_anfrage(feld="datei") -> bytes:
        f = request.files.get(feld)
        if f is None or not f.filename:
            raise DocxFehler("Du hast keine Datei ausgewählt.")
        name = f.filename.lower()
        if name.endswith(".doc"):
            raise DocxFehler("Das ist eine alte Word-Datei (.doc). Speichere sie in Word als „Word-Dokument (.docx)“.")
        if name.startswith("~$"):
            raise DocxFehler("Das ist eine versteckte Hilfsdatei von Word. Nimm die richtige Datei ohne „~$“ am Anfang.")
        daten = f.read()
        lade(daten)          # wirft DocxFehler mit verständlicher Meldung
        return daten

    def download(daten_oder_pfad, dateiname):
        kwargs = dict(as_attachment=True, download_name=dateiname,
                      mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        if isinstance(daten_oder_pfad, bytes):
            return send_file(io.BytesIO(daten_oder_pfad), **kwargs)
        return send_file(daten_oder_pfad, **kwargs)

    def sichere_dateiname(text):
        erlaubt = "".join(c for c in text if c.isalnum() or c in " -_äöüÄÖÜß")
        return erlaubt.strip() or "Aufgabe"

    # ------------------------------------------------------------------ Lernende
    @app.get("/")
    def anmeldung():
        if g.lernender is not None:
            return redirect(url_for("start"))
        return render_template("anmeldung.html", lernende=stand.lernende())

    @app.route("/anmelden/<int:lid>", methods=["GET", "POST"])
    def anmelden(lid):
        l = stand.lernender(lid)
        if l is None or not l["aktiv"]:
            return redirect(url_for("anmeldung"))
        if request.method == "POST" or not l["code"]:
            ok, meldung = stand.anmelden(lid, request.form.get("code"))
            if ok:
                session.clear()
                csrf_token()
                session["lernender"] = lid
                session["zuletzt"] = time.time()
                if request.form.get("code") is not None:
                    return jsonify({"weiter": url_for("start")})
                return redirect(url_for("start"))
            return jsonify({"fehler": meldung}), 403
        reihenfolge = list(range(len(CODE_BILDER)))
        return render_template("code.html", l=l, reihenfolge=reihenfolge)

    @app.get("/abmelden")
    def abmelden():
        session.pop("lernender", None)
        return redirect(url_for("anmeldung"))

    @app.get("/start")
    @lernend
    def start():
        aufgaben = katalog.aktive()
        st = stand.stand(g.lernender["id"], aufgaben)
        nach_stufe = {s: [a for a in aufgaben if a.stufe == s] for s in range(1, 6)}
        return render_template("start.html", st=st, nach_stufe=nach_stufe)

    @app.get("/aufgabe/<aid>")
    @lernend
    def aufgabe(aid):
        a = aufgabe_oder_404(aid)
        aufgaben = katalog.aktive()
        st = stand.stand(g.lernender["id"], aufgaben)
        if a.stufe > st["frei"]:
            flash("Diese Aufgabe ist noch gesperrt. Mach zuerst die Aufgaben der Stufe davor.")
            return redirect(url_for("start"))
        _, L = katalog.dokumente(a)
        todo = []
        for p in a.aktive_pruefpunkte:
            h = hilfen.hilfe(p["eigenschaft"])
            todo.append({"id": p["id"], "text": p["beschreibung"], "rest": p["eigenschaft"] == "rest",
                         "wo": h["wo"], "schritte": h["schritte"], "kuerzel": h["kuerzel"]})
        letzter = None
        for v in reversed(stand.versuche(g.lernender["id"])):
            if v["aufgabe_id"] == aid:
                letzter = v
                break
        return render_template("aufgabe.html", a=a, todo=todo, vorschau=als_html(L),
                               hilfe_stufe=stand.hilfe_stufe(g.lernender["id"], aid),
                               st=st["aufgaben"][a.id], letzter=letzter)

    @app.get("/aufgabe/<aid>/datei")
    @lernend
    def aufgabe_datei(aid):
        a = aufgabe_oder_404(aid)
        name = f"{sichere_dateiname(a.titel)} - {sichere_dateiname(g.lernender['name'])}.docx"
        return download(a.aufgabe_pfad, name)

    @app.post("/aufgabe/<aid>/hilfe")
    @lernend
    def hilfe_nutzen(aid):
        aufgabe_oder_404(aid)
        stufe = max(1, min(3, int(request.form.get("stufe", 1))))
        stand.hilfe_merken(g.lernender["id"], aid, stufe)
        return jsonify({"ok": True})

    @app.post("/aufgabe/<aid>/abgeben")
    @lernend
    def abgeben(aid):
        a = aufgabe_oder_404(aid)
        try:
            daten = datei_aus_anfrage()
            abgabe = lade(daten)
        except DocxFehler as e:
            return jsonify({"fehler": str(e)}), 400
        A, L = katalog.dokumente(a)
        ergebnis = pruefen(a.pruefpunkte, L, abgabe, A)
        if ergebnis["hinweis"] == "unveraendert":
            return jsonify({"fehler": "In dieser Datei hat sich noch nichts verändert. "
                                      "Hast du in Word gespeichert? (Strg + S) Dann gib die Datei nochmal ab."}), 400
        if ergebnis["hinweis"] == "falsche_datei":
            return jsonify({"fehler": "Diese Datei passt nicht zu dieser Aufgabe. Hast du die richtige Datei genommen?"}), 400
        if ergebnis["hinweis"] == "leer":
            return jsonify({"fehler": "Die Datei ist leer. Hast du die richtige Datei genommen?"}), 400
        lid = g.lernender["id"]
        ordner = os.path.join(abgaben_ordner, str(lid), a.id)
        os.makedirs(ordner, exist_ok=True)
        pfad = os.path.join(ordner, datetime.now().strftime("%Y%m%d-%H%M%S") + ".docx")
        with open(pfad, "wb") as f:
            f.write(daten)
        vid = stand.versuch_speichern(lid, a.id, ergebnis, os.path.relpath(pfad, daten_ordner_abs()))
        return jsonify({"weiter": url_for("ergebnis", vid=vid)})

    def daten_ordner_abs():
        return app.config["DATEN"]

    @app.get("/ergebnis/<int:vid>")
    @lernend
    def ergebnis(vid):
        v = stand.versuch(vid)
        if v is None or v["lernender_id"] != g.lernender["id"]:
            abort(404)
        a = katalog.hole(v["aufgabe_id"])
        erg = json.loads(v["ergebnis"])
        vorschau = None
        if v["datei"]:
            try:
                vorschau = als_html(lade(os.path.join(daten_ordner_abs(), v["datei"])), erg.get("markierungen"))
            except (OSError, DocxFehler):
                vorschau = None
        aufgaben = katalog.aktive()
        st = stand.stand(g.lernender["id"], aufgaben)
        for p in erg["pruefpunkte"]:
            h = hilfen.hilfe(p["eigenschaft"])
            p["wo"], p["kuerzel"] = h["wo"], h["kuerzel"]
        spruch = random.choice(hilfen.LOB if erg["bestanden"] else hilfen.FAST if erg["punkte"] >= 50 else hilfen.NOCH)
        return render_template("ergebnis.html", v=v, a=a, erg=erg, vorschau=vorschau, st=st,
                               sterne=st["aufgaben"].get(v["aufgabe_id"], {}).get("sterne", 0), spruch=spruch)

    # ------------------------------------------------------------------ Trainer
    @app.route("/trainer/anmelden", methods=["GET", "POST"])
    def trainer_anmelden():
        erstes_mal = not stand.trainer_passwort_gesetzt()
        if request.method == "POST":
            pw = request.form.get("passwort", "")
            if erstes_mal:
                if len(pw) < 6:
                    flash("Das Passwort braucht mindestens 6 Zeichen.")
                    return redirect(request.url)
                if pw != request.form.get("passwort2"):
                    flash("Die beiden Passwörter sind nicht gleich.")
                    return redirect(request.url)
                stand.trainer_passwort_setzen(pw)
            elif not stand.trainer_passwort_pruefen(pw):
                time.sleep(1)
                flash("Falsches Passwort.")
                return redirect(request.url)
            session["trainer"] = True
            session["trainer_zeit"] = time.time()
            weiter = request.args.get("weiter", "")
            return redirect(weiter if weiter.startswith("/trainer") else url_for("trainer_uebersicht"))
        return render_template("trainer/anmelden.html", erstes_mal=erstes_mal)

    @app.get("/trainer/abmelden")
    def trainer_abmelden():
        session.pop("trainer", None)
        return redirect(url_for("anmeldung"))

    @app.get("/trainer")
    @app.get("/trainer/")
    @trainer
    def trainer_start():
        return redirect(url_for("trainer_uebersicht"))

    @app.get("/trainer/uebersicht")
    @trainer
    def trainer_uebersicht():
        aufgaben = katalog.aktive()
        zeilen = []
        for l in stand.lernende():
            zeilen.append((l, stand.stand(l["id"], aufgaben)))
        return render_template("trainer/uebersicht.html", aufgaben=aufgaben, zeilen=zeilen)

    @app.get("/trainer/lernende")
    @trainer
    def trainer_lernende():
        return render_template("trainer/lernende.html", lernende=stand.lernende(nur_aktive=False),
                               neuer_code=stand.zufallscode(), avatar=random.choice(AVATARE))

    @app.post("/trainer/lernende/neu")
    @trainer
    def trainer_lernende_neu():
        name = request.form.get("name", "").strip()
        if not name:
            flash("Bitte einen Namen eingeben.")
            return redirect(url_for("trainer_lernende"))
        code = None if request.form.get("ohne_code") else "-".join(request.form.get(f"c{i}", "0") for i in range(3))
        lid = stand.anlegen(name, request.form.get("bild", "⭐"), code)
        flash(f"„{name}“ ist angelegt.")
        return redirect(url_for("trainer_lernender", lid=lid))

    @app.get("/trainer/lernende/<int:lid>")
    @trainer
    def trainer_lernender(lid):
        l = stand.lernender(lid)
        if l is None:
            abort(404)
        aufgaben = katalog.alle()
        namen = {a.id: a.titel for a in aufgaben}
        versuche = [dict(v) | {"erg": json.loads(v["ergebnis"])} for v in reversed(stand.versuche(lid))]
        return render_template("trainer/lernender.html", l=l, st=stand.stand(lid, katalog.aktive()),
                               aufgaben=katalog.aktive(), versuche=versuche, namen=namen,
                               neuer_code=stand.zufallscode())

    @app.post("/trainer/lernende/<int:lid>/bearbeiten")
    @trainer
    def trainer_lernender_bearbeiten(lid):
        aktion = request.form.get("aktion")
        if aktion == "daten":
            stand.bearbeiten(lid, request.form.get("name", "?"), request.form.get("bild", "⭐"))
            flash("Gespeichert.")
        elif aktion == "code":
            code = None if request.form.get("ohne_code") else "-".join(request.form.get(f"c{i}", "0") for i in range(3))
            stand.code_setzen(lid, code)
            flash("Der Bild-Code ist geändert.")
        elif aktion == "stufe":
            s = request.form.get("stufe")
            stand.stufe_setzen(lid, int(s) if s and s != "0" else None)
            flash("Die Stufe ist gespeichert.")
        elif aktion == "aktiv":
            stand.aktiv_setzen(lid, request.form.get("aktiv") == "1")
            flash("Gespeichert.")
        elif aktion == "loeschen":
            if request.form.get("bestaetigung", "").strip().lower() != "löschen":
                flash("Zum Löschen bitte das Wort „löschen“ eintippen.")
                return redirect(url_for("trainer_lernender", lid=lid))
            for pfad in stand.loeschen(lid):
                try:
                    os.remove(os.path.join(daten_ordner_abs(), pfad))
                except OSError:
                    pass
            flash("Gelöscht – mit allen Abgaben.")
            return redirect(url_for("trainer_lernende"))
        return redirect(url_for("trainer_lernender", lid=lid))

    @app.get("/trainer/versuch/<int:vid>")
    @trainer
    def trainer_versuch(vid):
        v = stand.versuch(vid)
        if v is None:
            abort(404)
        erg = json.loads(v["ergebnis"])
        vorschau = None
        if v["datei"]:
            try:
                vorschau = als_html(lade(os.path.join(daten_ordner_abs(), v["datei"])), erg.get("markierungen"))
            except (OSError, DocxFehler):
                pass
        return render_template("trainer/versuch.html", v=v, erg=erg, vorschau=vorschau,
                               l=stand.lernender(v["lernender_id"]), a=katalog.hole(v["aufgabe_id"]))

    @app.get("/trainer/versuch/<int:vid>/datei")
    @trainer
    def trainer_versuch_datei(vid):
        v = stand.versuch(vid)
        if v is None or not v["datei"]:
            abort(404)
        l = stand.lernender(v["lernender_id"])
        return download(os.path.join(daten_ordner_abs(), v["datei"]),
                        f"{sichere_dateiname(l['name'] if l else 'Abgabe')} - {v['aufgabe_id']} - {v['id']}.docx")

    @app.get("/trainer/aufgaben")
    @trainer
    def trainer_aufgaben():
        return render_template("trainer/aufgaben.html", aufgaben=katalog.alle(neu_laden=True))

    @app.route("/trainer/aufgaben/neu", methods=["GET", "POST"])
    @trainer
    def trainer_aufgabe_neu():
        if request.method == "POST":
            titel = request.form.get("titel", "").strip()
            if not titel:
                flash("Bitte einen Titel eingeben.")
                return redirect(request.url)
            try:
                a_daten = datei_aus_anfrage("aufgabe")
                l_daten = datei_aus_anfrage("loesung")
            except DocxFehler as e:
                flash(str(e))
                return redirect(request.url)
            s = request.form.get("stufe")
            aid = katalog.anlegen(titel, a_daten, l_daten, int(s) if s and s != "0" else None,
                                  request.form.get("anleitung", "").strip())
            flash("Die Aufgabe ist angelegt. Prüf unten, ob die Liste „Das ist zu tun“ stimmt.")
            return redirect(url_for("trainer_aufgabe", aid=aid))
        return render_template("trainer/aufgabe_neu.html")

    @app.route("/trainer/aufgaben/<aid>", methods=["GET", "POST"])
    @trainer
    def trainer_aufgabe(aid):
        a = aufgabe_oder_404(aid, nur_aktiv=False)
        if request.method == "POST":
            aktion = request.form.get("aktion")
            e = stand.aufgabe_einstellungen(aid)
            if aktion == "einstellungen":
                e["titel"] = request.form.get("titel", "").strip() or None
                s = request.form.get("stufe")
                e["stufe"] = int(s) if s and s != "0" else None
                e["anleitung"] = request.form.get("anleitung", "")
                e["aktiv"] = request.form.get("aktiv") == "1"
                e["aus"] = [p["id"] for p in a.pruefpunkte if not request.form.get("pp_" + p["id"])]
                stand.aufgabe_einstellungen_setzen(aid, e)
                flash("Gespeichert.")
            elif aktion in ("aufgabe", "loesung") and not a.standard:
                try:
                    katalog.datei_ersetzen(a, aktion, datei_aus_anfrage("datei"))
                    e.pop("aus", None)      # Prüfpunkte haben sich geändert
                    stand.aufgabe_einstellungen_setzen(aid, e)
                    flash("Die Datei ist ersetzt. Die Prüfpunkte wurden neu berechnet.")
                except DocxFehler as ex:
                    flash(str(ex))
            elif aktion == "loeschen":
                try:
                    katalog.loeschen(a, os.path.join(daten_ordner_abs(), "papierkorb"))
                    flash("Die Aufgabe ist gelöscht (sie liegt im Ordner „papierkorb“).")
                    return redirect(url_for("trainer_aufgaben"))
                except ValueError as ex:
                    flash(str(ex))
            katalog.ungueltig()
            return redirect(url_for("trainer_aufgabe", aid=aid))
        A, L = (None, None)
        if not a.fehler:
            A, L = katalog.dokumente(a)
        test = session.pop("test_ergebnis", None)
        return render_template("trainer/aufgabe.html", a=a, e=stand.aufgabe_einstellungen(aid),
                               vorschau_a=als_html(A) if A else None, vorschau_l=als_html(L) if L else None,
                               test=test)

    @app.post("/trainer/aufgaben/<aid>/testen")
    @trainer
    def trainer_aufgabe_testen(aid):
        a = aufgabe_oder_404(aid, nur_aktiv=False)
        try:
            daten = datei_aus_anfrage("datei")
        except DocxFehler as e:
            flash(str(e))
            return redirect(url_for("trainer_aufgabe", aid=aid))
        A, L = katalog.dokumente(a)
        erg = pruefen(a.pruefpunkte, L, lade(daten), A)
        session["test_ergebnis"] = {k: erg[k] for k in ("hinweis", "punkte", "bestanden", "pruefpunkte")}
        return redirect(url_for("trainer_aufgabe", aid=aid) + "#test")

    @app.get("/trainer/aufgaben/<aid>/<welche>.docx")
    @trainer
    def trainer_aufgabe_datei(aid, welche):
        a = aufgabe_oder_404(aid, nur_aktiv=False)
        if welche not in ("Aufgabe", "Loesung"):
            abort(404)
        return download(a.aufgabe_pfad if welche == "Aufgabe" else a.loesung_pfad,
                        f"{sichere_dateiname(a.titel)} - {welche}.docx")

    @app.get("/trainer/export.csv")
    @trainer
    def trainer_export():
        aufgaben = katalog.alle()
        namen = {a.id: a.titel for a in aufgaben}
        stufen = {a.id: a.stufe for a in aufgaben}
        lernende = {l["id"]: l["name"] for l in stand.lernende(nur_aktive=False)}
        hilfe_text = {0: "keine", 1: "Vorschau", 2: "Wo in Word", 3: "Schritt für Schritt"}
        puffer = io.StringIO()
        w = csv.writer(puffer, delimiter=";")
        w.writerow(["Name", "Aufgabe", "Stufe", "Zeitpunkt", "Punkte (%)", "Bestanden", "Hilfe genutzt", "Offene Punkte"])
        for v in stand.versuche():
            erg = json.loads(v["ergebnis"])
            offen = " | ".join(p["beschreibung"] for p in erg.get("pruefpunkte", []) if not p["ok"])
            w.writerow([lernende.get(v["lernender_id"], "?"), namen.get(v["aufgabe_id"], v["aufgabe_id"]),
                        stufen.get(v["aufgabe_id"], ""), datum(v["zeit"]), v["punkte"],
                        "ja" if v["bestanden"] else "nein", hilfe_text.get(v["hilfe"], v["hilfe"]), offen])
        daten = "﻿" + puffer.getvalue()       # BOM, damit Excel die Umlaute richtig zeigt
        return Response(daten, mimetype="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote('Word-Werkstatt Fortschritt.csv')}"})

    @app.route("/trainer/einstellungen", methods=["GET", "POST"])
    @trainer
    def trainer_einstellungen():
        if request.method == "POST":
            if not stand.trainer_passwort_pruefen(request.form.get("alt", "")):
                flash("Das alte Passwort stimmt nicht.")
            elif len(request.form.get("neu", "")) < 6:
                flash("Das neue Passwort braucht mindestens 6 Zeichen.")
            elif request.form.get("neu") != request.form.get("neu2"):
                flash("Die beiden neuen Passwörter sind nicht gleich.")
            else:
                stand.trainer_passwort_setzen(request.form["neu"])
                flash("Das Passwort ist geändert.")
            return redirect(url_for("trainer_einstellungen"))
        return render_template("trainer/einstellungen.html", daten=daten_ordner_abs())

    @app.errorhandler(413)
    def zu_gross(_):
        return jsonify({"fehler": "Die Datei ist zu groß (mehr als 20 MB)."}), 413

    @app.errorhandler(404)
    def nicht_gefunden(_):
        return render_template("fehler.html", text="Diese Seite gibt es nicht."), 404

    return app
