"""Mitgelieferte Standardaufgaben (Stufe 1 bis 5).

Jede Aufgabe besteht aus einer Aufgaben- und einer Lösungs-Datei. Die
Prüfpunkte werden – genau wie bei selbst angelegten Aufgaben – automatisch aus
dem Unterschied der beiden Dateien abgeleitet.

Neu erzeugen:  python -m werkstatt.standardaufgaben
"""
from __future__ import annotations

import json
import os

from .docx_bauer import Doc, P, Tabelle, baue

ZIEL = os.path.join(os.path.dirname(os.path.dirname(__file__)), "standardaufgaben")

F = {"fett": True}
K = {"kursiv": True}


def _t(*teile):
    """Kurzschreibweise für Absätze mit gemischter Formatierung."""
    return [(t, {}) if isinstance(t, str) else t for t in teile]


AUFGABEN = []


def aufgabe(nr, schluessel, titel, stufe, anleitung, a: Doc, l: Doc):
    AUFGABEN.append({"id": f"std-{nr:02d}-{schluessel}", "titel": titel, "stufe": stufe,
                     "anleitung": anleitung, "reihenfolge": nr, "aufgabe": a, "loesung": l})


# ---------------------------------------------------------------- Stufe 1
HUND = "Ich habe einen Hund. Er heißt Bello. Bello ist braun und sehr lustig."
aufgabe(1, "fett", "Ein Wort fett machen", 1,
        "Hier lernst du, wie man ein Wort fett macht. Fett heißt: Die Buchstaben sind dicker.",
        Doc([P("Mein Hund"), P(HUND), P("Am liebsten spielt er mit seinem Ball.")]),
        Doc([P("Mein Hund"), P(_t("Ich habe einen Hund. Er heißt ", ("Bello", F), ". Bello ist braun und sehr lustig.")),
             P("Am liebsten spielt er mit seinem Ball.")]))

aufgabe(2, "kursiv", "Ein Wort kursiv schreiben", 1,
        "Kursiv heißt: Die Buchstaben sind schräg. Mach ein Wort kursiv.",
        Doc([P("Das Wetter"), P("Heute scheint die Sonne. Es ist warm und der Himmel ist blau.")]),
        Doc([P("Das Wetter"), P(_t("Heute scheint die ", ("Sonne", K), ". Es ist warm und der Himmel ist blau."))]))

aufgabe(3, "unterstreichen", "Ein Wort unterstreichen", 1,
        "Unterstreichen heißt: Unter dem Wort ist ein Strich.",
        Doc([P("Einkaufen"), P("Ich gehe in den Supermarkt. Ich brauche Brot und Milch.")]),
        Doc([P("Einkaufen"), P(_t("Ich gehe in den Supermarkt. Ich brauche Brot und ", ("Milch", {"unterstrichen": "single"}), "."))]))

aufgabe(4, "schriftgroesse", "Die Schrift größer machen", 1,
        "Die Überschrift soll groß sein, damit man sie gut sieht.",
        Doc([P("Mein Lieblingsessen"), P("Mein Lieblingsessen ist Pizza. Ich esse sie am liebsten mit Käse und Schinken.")]),
        Doc([P("Mein Lieblingsessen", fmt={"groesse": 20}),
             P("Mein Lieblingsessen ist Pizza. Ich esse sie am liebsten mit Käse und Schinken.")]))

aufgabe(5, "zentrieren", "Eine Zeile in die Mitte stellen", 1,
        "Zentriert heißt: Der Text steht in der Mitte.",
        Doc([P("Einladung"), P("Ich lade dich zu meiner Feier ein. Sie ist am Samstag um 15 Uhr.")]),
        Doc([P("Einladung", ausrichtung="center"), P("Ich lade dich zu meiner Feier ein. Sie ist am Samstag um 15 Uhr.")]))

# ---------------------------------------------------------------- Stufe 2
FUSSBALL = "Fußball ist mein Lieblingssport. Ich spiele jeden Mittwoch mit meinen Freunden."
aufgabe(6, "schriftart", "Eine andere Schriftart wählen", 2,
        "Es gibt viele Schriftarten. Gib der Überschrift eine andere Schriftart.",
        Doc([P("Fußball"), P(FUSSBALL)]),
        Doc([P("Fußball", fmt={"schriftart": "Arial"}), P(FUSSBALL)]))

