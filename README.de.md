# Word-Werkstatt

Lernsoftware für Word. Jugendliche bekommen Word-Aufgaben, bearbeiten sie im
echten Word und geben die Datei ab. Die Word-Werkstatt prüft sofort, was schon
stimmt und was noch fehlt. Sie bietet Hilfen an und hält den Fortschritt jeder
Person fest.

*English version: [README.md](README.md)*

Diese Anleitung hat zwei Teile:

* **[Teil A – Benutzung](#teil-a--benutzung)**: für alle, die mit der
  Word-Werkstatt arbeiten. Was gestartet werden muss, wie sich Lernende anmelden,
  wie Aufgaben erledigt werden und wie man neue Aufgaben richtig erstellt.
* **[Teil B – Wartung und Erweiterung](#teil-b--wartung-und-erweiterung)**: für
  die Person, die das System betreut. Installation, Sicherung, Updates,
  Fehlersuche und wie man das Programm erweitert.

---

# Teil A – Benutzung

## A1. So funktioniert die Word-Werkstatt

```
 Server-PC (Word-Werkstatt läuft hier)          Schüler-PC (Gast-Konto)
 ┌─────────────────────────────┐                ┌───────────────────────────┐
 │ Programmfenster bleibt offen│  ◄── Browser ──│ Name + Bild-Code          │
 │ speichert alles zentral     │                │ Aufgabe holen → in Word   │
 │                             │  ── Prüfung ──►│ Datei abgeben → Ergebnis  │
 └─────────────────────────────┘                └───────────────────────────┘
```

* Die Word-Werkstatt läuft auf **einem** PC im Netzwerk, dem **Server-PC**.
* Auf den **Schüler-PCs** wird nichts installiert. Man braucht dort nur einen
  Browser (am besten **Microsoft Edge**) und **Word**.
* Alles wird auf dem Server-PC gespeichert. Wenn sich jemand vom Gast-Konto
  abmeldet, geht also nichts verloren.

Es gibt zwei Rollen:

| Rolle | Was sie macht | Wo |
|---|---|---|
| **Lernende** | Aufgaben erledigen | Startseite, z. B. `http://192.168.1.20:8080` |
| **Trainer** | Lernende anlegen, Fortschritt ansehen, Aufgaben verwalten | `…:8080/trainer` |

## A2. Starten

### Jeden Tag vor dem Unterricht

1. Auf dem Server-PC im Ordner `WordWerkstatt` doppelt auf **`start.bat`** klicken.
2. Ein schwarzes Fenster geht auf und zeigt zum Beispiel:
   ```
   Word-Werkstatt läuft.
   Auf diesem PC:        http://localhost:8080
   Auf den Schüler-PCs:  http://192.168.1.20:8080
   ```
3. **Das Fenster offen lassen**, solange gearbeitet wird. Schließt man es, ist die
   Word-Werkstatt aus.
4. Auf den Schüler-PCs im Browser die Adresse „Auf den Schüler-PCs“ öffnen.
   Tipp: als Favorit in der Favoritenleiste speichern.

Nach dem Unterricht das Fenster einfach schließen.

> Ändert sich die Adresse von Tag zu Tag, hat der Server-PC keine feste
> IP-Adresse. Siehe [B4](#b4-dauerbetrieb-feste-adresse-autostart).

### Beim allerersten Start

* Python muss installiert sein (siehe [B2](#b2-installation)).
* Der erste Start dauert etwas länger, weil sich das Programm einrichtet.
  Dafür braucht es Internet.
* Windows fragt eventuell nach der Firewall: **„Private Netzwerke“ erlauben**.
  Sonst können die Schüler-PCs die Seite nicht öffnen.
* Gleich danach auf dem Server-PC `http://localhost:8080/trainer` öffnen und das
  **Trainer-Passwort** festlegen (mindestens 6 Zeichen). Wer das Passwort zuerst
  festlegt, ist Trainer – also nicht warten.

## A3. Lernende anlegen (Trainer)

1. `…/trainer` öffnen und anmelden. Auf der Startseite gibt es dafür oben rechts
   den Knopf **Trainer**.
2. **👥 Lernende** → „Neue Person anlegen“:
   * **Vorname**: so steht er auf der Anmeldeseite. Nur Vornamen verwenden. Bei
     gleichen Vornamen den Anfangsbuchstaben des Nachnamens dazuschreiben
     (z. B. „Lena M.“).
   * **Bild**: ein Tier oder Symbol. Daran erkennt man sich schneller als am Namen.
   * **Bild-Code**: 3 Bilder in einer festen Reihenfolge. Ein zufälliger Code ist
     schon vorausgewählt.
   * **Ohne Bild-Code** nur anhaken, wenn sich jemand gar keinen Code merken kann.
     Dann kann aber jeder unter diesem Namen arbeiten.
3. Nach dem Anlegen öffnet sich die Seite der Person. Dort ist eine
   **Anmelde-Karte** mit Name und Code. Mit **🖨 Drucken** ausdrucken und der
   Person geben.

Den Code kann man jederzeit auf der Seite der Person nachschauen oder ändern.

## A4. Anmelden und abmelden (Lernende)

1. Die Adresse der Word-Werkstatt im Browser öffnen.
2. Auf den **eigenen Namen** tippen.
3. Die **3 Bilder** in der richtigen Reihenfolge antippen. Nach dem dritten Bild
   geht es automatisch weiter.
   * Falsches Bild erwischt? **⌫ Ein Bild zurück**.
   * Falscher Name? **Das bin ich nicht**.
   * Nach 5 falschen Versuchen ist der Name für 1 Minute gesperrt.
4. Am Ende **immer oben rechts auf „Abmelden 👋“** klicken. Das ist wichtig, weil
   sich mehrere Personen einen PC teilen.

Vergisst jemand das Abmelden, meldet die Word-Werkstatt nach **45 Minuten** ohne
Aktivität automatisch ab.

## A5. Eine Aufgabe erledigen (Lernende)

### Die Startseite

* Oben steht groß **„Deine nächste Aufgabe“** mit dem Knopf **Los geht's ▶**.
  Das ist immer der einfachste Weg weiterzumachen.
* Darunter stehen alle Aufgaben, sortiert nach **Stufe 1 bis 5**:
  📝 neu · 🔸 angefangen · ✅ geschafft (mit Sternen) · 🔒 noch gesperrt
* Ganz unten steht **„Das kannst du schon“**: ein Balken pro Bereich
  (Schrift, Listen, Tabellen …).

### Die Aufgabenseite – 4 Schritte

| Schritt | Was zu tun ist |
|---|---|
| **1 Öffne die Aufgabe** | Auf **📄 Aufgabe in Word öffnen** klicken. In Edge erscheint oben rechts der Download, dort auf **Datei öffnen** klicken. Kommt in Word ein gelber Balken „Geschützte Ansicht“, auf **Bearbeitung aktivieren** klicken. |
| **2 Das musst du machen** | Die Liste abarbeiten. Bei jedem Punkt liest 🔊 den Text vor. |
| **3 Speichere in Word** | **Strg + S** drücken. Ohne Speichern kommt die Änderung nicht in die Datei! |
| **4 Gib die Datei ab** | Die Datei in das gestrichelte Feld ziehen **oder** auf das Feld klicken und die Datei aussuchen. Sie liegt im Ordner **Downloads** und heißt „*Titel der Aufgabe* - *Vorname*.docx“. |

Word darf dabei offen bleiben.

### Das Ergebnis

* Alles richtig: 🎉, Konfetti und Sterne. Dann **Nächste Aufgabe ▶**.
* Noch nicht alles richtig: Jeder Punkt hat ✅ (richtig) oder 🔸 (noch nicht).
  Darunter steht, was genau falsch ist, und wo man das in Word findet.
  Unter **„Deine Datei“** sind die falschen Stellen **orange markiert**.
* Dann: zurück zu Word (die Datei ist noch offen), verbessern, **Strg + S**, und
  über **🔁 Verbessern und nochmal abgeben** wieder abgeben.

Man kann beliebig oft abgeben. Für die Sterne zählt der erste bestandene Versuch.

### Hinweise, die beim Abgeben kommen können

| Meldung | Bedeutung |
|---|---|
| „In dieser Datei hat sich noch nichts verändert“ | Meistens wurde in Word nicht gespeichert. Strg + S, dann nochmal abgeben. |
| „Diese Datei passt nicht zu dieser Aufgabe“ | Die Datei einer anderen Aufgabe wurde erwischt. Auf den Dateinamen achten. |
| „Das ist eine versteckte Hilfsdatei von Word“ | Eine Datei mit `~$` am Anfang wurde gewählt. Die richtige Datei nehmen. |
| „Das ist eine alte Word-Datei (.doc)“ | In Word mit „Speichern unter → Word-Dokument (.docx)“ speichern. |
| „Die Seite war zu lange offen“ | Seite mit **F5** neu laden und nochmal abgeben. |

### Hilfe holen

Unten auf jeder Aufgabenseite steht **🙋 Brauchst du Hilfe?** mit drei Stufen:

1. **👀 So soll es aussehen**: eine Vorschau der fertigen Lösung
2. **🧭 Wo finde ich das?**: der Weg in Word, z. B. *Start → Schriftart → Knopf F*
3. **👣 Schritt für Schritt**: genaue Anleitung mit Tastenkürzel

Hilfe holen ist erlaubt und erwünscht. Der Trainer sieht, welche Hilfe genutzt wurde.

### Sterne und Stufen

| Sterne | Wann |
|---|---|
| ★★★ | beim ersten Versuch geschafft, ohne Hilfe (nur die Vorschau angeschaut zählt nicht als Hilfe) |
| ★★ | ohne Hilfe **oder** beim ersten Versuch geschafft |
| ★ | geschafft |

Die nächste Stufe wird frei, wenn **3 Aufgaben** der Stufe davor geschafft sind.
Hat eine Stufe weniger als 3 Aufgaben, müssen alle geschafft sein.

## A6. Fortschritt ansehen (Trainer)

### 📊 Fortschritt

Eine Tabelle mit allen Lernenden (Zeilen) und allen Aufgaben (Spalten):

* **✅★★** geschafft, mit Sternen
* **60 %** versucht, bestes Ergebnis
* **·** noch nicht versucht
* **🔒** Stufe für diese Person noch nicht frei

Fährt man mit der Maus über ein Feld, sieht man Versuche und genutzte Hilfe.

**⬇ Alle Versuche als Excel-Liste (CSV)** lädt eine Liste aller Versuche herunter
(Name, Aufgabe, Zeit, Ergebnis, Hilfe, offene Punkte). Die Datei lässt sich direkt
mit Excel öffnen.

### Seite einer Person (Klick auf den Namen)

* **Stand**: geschafft, Sterne, freie Stufe, Können nach Bereich
* **Alle Versuche**: mit Zeitpunkt, Ergebnis, genutzter Hilfe und den offenen
  Punkten. **Ansehen** zeigt die Rückmeldung und die markierte Datei. **Datei**
  lädt die abgegebene Word-Datei herunter.
* **Name und Bild ändern**, **Bild-Code ändern** (hebt auch eine Sperre auf)
* **Stufe von Hand freischalten**: für Personen, die schon Erfahrung haben
* **Ausblenden**: Die Person erscheint nicht mehr auf der Anmeldeseite, der
  Fortschritt bleibt aber erhalten.
* **Löschen**: entfernt die Person mit allen Versuchen und abgegebenen Dateien,
  endgültig. Zum Bestätigen muss man „löschen“ eintippen.

## A7. Neue Aufgaben erstellen (Trainer)

Die Word-Werkstatt braucht pro Aufgabe nur **zwei Word-Dateien**:

* **Aufgabe.docx**: damit fangen die Lernenden an
* **Lösung.docx**: so soll es am Ende aussehen

Das Programm vergleicht die beiden Dateien und macht aus jedem Unterschied einen
Punkt auf der Liste „Das musst du machen“, zum Beispiel:

* *Mach „Bello“ fett.*
* *Stell bei „Einladung“ die Schriftgröße 20 ein.*
* *Mach aus den Zeilen von „Brot“ bis „Käse“ eine Aufzählung mit Punkten.*

Regeln muss man dafür keine schreiben.

### Schritt für Schritt

1. Den Text in Word schreiben und als **Aufgabe.docx** speichern.
2. **Genau diese Datei** in Word so bearbeiten, wie es am Ende richtig ist.
   Dann mit **Datei → Speichern unter** als **Lösung.docx** speichern.
3. Im Trainerbereich: **📝 Aufgaben → ➕ Neue Aufgabe hochladen**
   * **Titel**: sehen die Lernenden, kurz und klar („Eine Einladung gestalten“)
   * beide Dateien auswählen
   * **Einleitung** (optional): 1–2 Sätze in einfacher Sprache, worum es geht
   * **Stufe**: „automatisch schätzen“ oder selbst wählen
4. Danach öffnet sich die Seite der Aufgabe. **Die Liste „Das ist zu tun“
   kontrollieren** (siehe unten).
5. Mit **Ausprobieren** testen (siehe unten).

### Darauf kommt es an

**1. Die Lösung immer aus der Aufgabe machen, nie neu tippen.**
Jeder Unterschied wird zu einem Punkt auf der Liste – auch ein vergessener
Punkt am Satzende oder ein Leerzeichen zu viel. Deshalb immer Aufgabe.docx öffnen,
ändern und unter neuem Namen speichern.

**2. Wenig auf einmal.**
Eine gute Aufgabe übt eine Sache oder wenige. Lieber drei kleine Aufgaben als
eine große. Ab etwa 8 Punkten wird es für viele zu viel.

**3. Eindeutige Stellen wählen.**
Soll „Bello“ fett werden und „Bello“ steht zweimal im Absatz, schreibt das
Programm den Satz dazu („Mach „Bello“ in „Er heißt Bello.“ fett.“). Klarer ist,
wenn das Wort nur einmal vorkommt.

**4. So arbeiten, wie die Lernenden arbeiten sollen.**
* Überschriften über **Formatvorlagen** (Start → Formatvorlagen) machen nur dann,
  wenn genau das geübt werden soll. Dann wird die Formatvorlage auch geprüft.
  Eine Überschrift, die nur von Hand fett und groß gemacht wurde, zählt dann nicht.
* Listen mit den Knöpfen **Aufzählungszeichen** bzw. **Nummerierung** machen.
* Sonst zählt nur, wie der Text **am Ende aussieht**. Ob jemand Fett über den
  Knopf, das Tastenkürzel oder eine Formatvorlage macht, ist egal.

**5. Klare Farben verwenden.**
Farben werden nach Farbfamilie verglichen: Rot und Dunkelrot gelten beide als
„rot“. Eine Aufgabe „hellblau statt blau“ funktioniert deshalb nicht. Am besten die
Standardfarben in der unteren Reihe der Farbauswahl nehmen (Rot, Gelb, Grün,
Blau …).

**6. Diese Dinge sind kein Fehler.**
* zusätzliche oder fehlende **Leerzeilen**
* kleine Abweichungen: Schriftgröße ±0,25 pt, Einzüge ±0,05 cm, Abstände ±1 pt,
  Seitenränder ±0,1 cm
* Groß-/Kleinschreibung beim **Namen** einer Schriftart

Aufgaben, die genau auf so etwas abzielen, funktionieren deshalb nicht.

**7. Was geprüft werden kann.**

| Bereich | Was geprüft wird |
|---|---|
| Zeichen | Schriftart, Schriftgröße, fett, kursiv, unterstrichen (auch Art der Linie), durchgestrichen, Farbe, Textmarker, hoch-/tiefgestellt, Großbuchstaben, Kapitälchen |
| Absätze | Formatvorlage, Ausrichtung, Einzug links/rechts/erste Zeile, Abstand vor/nach, Zeilenabstand, Aufzählung/Nummerierung, Listenebene |
| Text | geänderte Wörter (Tippfehler), neue Zeilen, gelöschte Zeilen |
| Seite | Hoch-/Querformat, Seitenränder, Spalten, Seitenumbrüche |
| Kopf/Fuß | Text in Kopf- und Fußzeile, Seitenzahl |
| Tabellen | Anzahl Zeilen × Spalten, Text in den Zellen |
| Bilder | Anzahl der Bilder |

**8. Was (noch) nicht geprüft wird.**
Rahmen und Schattierung, Tabellen-Design und Zellfarben, Größe und Position von
Bildern, Textfelder und Formen, Hyperlinks, Kommentare, Inhaltsverzeichnis,
Tabstopps, Zeichenabstand, andere Felder als die Seitenzahl. Bei mehreren
Abschnitten zählt nur die Seiteneinrichtung des ersten Abschnitts. Solche Dinge
können Teil einer Aufgabe sein, sie werden nur nicht kontrolliert.

### Die Liste „Das ist zu tun“ kontrollieren

Auf der Seite der Aufgabe steht jeder gefundene Unterschied als Punkt mit Haken.

* **Haken weg** = dieser Punkt wird nicht geprüft und nicht angezeigt. So entfernt
  man Unterschiede, die versehentlich entstanden sind.
* Der letzte Punkt **„Der Rest bleibt genau so, wie er war“** prüft, dass sonst
  nichts verändert wurde. So fällt auf, wenn jemand den ganzen Satz fett macht
  statt nur ein Wort, oder wenn ein Tippfehler dazukommt. **Normalerweise
  eingeschaltet lassen.**
* Steht ein Punkt in der Liste, der so nicht gewollt war, ist meist die
  Lösung-Datei nicht ganz richtig. Dann besser die Lösung korrigieren und unter
  **Dateien ersetzen** neu hochladen.
* Darunter: **Titel, Einleitung, Stufe** und **Sichtbar für Lernende** ändern.
  Nicht vergessen, auf **Speichern** zu klicken.

### Ausprobieren

Unter **Ausprobieren** lädt man eine bearbeitete Datei hoch und sieht, welche
Rückmeldung die Lernenden bekämen. Es wird nichts gespeichert. Empfehlung:

1. einmal die **Lösung** hochladen → muss **100 %** ergeben
2. einmal eine **absichtlich falsche** Datei hochladen → sind die Meldungen
   verständlich?

Weiter unten zeigt die Seite **Aufgabe** und **Lösung** nebeneinander als Vorschau.
Die Vorschau ist vereinfacht und sieht nicht exakt wie Word aus.

### Aufgaben ändern, abschalten, löschen

* **Dateien ersetzen** (nur eigene Aufgaben): Die Prüfpunkte werden neu berechnet,
  abgeschaltete Punkte sind danach wieder eingeschaltet. Bisherige Versuche bleiben.
* **Abschalten** (Sichtbar für Lernende: nein): Die Aufgabe verschwindet für die
  Lernenden, der Fortschritt bleibt.
* **Löschen** (nur eigene Aufgaben): Der Ordner wandert in `daten/papierkorb`.
* **Standardaufgaben** kann man nicht ändern oder löschen, nur abschalten. Für
  eine eigene Variante: Aufgabe.docx und Lösung.docx herunterladen (Links oben
  auf der Seite), anpassen und als neue Aufgabe hochladen.

Achtung: Wer Aufgaben abschaltet, ändert auch, wie viele Aufgaben eine Stufe hat.
Das beeinflusst, wann die nächste Stufe frei wird.

### Viele Aufgaben auf einmal: Ordner kopieren

Statt hochzuladen kann man einen Ordner direkt nach `daten\aufgaben\` kopieren.
Darin:

* eine Datei, deren Name mit **Aufgabe** beginnt (z. B. `Aufgabe.docx`)
* eine Datei, deren Name mit **Lösung** oder **Loesung** beginnt
* optional eine **`aufgabe.json`**:
  ```json
  {
    "id": "brief-einladung",
    "titel": "Eine Einladung gestalten",
    "stufe": 3,
    "anleitung": "Kurzer Text für die Lernenden.",
    "reihenfolge": 10
  }
  ```

Die Aufgabe erscheint nach wenigen Sekunden. Ordner, deren Name mit `_` beginnt,
werden übersprungen.

**Wichtig:** Ohne `"id"` wird der Ordnername als Kennung verwendet. Wird so ein
Ordner später umbenannt, hängen die bisherigen Versuche nicht mehr an der Aufgabe.
Deshalb immer eine `"id"` eintragen oder den Ordner nicht mehr umbenennen.

## A8. Mitgelieferte Aufgaben

24 Standardaufgaben in 5 Stufen:

| Stufe | Inhalt |
|---|---|
| 1 | fett, kursiv, unterstreichen, Schriftgröße, zentrieren |
| 2 | Schriftart, Farbe, Textmarker, rechtsbündig, Tippfehler verbessern, fett + kursiv |
| 3 | Aufzählung, Nummerierung, Überschriften mit Formatvorlagen, Zeilenabstand + Blocksatz, Überschrift gestalten, hoch-/tiefgestellt |
| 4 | Tabelle einfügen, Querformat + Seitenränder, Kopfzeile + Seitenzahl, Einzüge |
| 5 | Bewerbung gestalten, Plakat gestalten, zweiseitiger Text mit Seitenumbruch |

---

# Teil B – Wartung und Erweiterung

## B1. Aufbau

* **Python-Webanwendung** (Flask), ausgeliefert über den Server `waitress`
* **SQLite-Datenbank** für Lernende, Versuche und Einstellungen: eine einzige Datei
  und kein Datenbankserver
* Word-Dateien werden mit der Python-Standardbibliothek gelesen (zip + XML).
  Word muss auf dem Server-PC **nicht** installiert sein.
* Oberfläche: HTML-Vorlagen (Jinja), eine CSS- und eine JavaScript-Datei,
  ohne Build-Schritt

### Ordner

```
WordWerkstatt/
├─ start.bat              Start unter Windows (richtet beim ersten Mal .venv ein)
├─ starten.py             eigentlicher Start (Port, Datenordner)
├─ requirements.txt       benötigte Pakete (flask, waitress)
├─ Dockerfile, docker-compose.yml
├─ werkstatt/             Programmcode (siehe B7)
│  └─ vorlage/            Teile einer echten Word-365-Datei (für Standardaufgaben)
├─ standardaufgaben/      24 mitgelieferte Aufgaben (werden erzeugt, siehe B8)
├─ templates/             HTML-Seiten
├─ static/                style.css, app.js
├─ tests/                 automatische Tests
├─ .venv/                 Python-Umgebung (von start.bat angelegt, kann gelöscht werden)
└─ daten/                 ALLE Nutzdaten – siehe B3
```

## B2. Installation

### Windows

1. **Python 3.10 oder neuer** von https://www.python.org/downloads/ installieren.
   Im ersten Fenster **„Add python.exe to PATH“** anhaken.
2. Den Ordner `WordWerkstatt` auf den Server-PC kopieren, z. B. nach
   `C:\WordWerkstatt`. Am besten nicht auf den Desktop oder in einen
   OneDrive-Ordner, weil OneDrive die Datenbank beim Synchronisieren stören kann.
3. `start.bat` doppelklicken. Beim ersten Mal wird `.venv` angelegt und
   `flask`/`waitress` aus dem Internet geladen.

Anderer Port: `start.bat --port 9000`
Anderer Datenordner: `start.bat --daten D:\WW-Daten`

### Linux mit Docker

```bash
docker compose up -d --build      # Port 8080, Daten in ./daten
docker compose logs -f            # Ausgaben ansehen
```

### Ohne Skript (z. B. zum Entwickeln)

```bash
python -m venv .venv
.venv/bin/pip install -r requirements-dev.txt     # Windows: .venv\Scripts\pip
.venv/bin/python starten.py --port 8080 --daten ./daten
```

Statt `--daten` und `--port` gehen auch die Umgebungsvariablen
`WORDWERKSTATT_DATEN` und `PORT`.

## B3. Daten und Sicherung

Alle Nutzdaten liegen im Ordner **`daten/`**:

| Was | Wo |
|---|---|
| Lernende, Versuche, Hilfe-Nutzung, Aufgaben-Einstellungen, Trainer-Passwort | `daten/lernstand.db` (+ `lernstand.db-wal`, `lernstand.db-shm`) |
| abgegebene Word-Dateien | `daten/abgaben/<Personen-Nr>/<Aufgaben-Id>/<Zeitpunkt>.docx` |
| eigene Aufgaben | `daten/aufgaben/<Ordner>/` |
| gelöschte Aufgaben | `daten/papierkorb/` |

### Sicherung

* **Den ganzen Ordner `daten` kopieren**, am besten wenn die Word-Werkstatt
  beendet ist (Fenster geschlossen). Läuft sie, unbedingt alle drei
  `lernstand.db*`-Dateien mitkopieren.
* Empfehlung: wöchentlich, und immer vor einem Update.
* **Wiederherstellen**: Word-Werkstatt beenden, `daten` durch die Sicherung
  ersetzen, neu starten.

### Datenschutz

* Gespeichert werden Vorname, Bild, Bild-Code, alle Versuche und die abgegebenen
  Dateien. Die Daten verlassen den Server-PC nicht.
* Der **Bild-Code** steht lesbar in der Datenbank. Der Trainer soll ihn nachschauen
  können. Er schützt vor Verwechslungen am gemeinsamen PC, nicht vor Angriffen.
* Die Word-Werkstatt ist **nur für das interne Netz** gedacht und darf nicht ins
  Internet gestellt werden (keine Portweiterleitung im Router).
* Wenn eine Person die Einrichtung verlässt: im Trainerbereich **löschen**. Das
  entfernt auch ihre Dateien in `daten/abgaben`.

## B4. Dauerbetrieb: feste Adresse, Autostart

**Feste Adresse:** Damit die Favoriten auf den Schüler-PCs stimmen, sollte der
Server-PC immer dieselbe IP-Adresse haben. Am einfachsten im Router eine
„DHCP-Reservierung“ für den Server-PC einrichten.

**Autostart unter Windows:**
* Einfach: Verknüpfung zu `start.bat` in den Autostart-Ordner legen
  (Windows-Taste + R → `shell:startup` → Verknüpfung hineinziehen). Startet,
  sobald sich jemand am Server-PC anmeldet.
* Ohne Anmeldung: in der **Aufgabenplanung** eine Aufgabe „Beim Systemstart“
  anlegen, die `C:\WordWerkstatt\.venv\Scripts\python.exe` mit dem Argument
  `C:\WordWerkstatt\starten.py` startet (Starten in: `C:\WordWerkstatt`).

**Docker:** `restart: unless-stopped` ist schon eingestellt.

## B5. Update einspielen

1. Word-Werkstatt beenden.
2. **`daten` sichern** (B3).
3. Alle Programmdateien durch die neue Version ersetzen, **außer `daten/`**.
   Bei der Einrichtung mit `start.bat` außerdem `.venv/` löschen. Dann werden
   beim nächsten Start auch neue Pakete installiert.
4. Starten. Datenbank, Abgaben und eigene Aufgaben in `daten/` werden weiter verwendet.

## B6. Fehlersuche

| Problem | Lösung |
|---|---|
| Schüler-PCs erreichen die Seite nicht | Läuft das Fenster? Stimmt die Adresse (sie kann sich nach einem Neustart ändern)? Windows-Firewall: Python für „Private Netzwerke“ erlauben. Ist das Netzwerk in Windows als „Öffentlich“ eingestellt, auf „Privat“ stellen. |
| „Python ist nicht installiert“ | Python installieren, „Add python.exe to PATH“ anhaken, PC neu anmelden. |
| „Die Einrichtung hat nicht geklappt“ | Internet prüfen, Ordner `.venv` löschen, nochmal starten. |
| Fenster geht sofort zu oder Fehler „address already in use“ | Port ist belegt (läuft die Word-Werkstatt schon?). Sonst `start.bat --port 8081`. |
| Trainer-Passwort vergessen | Word-Werkstatt beenden, im Ordner `WordWerkstatt` eine Eingabeaufforderung öffnen und ausführen: `.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('daten/lernstand.db'); c.execute('DELETE FROM einstellungen WHERE schluessel=?', ('trainer_hash',)); c.commit()"`. Beim nächsten Aufruf von `/trainer` wird ein neues Passwort festgelegt. |
| Person ist gesperrt (zu oft falscher Code) | 1 Minute warten oder im Trainerbereich einen neuen Bild-Code speichern. |
| Eine Aufgabe zeigt „⚠ Datei kann nicht gelesen werden“ | Die Datei ist beschädigt oder keine .docx. In Word öffnen, als .docx neu speichern, ersetzen. |
| „Aufgabe und Lösung sind gleich“ | In der Lösung fehlt die Änderung oder sie wurde nicht gespeichert. |
| Fehlermeldungen allgemein | Stehen im schwarzen Fenster des Servers. Eine eigene Protokolldatei gibt es nicht. |

Alle Aufgabeneinstellungen zurücksetzen (Titel, Stufe, abgeschaltete Punkte) für
eine Aufgabe: in der Datenbank die Zeile in `aufgaben_einstellungen` mit der
Aufgaben-Id löschen.

## B7. Programmcode

| Datei | Aufgabe |
|---|---|
| `werkstatt/docx_model.py` | Liest eine .docx und ermittelt die **wirksame Formatierung** jedes Zeichens und Absatzes (Kaskade: Dokument-Standard → Absatz-Formatvorlage mit `basedOn`-Kette → Listenebene → Zeichen-Formatvorlage → Direktformatierung, inkl. Design-Schriften). Dazu Tabellen, Abschnitte, Kopf/Fuß, Felder, Bilder. |
| `werkstatt/vergleich.py` | `ableiten(aufgabe, loesung)` macht aus den Unterschieden die Prüfpunkte. `pruefen(pruefpunkte, loesung, abgabe)` prüft eine Abgabe, inkl. Prüfpunkt „Rest“. Toleranzen in `gleich()`. |
| `werkstatt/hilfen.py` | **Alle Texte** für Lernende: Aufgabensätze, Zustände, Hilfen (Weg in Word, Schritte, Tastenkürzel), Kategorien, Lob. |
| `werkstatt/aufgaben.py` | Katalog: liest Aufgabenordner, wendet Trainer-Einstellungen an, legt neue Aufgaben an. |
| `werkstatt/lernstand.py` | Datenbank: Lernende, Anmeldung, Versuche, Hilfe, Stufen-Freischaltung, Sterne, Können. |
| `werkstatt/vorschau.py` | Zeigt ein Dokument vereinfacht als HTML (mit Markierungen). |
| `werkstatt/app.py` | Alle Seiten und Abläufe (Flask). |
| `werkstatt/docx_bauer.py` | Erzeugt .docx-Dateien aus einer kurzen Beschreibung (für Standardaufgaben und Tests). |
| `werkstatt/standardaufgaben.py` | Die 24 Standardaufgaben. |

### Wie die Prüfung funktioniert

1. Absätze von Aufgabe und Lösung werden über ihren Text einander zugeordnet
   (`difflib`). Leere Absätze werden ignoriert.
2. Innerhalb zugeordneter Absätze werden die Zeichen zugeordnet.
3. Jede Eigenschaft, die sich unterscheidet, wird ein Prüfpunkt. Benachbarte
   Zeichen und Absätze mit derselben Änderung werden zusammengefasst.
4. Folgen einer geänderten Formatvorlage (z. B. Schriftgröße der Überschrift)
   werden nicht extra gefordert. Dasselbe gilt für Einzüge einer neuen Liste.
5. Beim Prüfen wird die Abgabe genauso der Lösung zugeordnet. Jeder Prüfpunkt
   wird einzeln bewertet. Der Punkt „Rest“ vergleicht alles Übrige mit der Lösung.
6. Ergebnis: Punkte = Anteil richtiger Prüfpunkte, bestanden = alle richtig.

Die Prüfpunkte werden beim Laden der Aufgabe berechnet und im Speicher gehalten.
In der Datenbank stehen nur die Trainer-Einstellungen (welche Punkte aus sind).

### Datenbank (`lernstand.db`)

| Tabelle | Inhalt |
|---|---|
| `lernende` | id, name, bild, code (z. B. `1-4-7`), stufe_manuell, aktiv, Sperre |
| `versuche` | Person, Aufgaben-Id, Zeit, Punkte, bestanden, Hilfe-Stufe, Ergebnis (JSON), Dateipfad |
| `hilfe_nutzung` | höchste genutzte Hilfe-Stufe je Person und Aufgabe |
| `aufgaben_einstellungen` | Trainer-Einstellungen je Aufgabe (JSON: titel, stufe, anleitung, aktiv, aus) |
| `einstellungen` | Trainer-Passwort (Hash), Sitzungsschlüssel |

**Wichtig:** Versuche hängen an der **Aufgaben-Id**. Die Id einer Aufgabe darf
sich nie ändern (Standardaufgaben: `std-01-fett` usw.).

## B8. Häufige Anpassungen

### Einstellungen im Code

| Was | Wo |
|---|---|
| Aufgaben bis zur nächsten Stufe (3) | `lernstand.py` → `FREISCHALTEN_AB` |
| Sperre nach falschen Codes (5×, 1 min) | `lernstand.py` → `SPERRE_NACH`, `SPERRE_MINUTEN` |
| Bilder für den Code, Avatare | `lernstand.py` → `CODE_BILDER`, `CODE_NAMEN`, `AVATARE`. Achtung: Wer die Reihenfolge der Code-Bilder ändert, macht alle bisherigen Codes ungültig. |
| Sterne-Regel | `lernstand.py` → `Lernstand.stand()` |
| Auto-Abmeldung (45 min / 3 h), max. Dateigröße (20 MB) | `app.py` → `LERNENDE_ABMELDEN_NACH`, `TRAINER_ABMELDEN_NACH`, `MAX_DATEI` |
| Toleranzen (Größe, Einzug, Farbe …) | `vergleich.py` → `gleich()` |
| Texte, Hilfen, Tastenkürzel, Lob | `hilfen.py` |
| Kategorien und ihre Grundschwierigkeit | `hilfen.py` → `KATEGORIEN` |
| automatische Stufen-Schätzung | `vergleich.py` → `stufe_schaetzen()` |
| Aussehen | `static/style.css`, `templates/` |

Nach jeder Änderung: Tests laufen lassen (B9) und Word-Werkstatt neu starten.

### Neue Standardaufgabe

In `werkstatt/standardaufgaben.py` eine Aufgabe ergänzen:

```python
aufgabe(25, "einladung", "Eine Einladung gestalten", 3,
        "Einleitung für die Lernenden.",
        Doc([P("Einladung"), P("Am Samstag feiern wir.")]),                       # Aufgabe
        Doc([P("Einladung", ausrichtung="center", fmt={"fett": True, "groesse": 20}),
             P("Am Samstag feiern wir.")]))                                     # Lösung
```

Möglichkeiten von `P(...)`: `stil="berschrift1"`, `ausrichtung="center|right|both"`,
`liste="punkte|zahlen"`, `ebene`, `zeilenabstand=1.5`, `abstand_vor`/`abstand_nach`
(pt), `einzug_links`/`einzug_erste` (Twips, 567 = 1 cm), `seitenumbruch_davor=True`,
`fmt={...}` für den ganzen Absatz oder Text-Stücke als Liste
`[("normal ", {}), ("fett", {"fett": True})]`.
`Doc(...)` kann zusätzlich `kopf`, `fuss`, `fuss_seitenzahl`, `quer`,
`raender=(oben, unten, links, rechts)` und `spalten`. Tabellen: `Tabelle([["A", "B"], ["", ""]])`.

Dann erzeugen und testen:

```bash
python -m werkstatt.standardaufgaben
python -m pytest tests
```

Nummer und Schlüssel ergeben die Id (`std-25-einladung`). Bestehende Ids nie
umbenennen.

### Neue Eigenschaft prüfen (z. B. Zeichenabstand)

1. **`docx_model.py`**: Name in `ZEICHEN_EIGENSCHAFTEN` bzw. `ABSATZ_EIGENSCHAFTEN`
   und Standardwert in `STANDARD_ZEICHEN` bzw. `STANDARD_ABSATZ` eintragen.
   Das XML-Element in `rpr_anwenden()` bzw. `ppr_anwenden()` auslesen.
2. **`vergleich.py`**: falls nötig eine Toleranz in `gleich()`. Ableiten, Prüfen
   und „Rest“ laufen automatisch über alle Eigenschaften.
3. **`hilfen.py`**: Eintrag in `EIGENSCHAFT_KATEGORIE`, Text in `zustand()` und
   `aufgabe_text()`, Hilfe in `HILFE`.
4. **`vorschau.py`**: optional die Darstellung (CSS).
5. **`docx_bauer.py`** + **Test** in `tests/test_vergleich.py`.

Eigenschaften der ganzen Seite (wie Querformat) stehen in `vergleich.py` in
`_dokument_unterschiede()`, `_Pruefung.dokument()`, `_doc_fund()` und
`DOKUMENT_EIGENSCHAFTEN`.

### Word-Vorlage

`werkstatt/vorlage/` enthält die Teile einer mit Word 365 gespeicherten Datei
(Formatvorlagen, Design, Einstellungen). Daraus baut `docx_bauer.py` die
Standardaufgaben. Wer sie gegen eine andere Word-Datei tauscht (alle Teile außer
`word/document.xml`), muss die Standardaufgaben neu erzeugen und die Tests laufen
lassen. Formatvorlagen-Ids wie `berschrift1` stammen aus dieser Vorlage.

## B9. Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

* `tests/test_vergleich.py`: Prüflogik mit nachgestellten Abgaben (richtig,
  vergessen, zu viel formatiert, Tippfehler, andere Listen-Definition, Querformat,
  Seitenzahl wie von Word eingefügt …)
* `tests/test_app.py`: ganzer Ablauf im Browser-Ersatz (Trainer, Anmeldung,
  Abgabe, Stufen, Export)
* `tests/word_dateien/`: echte, mit Word gespeicherte Dateien

Tipp: Kommt aus der Praxis eine Abgabe, die falsch bewertet wird, die Datei
(mit Aufgabe und Lösung) nach `tests/word_dateien/` legen und einen Test dazu
schreiben, bevor man die Prüfung ändert.

## B10. Bekannte Grenzen und Ideen

* Aufgaben werden heruntergeladen und wieder hochgeladen. Direktes Öffnen und
  Speichern in Word (WebDAV) wäre bequemer, ist aber nicht eingebaut.
* Unter den Standardaufgaben fehlt eine Bild-Aufgabe. Geprüft werden Bilder
  aber schon (Anzahl).
* Dateien, die mit LibreOffice statt Word gespeichert wurden, werden fast immer
  richtig bewertet. Nach einem Seitenumbruch setzt LibreOffice aber den Abstand vor
  dem Absatz auf 0. Das meldet der Punkt „Rest“ als Unterschied.
* Mindestens Python 3.10. Im Code deshalb keine Neuerungen aus 3.11+ verwenden
  (z. B. keinen Backslash in einem f-String-Ausdruck).
