"""Aufgaben-Katalog: liest Aufgabenordner und leitet die Prüfpunkte ab.

Ein Aufgabenordner enthält mindestens zwei Word-Dateien:

    Aufgabe.docx   – damit fangen die Lernenden an
    Loesung.docx   – so soll es am Ende aussehen   (auch „Lösung.docx“)
    aufgabe.json   – optional: Titel, Stufe, Anleitung, Reihenfolge

Ordner kann man einfach hineinkopieren – oder im Trainerbereich hochladen.
Einstellungen aus dem Trainerbereich (Titel, Stufe, aktiv, abgeschaltete
Prüfpunkte) liegen in der Datenbank und überschreiben aufgabe.json.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import threading
import time
import unicodedata
from dataclasses import dataclass, field

from . import hilfen
from .docx_model import Dokument, DocxFehler, lade
from .vergleich import ableiten, stufe_schaetzen


@dataclass
class Aufgabe:
    id: str
    titel: str
    ordner: str
    aufgabe_pfad: str
    loesung_pfad: str
    standard: bool = False
    anleitung: str = ""
    reihenfolge: int = 1000
    stufe: int = 1
    stufe_auto: int = 1
    aktiv: bool = True
    pruefpunkte: list = field(default_factory=list)
    fehler: str | None = None

    @property
    def kategorien(self) -> list[str]:
        out = []
        for p in self.pruefpunkte:
            if p.get("aktiv", True) and p["eigenschaft"] != "rest" and p["kategorie"] not in out:
                out.append(p["kategorie"])
        return out

    @property
    def aktive_pruefpunkte(self) -> list[dict]:
        return [p for p in self.pruefpunkte if p.get("aktiv", True)]

    @property
    def symbole(self) -> str:
        return " ".join(hilfen.KATEGORIEN[k][1] for k in self.kategorien)


def _slug(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.replace("ß", "ss")).encode("ascii", "ignore").decode()
    t = re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-").lower()
    return t[:40] or "aufgabe"


def _finde_dateien(ordner: str):
    aufgabe = loesung = None
    for name in sorted(os.listdir(ordner)):
        if name.startswith("~$") or not name.lower().endswith(".docx"):
            continue
        n = unicodedata.normalize("NFC", name).casefold()
        if n.startswith("aufgabe") and not aufgabe:
            aufgabe = os.path.join(ordner, name)
        elif n.startswith(("lösung", "loesung", "losung", "loes")) and not loesung:
            loesung = os.path.join(ordner, name)
    return aufgabe, loesung


class Katalog:
    def __init__(self, standard_ordner: str, eigene_ordner: str, einstellungen_holen):
        self.standard_ordner = standard_ordner
        self.eigene_ordner = eigene_ordner
        self.einstellungen_holen = einstellungen_holen   # Funktion: id -> dict
        os.makedirs(eigene_ordner, exist_ok=True)
        self._cache: dict[str, tuple] = {}    # ordner -> (stempel, Aufgabe-ohne-Overrides, A, L)
        self._lock = threading.Lock()
        self._liste: list[Aufgabe] | None = None
        self._liste_zeit = 0.0

    # ------------------------------------------------------------------ lesen
    def _stempel(self, *pfade):
        out = []
        for p in pfade:
            try:
                st = os.stat(p)
                out.append((p, st.st_mtime_ns, st.st_size))
            except OSError:
                out.append((p, 0, 0))
        return tuple(out)

    def _lade_ordner(self, ordner: str, standard: bool):
        a_pfad, l_pfad = _finde_dateien(ordner)
        meta_pfad = os.path.join(ordner, "aufgabe.json")
        if not a_pfad or not l_pfad:
            return None
        stempel = self._stempel(a_pfad, l_pfad, meta_pfad)
        alt = self._cache.get(ordner)
        if alt and alt[0] == stempel:
            return alt[1]
        meta = {}
        if os.path.exists(meta_pfad):
            try:
                with open(meta_pfad, encoding="utf-8") as f:
                    meta = json.load(f)
            except (OSError, ValueError):
                meta = {}
        name = os.path.basename(ordner)
        aufg = Aufgabe(id=str(meta.get("id") or _slug(name)), titel=meta.get("titel") or name.replace("_", " "),
                       ordner=ordner, aufgabe_pfad=a_pfad, loesung_pfad=l_pfad, standard=standard,
                       anleitung=meta.get("anleitung", ""), reihenfolge=int(meta.get("reihenfolge", 1000)))
        A = L = None
        try:
            A, L = lade(a_pfad), lade(l_pfad)
            aufg.pruefpunkte = ableiten(A, L)
            if len(aufg.pruefpunkte) <= 1:
                aufg.fehler = "Aufgabe und Lösung sind gleich – es gibt nichts zu tun."
        except DocxFehler as e:
            aufg.fehler = f"Datei kann nicht gelesen werden: {e}"
        except Exception as e:  # noqa: BLE001 – eine kaputte Aufgabe darf nicht alles blockieren
            aufg.fehler = f"Fehler beim Lesen: {e}"
        aufg.stufe_auto = stufe_schaetzen(aufg.pruefpunkte) if aufg.pruefpunkte else 1
        aufg.stufe = int(meta.get("stufe") or aufg.stufe_auto)
        self._cache[ordner] = (stempel, aufg, A, L)
        return aufg

    def _anwenden(self, basis: Aufgabe, aid: str) -> Aufgabe:
        e = self.einstellungen_holen(aid) or {}
        a = Aufgabe(**{k: getattr(basis, k) for k in basis.__dataclass_fields__})
        a.id = aid
        a.pruefpunkte = [dict(p) for p in basis.pruefpunkte]
        if e.get("titel"):
            a.titel = e["titel"]
        if e.get("stufe"):
            a.stufe = int(e["stufe"])
        if e.get("anleitung") is not None:
            a.anleitung = e["anleitung"]
        if e.get("aktiv") is not None:
            a.aktiv = bool(e["aktiv"])
        aus = set(e.get("aus", []))
        for p in a.pruefpunkte:
            p["aktiv"] = p["id"] not in aus
        if a.fehler:
            a.aktiv = False
        return a

    def alle(self, neu_laden: bool = False) -> list[Aufgabe]:
        with self._lock:
            if self._liste is not None and not neu_laden and time.time() - self._liste_zeit < 3:
                return self._liste
            gefunden: dict[str, Aufgabe] = {}
            for wurzel, standard in ((self.standard_ordner, True), (self.eigene_ordner, False)):
                if not os.path.isdir(wurzel):
                    continue
                for name in sorted(os.listdir(wurzel)):
                    ordner = os.path.join(wurzel, name)
                    if not os.path.isdir(ordner) or name.startswith(("_", ".")):
                        continue
                    basis = self._lade_ordner(ordner, standard)
                    if basis is None:
                        continue
                    aid = basis.id
                    if aid in gefunden:      # doppelte Id: Ordnernamen anhängen
                        aid = f"{aid}-{_slug(name)}"
                    gefunden[aid] = self._anwenden(basis, aid)
            self._liste = sorted(gefunden.values(), key=lambda a: (a.stufe, a.reihenfolge, a.titel.casefold()))
            self._liste_zeit = time.time()
            return self._liste

    def aktive(self) -> list[Aufgabe]:
        return [a for a in self.alle() if a.aktiv]

    def hole(self, aid: str) -> Aufgabe | None:
        return next((a for a in self.alle() if a.id == aid), None)

    def dokumente(self, aufg: Aufgabe) -> tuple[Dokument, Dokument]:
        eintrag = self._cache.get(aufg.ordner)
        if eintrag and eintrag[2] is not None:
            return eintrag[2], eintrag[3]
        return lade(aufg.aufgabe_pfad), lade(aufg.loesung_pfad)

    def ungueltig(self):
        with self._lock:
            self._liste = None

    # ------------------------------------------------------------------ schreiben
    def anlegen(self, titel: str, aufgabe_daten: bytes, loesung_daten: bytes,
                stufe: int | None = None, anleitung: str = "") -> str:
        lade(aufgabe_daten)        # wirft DocxFehler, wenn kaputt
        lade(loesung_daten)
        basis = _slug(titel)
        name, n = basis, 2
        while os.path.exists(os.path.join(self.eigene_ordner, name)):
            name, n = f"{basis}-{n}", n + 1
        ordner = os.path.join(self.eigene_ordner, name)
        os.makedirs(ordner)
        with open(os.path.join(ordner, "Aufgabe.docx"), "wb") as f:
            f.write(aufgabe_daten)
        with open(os.path.join(ordner, "Loesung.docx"), "wb") as f:
            f.write(loesung_daten)
        meta = {"id": name, "titel": titel, "anleitung": anleitung, "reihenfolge": 1000}
        if stufe:
            meta["stufe"] = stufe
        with open(os.path.join(ordner, "aufgabe.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        self.ungueltig()
        return name

    def datei_ersetzen(self, aufg: Aufgabe, welche: str, daten: bytes):
        lade(daten)
        ziel = aufg.aufgabe_pfad if welche == "aufgabe" else aufg.loesung_pfad
        with open(ziel, "wb") as f:
            f.write(daten)
        self.ungueltig()

    def loeschen(self, aufg: Aufgabe, papierkorb: str):
        if aufg.standard:
            raise ValueError("Standardaufgaben kann man nur abschalten, nicht löschen.")
        os.makedirs(papierkorb, exist_ok=True)
        ziel = os.path.join(papierkorb, f"{os.path.basename(aufg.ordner)}-{int(time.time())}")
        shutil.move(aufg.ordner, ziel)
        self._cache.pop(aufg.ordner, None)
        self.ungueltig()