aufgabe(7, "farbe", "Wörter färben", 2,
        "Du kannst die Farbe der Schrift ändern. Färbe zwei Wörter.",
        Doc([P("Die Ampel"), P("Wenn die Ampel rot ist, bleibe ich stehen. Wenn sie grün ist, darf ich gehen.")]),
        Doc([P("Die Ampel"), P(_t("Wenn die Ampel ", ("rot", {"farbe": "FF0000"}), " ist, bleibe ich stehen. Wenn sie ",
                                  ("grün", {"farbe": "00B050"}), " ist, darf ich gehen."))]))

aufgabe(8, "textmarker", "Mit dem Textmarker markieren", 2,
        "Mit dem Textmarker hebst du wichtige Sachen hervor – wie mit einem gelben Stift.",
        Doc([P("Termin"), P("Der Arzttermin ist am Montag um 9 Uhr. Bitte bring die E-Card mit.")]),
        Doc([P("Termin"), P(_t("Der Arzttermin ist am ", ("Montag um 9 Uhr", {"textmarker": "yellow"}),
                               ". Bitte bring die E-Card mit."))]))

aufgabe(9, "rechtsbuendig", "Eine Zeile nach rechts stellen", 2,
        "In einem Brief steht das Datum oft rechts.",
        Doc([P("Innsbruck, 9. November 2026"), P("Liebe Oma,"), P("vielen Dank für dein Geschenk. Ich habe mich sehr gefreut.")]),
        Doc([P("Innsbruck, 9. November 2026", ausrichtung="right"), P("Liebe Oma,"),
             P("vielen Dank für dein Geschenk. Ich habe mich sehr gefreut.")]))

aufgabe(10, "fehler", "Tippfehler verbessern", 2,
        "In diesem Text sind zwei Fehler. Verbessere sie.",
        Doc([P("Schwimmen"), P("Ich gehe gerne schwimen."), P("Im Sommer ist das Waser im See warm.")]),
        Doc([P("Schwimmen"), P("Ich gehe gerne schwimmen."), P("Im Sommer ist das Wasser im See warm.")]))

aufgabe(11, "fett-kursiv", "Fett und kursiv", 2,
        "Jetzt machst du zwei Sachen: ein Wort fett und ein Wort kursiv.",
        Doc([P("Pizza backen"), P("Für eine Pizza brauche ich Teig, Tomaten, Käse und Salami.")]),
        Doc([P("Pizza backen"), P(_t("Für eine ", ("Pizza", F), " brauche ich Teig, Tomaten, Käse und ", ("Salami", K), "."))]))

# ---------------------------------------------------------------- Stufe 3
EINKAUF = ["Brot", "Milch", "Äpfel", "Käse"]
aufgabe(12, "aufzaehlung", "Eine Aufzählung machen", 3,
        "Eine Aufzählung hat vor jeder Zeile einen Punkt. So wird eine Liste übersichtlich.",
        Doc([P("Einkaufsliste")] + [P(x) for x in EINKAUF]),
        Doc([P("Einkaufsliste")] + [P(x, liste="punkte") for x in EINKAUF]))

TEE = ["Wasser kochen", "Teebeutel in die Tasse geben", "Wasser in die Tasse gießen", "3 Minuten warten"]
aufgabe(13, "nummerierung", "Eine Nummerierung machen", 3,
        "Bei einer Nummerierung stehen Zahlen vor den Zeilen: 1, 2, 3. Gut für Anleitungen.",
        Doc([P("So mache ich Tee")] + [P(x) for x in TEE]),
        Doc([P("So mache ich Tee")] + [P(x, liste="zahlen") for x in TEE]))

