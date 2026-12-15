"""Lernende, Versuche, Hilfen und Fortschritt – gespeichert in einer SQLite-Datei.

Alles liegt zentral auf dem Rechner, auf dem die Word-Werkstatt läuft. Darum
geht beim Abmelden vom Gast-Konto nichts verloren.
"""
from __future__ import annotations

import hashlib
import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta

from . import hilfen

# Bild-Code: 9 Bilder, Lernende merken sich 3 davon in der richtigen Reihenfolge
CODE_BILDER = ["🐶", "🐱", "🐟", "🍎", "🍌", "🚗", "⚽", "☀️", "🌳"]
CODE_NAMEN = ["Hund", "Katze", "Fisch", "Apfel", "Banane", "Auto", "Ball", "Sonne", "Baum"]
AVATARE = ["🦊", "🐼", "🐸", "🦁", "🐯", "🐨", "🐵", "🐧", "🦄", "🐢", "🐙", "🦋",
           "🚀", "🎸", "🌻", "🍕", "⭐", "🌈", "🐬", "🦉"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS lernende (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    bild TEXT NOT NULL DEFAULT '⭐',
    code TEXT,
    stufe_manuell INTEGER,
    aktiv INTEGER NOT NULL DEFAULT 1,
    angelegt TEXT NOT NULL,
    fehlversuche INTEGER NOT NULL DEFAULT 0,
    gesperrt_bis TEXT
);
CREATE TABLE IF NOT EXISTS versuche (
    id INTEGER PRIMARY KEY,
    lernender_id INTEGER NOT NULL REFERENCES lernende(id) ON DELETE CASCADE,
    aufgabe_id TEXT NOT NULL,
    zeit TEXT NOT NULL,
    punkte INTEGER NOT NULL,
    bestanden INTEGER NOT NULL,
    hilfe INTEGER NOT NULL DEFAULT 0,
    ergebnis TEXT NOT NULL,
    datei TEXT
);
CREATE INDEX IF NOT EXISTS versuche_lernender ON versuche(lernender_id, aufgabe_id);
CREATE TABLE IF NOT EXISTS hilfe_nutzung (
    lernender_id INTEGER NOT NULL REFERENCES lernende(id) ON DELETE CASCADE,
    aufgabe_id TEXT NOT NULL,
    stufe INTEGER NOT NULL,
    PRIMARY KEY (lernender_id, aufgabe_id)
);
CREATE TABLE IF NOT EXISTS aufgaben_einstellungen (
    aufgabe_id TEXT PRIMARY KEY,
    daten TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS einstellungen (
    schluessel TEXT PRIMARY KEY,
    wert TEXT
);
"""

SPERRE_NACH = 5            # falsche Bild-Codes hintereinander
SPERRE_MINUTEN = 1
FREISCHALTEN_AB = 3        # so viele bestandene Aufgaben einer Stufe schalten die nächste frei


def _jetzt() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _hash(code: str, salz: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", code.encode(), salz.encode(), 50_000).hex()


class Lernstand:
    def __init__(self, pfad: str):
        self.pfad = pfad
        os.makedirs(os.path.dirname(pfad) or ".", exist_ok=True)
        with self._db() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def _db(self):
        db = sqlite3.connect(self.pfad, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("PRAGMA journal_mode = WAL")
        try:
            yield db
            db.commit()
        finally:
            db.close()

    # ------------------------------------------------------------------ Einstellungen
    def einstellung(self, schluessel: str, standard=None):
        with self._db() as db:
            r = db.execute("SELECT wert FROM einstellungen WHERE schluessel=?", (schluessel,)).fetchone()
        return r["wert"] if r else standard

    def einstellung_setzen(self, schluessel: str, wert):
        with self._db() as db:
            db.execute("INSERT INTO einstellungen VALUES (?, ?) ON CONFLICT(schluessel) DO UPDATE SET wert=excluded.wert",
                       (schluessel, wert))

    def geheimnis(self) -> str:
        s = self.einstellung("secret_key")
        if not s:
            s = secrets.token_hex(32)
            self.einstellung_setzen("secret_key", s)
        return s

    def trainer_passwort_gesetzt(self) -> bool:
        return bool(self.einstellung("trainer_hash"))

    def trainer_passwort_setzen(self, passwort: str):
        salz = secrets.token_hex(8)
        self.einstellung_setzen("trainer_hash", f"{salz}${_hash(passwort, salz)}")

    def trainer_passwort_pruefen(self, passwort: str) -> bool:
        gespeichert = self.einstellung("trainer_hash") or ""
        if "$" not in gespeichert:
            return False
        salz, h = gespeichert.split("$", 1)
        return secrets.compare_digest(h, _hash(passwort, salz))

    # ------------------------------------------------------------------ Aufgaben-Einstellungen
    def aufgabe_einstellungen(self, aid: str) -> dict:
        with self._db() as db:
            r = db.execute("SELECT daten FROM aufgaben_einstellungen WHERE aufgabe_id=?", (aid,)).fetchone()
        return json.loads(r["daten"]) if r else {}

    def aufgabe_einstellungen_setzen(self, aid: str, daten: dict):
        with self._db() as db:
            db.execute("INSERT INTO aufgaben_einstellungen VALUES (?, ?) ON CONFLICT(aufgabe_id) "
                       "DO UPDATE SET daten=excluded.daten", (aid, json.dumps(daten, ensure_ascii=False)))

    # ------------------------------------------------------------------ Lernende
    def lernende(self, nur_aktive: bool = True) -> list[sqlite3.Row]:
        with self._db() as db:
            sql = "SELECT * FROM lernende" + (" WHERE aktiv=1" if nur_aktive else "") + " ORDER BY name COLLATE NOCASE"
            return db.execute(sql).fetchall()

    def lernender(self, lid: int):
        with self._db() as db:
            return db.execute("SELECT * FROM lernende WHERE id=?", (lid,)).fetchone()

    def anlegen(self, name: str, bild: str, code: str | None) -> int:
        with self._db() as db:
            cur = db.execute("INSERT INTO lernende (name, bild, angelegt) VALUES (?, ?, ?)",
                             (name.strip(), bild or "⭐", _jetzt()))
            lid = cur.lastrowid
        self.code_setzen(lid, code)
        return lid

    def bearbeiten(self, lid: int, name: str, bild: str):
        with self._db() as db:
            db.execute("UPDATE lernende SET name=?, bild=? WHERE id=?", (name.strip(), bild, lid))

    @staticmethod
    def zufallscode() -> str:
        return "-".join(str(secrets.randbelow(len(CODE_BILDER))) for _ in range(3))

    def code_setzen(self, lid: int, code: str | None):
        """code = "4-0-7" (Bild-Nummern) oder None (Anmeldung ohne Code).

        Der Bild-Code steht bewusst lesbar in der Datenbank, damit der Trainer ihn
        nachschauen und ausdrucken kann. Er schützt vor Verwechslungen am
        gemeinsamen PC, nicht vor gezielten Angriffen.
        """
        with self._db() as db:
            db.execute("UPDATE lernende SET code=?, fehlversuche=0, gesperrt_bis=NULL WHERE id=?",
                       (code or None, lid))

    def stufe_setzen(self, lid: int, stufe: int | None):
        with self._db() as db:
            db.execute("UPDATE lernende SET stufe_manuell=? WHERE id=?", (stufe, lid))

    def aktiv_setzen(self, lid: int, aktiv: bool):
        with self._db() as db:
            db.execute("UPDATE lernende SET aktiv=? WHERE id=?", (1 if aktiv else 0, lid))

    def loeschen(self, lid: int) -> list[str]:
        """Löscht Lernende samt Versuchen. Gibt die Pfade der Abgabe-Dateien zurück."""
        with self._db() as db:
            dateien = [r["datei"] for r in db.execute("SELECT datei FROM versuche WHERE lernender_id=?", (lid,)) if r["datei"]]
            db.execute("DELETE FROM lernende WHERE id=?", (lid,))
        return dateien

    def anmelden(self, lid: int, code: str | None) -> tuple[bool, str]:
        l = self.lernender(lid)
        if l is None or not l["aktiv"]:
            return False, "Diesen Namen gibt es nicht."
        if not l["code"]:
            return True, ""
        if l["gesperrt_bis"] and l["gesperrt_bis"] > _jetzt():
            return False, "Zu oft falsch. Warte eine Minute und versuch es dann nochmal."
        if code and secrets.compare_digest(code, l["code"]):
            with self._db() as db:
                db.execute("UPDATE lernende SET fehlversuche=0, gesperrt_bis=NULL WHERE id=?", (lid,))
            return True, ""
        fehl = l["fehlversuche"] + 1
        sperre = None
        if fehl >= SPERRE_NACH:
            sperre = (datetime.now() + timedelta(minutes=SPERRE_MINUTEN)).isoformat(timespec="seconds")
            fehl = 0
        with self._db() as db:
            db.execute("UPDATE lernende SET fehlversuche=?, gesperrt_bis=? WHERE id=?", (fehl, sperre, lid))
        return False, "Das war nicht der richtige Code. Versuch es nochmal."

    # ------------------------------------------------------------------ Hilfen und Versuche
    def hilfe_merken(self, lid: int, aid: str, stufe: int):
        with self._db() as db:
            db.execute("INSERT INTO hilfe_nutzung VALUES (?, ?, ?) ON CONFLICT(lernender_id, aufgabe_id) "
                       "DO UPDATE SET stufe=max(stufe, excluded.stufe)", (lid, aid, stufe))

    def hilfe_stufe(self, lid: int, aid: str) -> int:
        with self._db() as db:
            r = db.execute("SELECT stufe FROM hilfe_nutzung WHERE lernender_id=? AND aufgabe_id=?", (lid, aid)).fetchone()
        return r["stufe"] if r else 0

    def versuch_speichern(self, lid: int, aid: str, ergebnis: dict, datei: str | None) -> int:
        hilfe = self.hilfe_stufe(lid, aid)
        with self._db() as db:
            cur = db.execute("INSERT INTO versuche (lernender_id, aufgabe_id, zeit, punkte, bestanden, hilfe, ergebnis, datei) "
                             "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                             (lid, aid, _jetzt(), ergebnis["punkte"], 1 if ergebnis["bestanden"] else 0, hilfe,
                              json.dumps(ergebnis, ensure_ascii=False), datei))
            return cur.lastrowid

    def versuch(self, vid: int):
        with self._db() as db:
            return db.execute("SELECT * FROM versuche WHERE id=?", (vid,)).fetchone()

    def versuche(self, lid: int | None = None) -> list[sqlite3.Row]:
        with self._db() as db:
            if lid is None:
                return db.execute("SELECT * FROM versuche ORDER BY zeit").fetchall()
            return db.execute("SELECT * FROM versuche WHERE lernender_id=? ORDER BY zeit", (lid,)).fetchall()

    # ------------------------------------------------------------------ Auswertung
    def stand(self, lid: int, aufgaben: list) -> dict:
        """Fortschritt einer Person über alle aktiven Aufgaben.

        Liefert pro Aufgabe Versuche, bestes Ergebnis und Sterne, pro Stufe den
        Fortschritt, die freigeschaltete Stufe, eine Empfehlung und das Können
        pro Kategorie.
        """
        versuche = self.versuche(lid)
        pro_aufgabe: dict[str, list] = {}
        for v in versuche:
            pro_aufgabe.setdefault(v["aufgabe_id"], []).append(v)

        aufgaben_stand = {}
        for a in aufgaben:
            vs = pro_aufgabe.get(a.id, [])
            bestanden_idx = next((i for i, v in enumerate(vs) if v["bestanden"]), None)
            sterne = 0
            if bestanden_idx is not None:
                v = vs[bestanden_idx]
                ohne_hilfe = v["hilfe"] <= 1          # Stufe 1 = nur Vorschau angeschaut
                if ohne_hilfe and bestanden_idx == 0:
                    sterne = 3
                elif ohne_hilfe or bestanden_idx == 0:
                    sterne = 2
                else:
                    sterne = 1
            aufgaben_stand[a.id] = {
                "versuche": len(vs),
                "beste": max((v["punkte"] for v in vs), default=None),
                "bestanden": bestanden_idx is not None,
                "sterne": sterne,
                "zuletzt": vs[-1]["zeit"] if vs else None,
                "hilfe": max((v["hilfe"] for v in vs), default=0),
            }

        stufen = {}
        for s in range(1, 6):
            in_stufe = [a for a in aufgaben if a.stufe == s]
            stufen[s] = {"gesamt": len(in_stufe),
                         "bestanden": sum(1 for a in in_stufe if aufgaben_stand[a.id]["bestanden"])}
        frei = 1
        while frei < 5:
            st = stufen[frei]
            if st["gesamt"] and st["bestanden"] < min(FREISCHALTEN_AB, st["gesamt"]):
                break
            frei += 1
        l = self.lernender(lid)
        if l is not None and l["stufe_manuell"]:
            frei = max(frei, int(l["stufe_manuell"]))

        # Können pro Kategorie: letzter Versuch je Aufgabe
        koennen: dict[str, list[int]] = {}
        for aid, vs in pro_aufgabe.items():
            erg = json.loads(vs[-1]["ergebnis"])
            for p in erg.get("pruefpunkte", []):
                if p["eigenschaft"] == "rest":
                    continue
                k = koennen.setdefault(p["kategorie"], [0, 0])
                k[1] += 1
                if p["ok"]:
                    k[0] += 1
        koennen_liste = []
        for k, (ok, ges) in koennen.items():
            name, symbol, _ = hilfen.KATEGORIEN.get(k, (k, "•", 1))
            koennen_liste.append({"kategorie": k, "name": name, "symbol": symbol, "ok": ok, "gesamt": ges,
                                  "prozent": round(100 * ok / ges) if ges else 0})
        koennen_liste.sort(key=lambda x: -x["prozent"])

        # Empfehlung: niedrigste freie Stufe, zuerst Begonnenes, dann Neues
        offen = [a for a in aufgaben if a.stufe <= frei and not aufgaben_stand[a.id]["bestanden"]]
        offen.sort(key=lambda a: (a.stufe, 0 if aufgaben_stand[a.id]["versuche"] else 1, a.reihenfolge))
        empfehlung = offen[0] if offen else None

        return {"aufgaben": aufgaben_stand, "stufen": stufen, "frei": frei, "empfehlung": empfehlung,
                "koennen": koennen_liste,
                "sterne": sum(x["sterne"] for x in aufgaben_stand.values()),
                "bestanden": sum(1 for x in aufgaben_stand.values() if x["bestanden"])}