HOBBY = "Mein Hobby ist Malen. Ich male am liebsten Tiere und Landschaften."
WARUM = "Beim Malen kann ich mich gut entspannen. Und ich kann meine Bilder verschenken."
aufgabe(14, "ueberschriften", "Überschriften mit Formatvorlagen", 3,
        "Formatvorlagen sind fertige Formatierungen. Mit einem Klick sieht eine Überschrift schön aus.",
        Doc([P("Mein Hobby"), P(HOBBY), P("Warum ich es mag"), P(WARUM)]),
        Doc([P("Mein Hobby", stil="berschrift1"), P(HOBBY), P("Warum ich es mag", stil="berschrift2"), P(WARUM)]))

TEXT_HUND = ("Hunde sind die besten Freunde des Menschen. Sie sind treu und spielen gern. "
             "Ein Hund braucht jeden Tag Bewegung. Deshalb gehe ich zweimal am Tag mit ihm spazieren. "
             "Er bekommt auch frisches Wasser und gutes Futter.")
aufgabe(15, "zeilenabstand-blocksatz", "Zeilenabstand und Blocksatz", 3,
        "Mit mehr Abstand zwischen den Zeilen ist ein Text leichter zu lesen. Beim Blocksatz ist der Text links und rechts gerade.",
        Doc([P("Hunde"), P(TEXT_HUND)]),
        Doc([P("Hunde"), P(TEXT_HUND, zeilenabstand=1.5, ausrichtung="both")]))

FEST = "Am Freitag feiern wir unser Sommerfest. Es gibt Musik, Spiele und Eis."
aufgabe(16, "ueberschrift-gestalten", "Eine Überschrift gestalten", 3,
        "Jetzt gestaltest du eine Überschrift mit vier Einstellungen.",
        Doc([P("Sommerfest"), P(FEST)]),
        Doc([P("Sommerfest", ausrichtung="center", fmt={"groesse": 24, "fett": True, "farbe": "0070C0"}), P(FEST)]))

aufgabe(17, "hoch-tief", "Hoch- und tiefgestellt", 3,
        "Manche Zeichen stehen höher oder tiefer als die anderen, zum Beispiel bei m² oder H₂O.",
        Doc([P("Zahlen und Zeichen"), P("Meine Wohnung hat 60 m2."), P("Wasser heißt in der Chemie H2O.")]),
        Doc([P("Zahlen und Zeichen"), P(_t("Meine Wohnung hat 60 m", ("2", {"position": "superscript"}), ".")),
             P(_t("Wasser heißt in der Chemie H", ("2", {"position": "subscript"}), "O."))]))

# ---------------------------------------------------------------- Stufe 4
aufgabe(18, "tabelle", "Eine Tabelle einfügen", 4,
        "Eine Tabelle hat Zeilen und Spalten. Füge unter der Überschrift eine Tabelle ein und schreib die Tage hinein.",
        Doc([P("Mein Stundenplan"), P("")]),
        Doc([P("Mein Stundenplan"), Tabelle([["Montag", "Dienstag", "Mittwoch"], ["", "", ""]])]))

REISE = "Im Urlaub fahren wir ans Meer. Wir bleiben eine Woche und wohnen in einem kleinen Hotel."
aufgabe(19, "querformat", "Querformat und Seitenränder", 4,
        "Eine Seite kann hoch oder quer liegen. Außerdem kannst du einstellen, wie viel Rand frei bleibt.",
        Doc([P("Urlaub"), P(REISE)]),
        Doc([P("Urlaub"), P(REISE)], quer=True, raender=(1134, 1134, 1134, 1134)))

KURS = ["Heute lernen wir Word.", "Wir schreiben Texte und gestalten sie."]
aufgabe(20, "kopf-fuss", "Kopfzeile und Seitenzahl", 4,
        "Die Kopfzeile steht oben auf jeder Seite, die Fußzeile unten. Dort steht oft die Seitenzahl.",
        Doc([P("Mein Word-Kurs")] + [P(x) for x in KURS]),
        Doc([P("Mein Word-Kurs")] + [P(x) for x in KURS], kopf="Word-Kurs", fuss_seitenzahl=True))

GESCHICHTE = ("Es war einmal ein kleiner Fuchs. Er wohnte in einem großen Wald. "
              "Jeden Morgen ging er zum Bach und trank Wasser.")
ZITAT = "Der Fuchs sagte: „Heute ist ein schöner Tag.“"
aufgabe(21, "einzuege", "Einzüge", 4,
        "Mit einem Einzug rückst du Text nach rechts. Die erste Zeile kann extra eingerückt werden.",
        Doc([P("Der kleine Fuchs"), P(GESCHICHTE), P(ZITAT)]),
        Doc([P("Der kleine Fuchs"), P(GESCHICHTE, einzug_erste=567), P(ZITAT, einzug_links=1134)]))

# ---------------------------------------------------------------- Stufe 5
ABSENDER = ["Max Muster", "Hauptstraße 1", "6020 Innsbruck"]
BRIEF = ("ich interessiere mich für eine Lehrstelle als Koch in Ihrem Restaurant. "
         "Ich koche sehr gerne und arbeite gerne im Team. Über eine Einladung zu einem Gespräch freue ich mich.")
aufgabe(22, "bewerbung", "Eine Bewerbung gestalten", 5,
        "Hier gestaltest du einen ganzen Brief. Lies die Liste gut durch und mach einen Punkt nach dem anderen.",
        Doc([P(x) for x in ABSENDER] + [P("Innsbruck, 9. November 2026"), P("Bewerbung als Lehrling"),
                                       P("Sehr geehrte Damen und Herren,"), P(BRIEF), P("Mit freundlichen Grüßen"), P("Max Muster")]),
        Doc([P(x) for x in ABSENDER] + [P("Innsbruck, 9. November 2026", ausrichtung="right"),
                                       P("Bewerbung als Lehrling", fmt={"fett": True, "groesse": 14}),
                                       P("Sehr geehrte Damen und Herren,"), P(BRIEF, ausrichtung="both", zeilenabstand=1.5),
                                       P("Mit freundlichen Grüßen"), P("Max Muster")]))

DINGE = ["Bücher", "Spiele", "Kleidung", "Spielzeug"]
aufgabe(23, "plakat", "Ein Plakat gestalten", 5,
        "Ein Plakat muss man von weitem gut lesen können. Gestalte das Plakat für den Flohmarkt.",
        Doc([P("Flohmarkt"), P("Wir verkaufen:")] + [P(x) for x in DINGE] + [P("Samstag, 14. November, 10 bis 14 Uhr")]),
        Doc([P("Flohmarkt", ausrichtung="center", fmt={"groesse": 36, "fett": True, "farbe": "FF0000"}),
             P("Wir verkaufen:", fmt={"groesse": 16})] + [P(x, liste="punkte", fmt={"groesse": 16}) for x in DINGE]
            + [P(_t(("Samstag, 14. November, 10 bis 14 Uhr", {"textmarker": "yellow", "fett": True})), ausrichtung="center")]))

TEIL1 = "Im Frühling blühen die Blumen. Die Tage werden länger und wärmer."
TEIL2 = "Im Herbst fallen die Blätter von den Bäumen. Es regnet oft und wird kühler."
aufgabe(24, "zwei-seiten", "Ein Text mit zwei Seiten", 5,
        "Hier teilst du einen Text auf zwei Seiten auf und gibst ihm Überschriften und Seitenzahlen.",
        Doc([P("Frühling"), P(TEIL1), P("Herbst"), P(TEIL2)]),
        Doc([P("Frühling", stil="berschrift1"), P(TEIL1), P("Herbst", stil="berschrift1", seitenumbruch_davor=True), P(TEIL2)],
            fuss_seitenzahl=True))


def erzeugen(ziel: str = ZIEL) -> list[str]:
    erzeugt = []
    for a in AUFGABEN:
        ordner = os.path.join(ziel, a["id"])
        os.makedirs(ordner, exist_ok=True)
        with open(os.path.join(ordner, "Aufgabe.docx"), "wb") as f:
            f.write(baue(a["aufgabe"]))
        with open(os.path.join(ordner, "Loesung.docx"), "wb") as f:
            f.write(baue(a["loesung"]))
        meta = {k: a[k] for k in ("id", "titel", "stufe", "anleitung", "reihenfolge")}
        meta["standard"] = True
        with open(os.path.join(ordner, "aufgabe.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        erzeugt.append(a["id"])
    return erzeugt


if __name__ == "__main__":
    for i in erzeugen():
        print("erzeugt:", i)
