# Word-Werkstatt

**A self-hosted learning platform for Microsoft Word basics, built for young people with learning difficulties.**

Learners download a Word exercise, work on it in the real Microsoft Word and upload the file again.
Word-Werkstatt ("Word workshop") checks the document immediately, shows what is already correct and
what is still missing, offers step-by-step help and keeps track of each learner's progress.

*Deutsche Version: [README.de.md](README.de.md)*

* Runs on **one PC** in the local network. Learners only need a browser and Word, nothing is installed on their PCs.
* **Login with pictures** instead of passwords: each learner taps 3 pictures in a fixed order.
* Trainers create new exercises from **just two Word files** (exercise + solution). The program works out the checks by itself, no rules need to be written.
* **24 built-in exercises** in 5 levels, from bold text to a job application letter.
* Python + Flask + SQLite, no database server, no build step. Runs on Windows or in Docker.

> **Note:** The user interface is in **German**. In this README, buttons and messages are quoted
> in German, with the English meaning in brackets.

This guide has two parts:

* **[Part A – Using Word-Werkstatt](#part-a--using-word-werkstatt)**: for everyone who works with it.
  How to start it, how learners log in, how exercises are done and how to create good new exercises.
* **[Part B – Maintenance and development](#part-b--maintenance-and-development)**: for the person
  who looks after the system. Installation, backups, updates, troubleshooting and how to extend the program.

---

# Part A – Using Word-Werkstatt

## A1. How it works

```
 Server PC (Word-Werkstatt runs here)           Learner PC (guest account)
 ┌─────────────────────────────┐                ┌───────────────────────────┐
 │ program window stays open   │  ◄── browser ──│ name + picture code       │
 │ stores everything centrally │                │ get exercise → Word       │
 │                             │  ── check ────►│ upload file → result      │
 └─────────────────────────────┘                └───────────────────────────┘
```

* Word-Werkstatt runs on **one** PC in the network, the **server PC**.
* Nothing is installed on the **learner PCs**. They only need a browser (preferably
  **Microsoft Edge**) and **Word**.
* Everything is stored on the server PC, so nothing is lost when someone logs out of a guest account.

There are two roles:

| Role | What they do | Where |
|---|---|---|
| **Learners** (Lernende) | do exercises | start page, e.g. `http://192.168.1.20:8080` |
| **Trainer** | add learners, view progress, manage exercises | `…:8080/trainer` |

## A2. Starting

### Every day before class

1. On the server PC, double-click **`start.bat`** in the `WordWerkstatt` folder.
2. A black console window opens and shows, for example:
   ```
   Word-Werkstatt läuft.
   Auf diesem PC:        http://localhost:8080
   Auf den Schüler-PCs:  http://192.168.1.20:8080
   ```
   ("Word-Werkstatt is running. On this PC: … On the learner PCs: …")
3. **Keep the window open** as long as people are working. Closing it stops Word-Werkstatt.
4. On the learner PCs, open the address shown under "Auf den Schüler-PCs" in the browser.
   Tip: save it as a favourite in the favourites bar.

After class, simply close the window.

> If the address changes from day to day, the server PC has no fixed IP address.
> See [B4](#b4-permanent-operation-fixed-address-autostart).

### The very first start

* Python must be installed (see [B2](#b2-installation)).
* The first start takes a bit longer because the program sets itself up. This needs internet access.
* Windows may ask about the firewall: **allow "Private networks"**. Otherwise the learner PCs cannot open the page.
* Right afterwards, open `http://localhost:8080/trainer` on the server PC and set the
  **trainer password** (at least 6 characters). Whoever sets the password first becomes the trainer, so do it straight away.

## A3. Adding learners (trainer)

1. Open `…/trainer` and log in. The start page has a **Trainer** button in the top right corner.
2. **👥 Lernende** (Learners) → "Neue Person anlegen" (Add new person):
   * **Vorname** (first name): shown like this on the login page. Use first names only. If two
     people have the same first name, add the initial of the last name (e.g. "Lena M.").
   * **Bild** (picture): an animal or symbol. People recognise it faster than their name.
   * **Bild-Code** (picture code): 3 pictures in a fixed order. A random code is already pre-selected.
   * Only tick **Ohne Bild-Code** (without picture code) if someone really cannot remember a code.
     Then anyone can work under this name.
3. After saving, the person's page opens. It contains a **login card** with name and code.
   Print it with **🖨 Drucken** (Print) and give it to the person.

The code can be looked up or changed on the person's page at any time.

## A4. Logging in and out (learners)

1. Open the Word-Werkstatt address in the browser.
2. Tap **your own name**.
3. Tap the **3 pictures** in the correct order. After the third picture you are logged in automatically.
   * Wrong picture? **⌫ Ein Bild zurück** (one picture back).
   * Wrong name? **Das bin ich nicht** (That's not me).
   * After 5 wrong attempts the name is locked for 1 minute.
4. When finished, **always click "Abmelden 👋" (Log out) in the top right corner**. This matters
   because several people share one PC.

If someone forgets to log out, Word-Werkstatt logs them out automatically after **45 minutes** of inactivity.

## A5. Doing an exercise (learners)

### The start page

* At the top, in large letters: **"Deine nächste Aufgabe"** (Your next exercise) with the button
  **Los geht's ▶** (Let's go). This is always the easiest way to continue.
* Below that are all exercises, sorted by **level 1 to 5**:
  📝 new · 🔸 started · ✅ done (with stars) · 🔒 still locked
* At the bottom: **"Das kannst du schon"** (What you can already do), one bar per skill area
  (font, lists, tables …).

### The exercise page – 4 steps

| Step | What to do |
|---|---|
| **1 Open the exercise** | Click **📄 Aufgabe in Word öffnen** (Open exercise in Word). In Edge the download appears at the top right, click **Datei öffnen** (Open file). If Word shows a yellow "Protected View" bar, click **Enable Editing**. |
| **2 What you need to do** | Work through the list. 🔊 reads each item aloud. |
| **3 Save in Word** | Press **Ctrl + S**. Without saving, the changes are not in the file! |
| **4 Hand in the file** | Drag the file into the dashed box **or** click the box and pick the file. It is in the **Downloads** folder and is called "*exercise title* - *first name*.docx". |

Word may stay open.

### The result

* Everything correct: 🎉, confetti and stars. Then **Nächste Aufgabe ▶** (Next exercise).
* Not everything correct yet: each item shows ✅ (correct) or 🔸 (not yet).
  Below it, it says exactly what is wrong and where to find the function in Word.
  Under **"Deine Datei"** (Your file) the wrong parts are **highlighted in orange**.
* Then go back to Word (the file is still open), fix it, press **Ctrl + S** and hand it in again with
  **🔁 Verbessern und nochmal abgeben** (Improve and hand in again).

Files can be handed in as often as needed. For the stars, the first passed attempt counts.

### Messages that may appear when handing in

| Message | Meaning |
|---|---|
| "In dieser Datei hat sich noch nichts verändert" (Nothing has changed in this file) | Usually the file was not saved in Word. Ctrl + S, then hand in again. |
| "Diese Datei passt nicht zu dieser Aufgabe" (This file doesn't match this exercise) | The file of a different exercise was picked. Check the file name. |
| "Das ist eine versteckte Hilfsdatei von Word" (This is a hidden Word helper file) | A file starting with `~$` was picked. Choose the real file. |
| "Das ist eine alte Word-Datei (.doc)" (This is an old Word file) | In Word, use "Save As → Word Document (.docx)". |
| "Die Seite war zu lange offen" (The page was open too long) | Reload the page with **F5** and hand in again. |

### Getting help

At the bottom of every exercise page there is **🙋 Brauchst du Hilfe?** (Need help?) with three levels:

1. **👀 So soll es aussehen** (This is how it should look): a preview of the finished solution
2. **🧭 Wo finde ich das?** (Where do I find it?): the path in Word, e.g. *Home → Font → button B*
3. **👣 Schritt für Schritt** (Step by step): detailed instructions including keyboard shortcuts

Using help is allowed and encouraged. The trainer can see which help was used.

### Stars and levels

| Stars | When |
|---|---|
| ★★★ | passed on the first attempt without help (only looking at the preview does not count as help) |
| ★★ | passed without help **or** on the first attempt |
| ★ | passed |

The next level unlocks once **3 exercises** of the previous level are passed.
If a level has fewer than 3 exercises, all of them must be passed.

## A6. Viewing progress (trainer)

### 📊 Fortschritt (Progress)

A table with all learners (rows) and all exercises (columns):

* **✅★★** passed, with stars
* **60 %** attempted, best result
* **·** not attempted yet
* **🔒** level not unlocked for this person yet

Hovering over a cell shows the attempts and the help used.

**⬇ Alle Versuche als Excel-Liste (CSV)** (All attempts as Excel list) downloads a list of all attempts
(name, exercise, time, result, help, open items). The file opens directly in Excel.

### A learner's page (click on the name)

* **Stand** (Status): passed exercises, stars, unlocked level, skills by area
* **Alle Versuche** (All attempts): with time, result, help used and open items. **Ansehen** (View)
  shows the feedback and the highlighted file. **Datei** (File) downloads the submitted Word file.
* **Change name and picture**, **change picture code** (this also removes a lock)
* **Unlock a level manually**: for people who already have some experience
* **Ausblenden** (Hide): the person no longer appears on the login page, but their progress is kept.
* **Löschen** (Delete): permanently removes the person with all attempts and submitted files.
  To confirm, you have to type "löschen".

## A7. Creating new exercises (trainer)

Word-Werkstatt needs only **two Word files** per exercise:

* **Aufgabe.docx** (exercise): what the learners start with
* **Lösung.docx** (solution): what it should look like at the end

The program compares both files and turns every difference into an item on the
"Das musst du machen" (What you need to do) list, for example:

* *Make "Bello" bold.*
* *Set the font size of "Invitation" to 20.*
* *Turn the lines from "Bread" to "Cheese" into a bulleted list.*

No rules need to be written.

### Step by step

1. Write the text in Word and save it as **Aufgabe.docx**.
2. Edit **exactly this file** in Word until it is correct. Then save it with
   **File → Save As** as **Lösung.docx**.
3. In the trainer area: **📝 Aufgaben → ➕ Neue Aufgabe hochladen** (Exercises → Upload new exercise)
   * **Titel** (title): seen by the learners, short and clear ("Design an invitation")
   * select both files
   * **Einleitung** (introduction, optional): 1–2 sentences in plain language about what it is about
   * **Stufe** (level): "automatisch schätzen" (estimate automatically) or choose yourself
4. The exercise page opens. **Check the "Das ist zu tun" (To do) list** (see below).
5. Test it with **Ausprobieren** (Try it out, see below).

### What matters

**1. Always make the solution from the exercise, never retype it.**
Every difference becomes an item on the list, even a forgotten full stop or an extra space.
So always open Aufgabe.docx, change it and save it under a new name.

**2. Little at a time.**
A good exercise practises one thing or a few. Three small exercises are better than one big one.
From about 8 items it becomes too much for many learners.

**3. Choose unique spots.**
If "Bello" should become bold and "Bello" appears twice in the paragraph, the program adds the sentence
("Make "Bello" in "His name is Bello." bold."). It is clearer if the word appears only once.

**4. Work the way the learners should work.**
* Only create headings with **styles** (Home → Styles) if that is exactly what is being practised.
  Then the style is checked as well, and a heading that was only made bold and large by hand does not count.
* Create lists with the **Bullets** or **Numbering** buttons.
* Otherwise only the **final look** of the text counts. Whether someone makes text bold with the button,
  the shortcut or a style does not matter.

**5. Use clear colours.**
Colours are compared by colour family: red and dark red both count as "red". An exercise
"light blue instead of blue" therefore does not work. Best use the standard colours in the bottom
row of the colour picker (red, yellow, green, blue …).

**6. These things are not errors.**
* extra or missing **empty lines**
* small deviations: font size ±0.25 pt, indents ±0.05 cm, spacing ±1 pt, page margins ±0.1 cm
* upper/lower case in the **name** of a font

Exercises that target exactly these things will therefore not work.

**7. What can be checked.**

| Area | What is checked |
|---|---|
| Characters | font, font size, bold, italic, underline (incl. line style), strikethrough, colour, highlight, superscript/subscript, all caps, small caps |
| Paragraphs | style, alignment, left/right/first-line indent, spacing before/after, line spacing, bullets/numbering, list level |
| Text | changed words (typos), new lines, deleted lines |
| Page | portrait/landscape, margins, columns, page breaks |
| Header/footer | text in header and footer, page number |
| Tables | number of rows × columns, text in the cells |
| Pictures | number of pictures |

**8. What is not checked (yet).**
Borders and shading, table design and cell colours, size and position of pictures, text boxes and
shapes, hyperlinks, comments, table of contents, tab stops, character spacing, fields other than the
page number. With several sections, only the page setup of the first section counts. These things can
be part of an exercise, they are just not checked.

### Checking the "Das ist zu tun" list

On the exercise page, every difference found is listed as an item with a checkbox.

* **Untick** = this item is neither checked nor shown. Use this to remove differences that were created by accident.
* The last item **"Der Rest bleibt genau so, wie er war"** (Everything else stays exactly as it was)
  checks that nothing else was changed. This catches someone making the whole sentence bold instead of
  one word, or adding a typo. **Normally leave it switched on.**
* If an item appears that was not intended, the solution file is usually not quite right. Then it is
  better to fix the solution and upload it again under **Dateien ersetzen** (Replace files).
* Below: change **title, introduction, level** and **Sichtbar für Lernende** (visible to learners).
  Don't forget to click **Speichern** (Save).

### Trying it out

Under **Ausprobieren** you upload an edited file and see the feedback the learners would get.
Nothing is saved. Recommendation:

1. upload the **solution** once → must give **100 %**
2. upload a **deliberately wrong** file once → are the messages understandable?

Further down, the page shows **exercise** and **solution** side by side as a preview.
The preview is simplified and does not look exactly like Word.

### Changing, disabling, deleting exercises

* **Dateien ersetzen** (Replace files, own exercises only): the check items are recalculated, items that
  were switched off are switched on again. Existing attempts are kept.
* **Disable** (Sichtbar für Lernende: nein): the exercise disappears for learners, progress is kept.
* **Löschen** (Delete, own exercises only): the folder is moved to `daten/papierkorb` (recycle bin).
* **Built-in exercises** cannot be changed or deleted, only disabled. For your own variant: download
  Aufgabe.docx and Lösung.docx (links at the top of the page), adapt them and upload them as a new exercise.

Note: disabling exercises also changes how many exercises a level has. This affects when the next level unlocks.

### Many exercises at once: copy folders

Instead of uploading, you can copy a folder directly into `daten\aufgaben\`. It contains:

* a file whose name starts with **Aufgabe** (e.g. `Aufgabe.docx`)
* a file whose name starts with **Lösung** or **Loesung**
* optionally an **`aufgabe.json`**:
  ```json
  {
    "id": "brief-einladung",
    "titel": "Eine Einladung gestalten",
    "stufe": 3,
    "anleitung": "Kurzer Text für die Lernenden.",
    "reihenfolge": 10
  }
  ```
  (`titel` = title, `stufe` = level, `anleitung` = introduction for learners, `reihenfolge` = sort order)

The exercise appears after a few seconds. Folders whose names start with `_` are skipped.

**Important:** Without `"id"` the folder name is used as the identifier. If such a folder is renamed
later, the existing attempts are no longer linked to the exercise. So always set an `"id"`, or never
rename the folder.

## A8. Built-in exercises

24 built-in exercises in 5 levels:

| Level | Content |
|---|---|
| 1 | bold, italic, underline, font size, centre |
| 2 | font, colour, highlight, right-align, fix typos, bold + italic |
| 3 | bullets, numbering, headings with styles, line spacing + justify, design a heading, superscript/subscript |
| 4 | insert a table, landscape + margins, header + page number, indents |
| 5 | design a job application, design a poster, two-page text with page break |

---

# Part B – Maintenance and development

## B1. Architecture

* **Python web application** (Flask), served by `waitress`
* **SQLite database** for learners, attempts and settings: a single file, no database server
* Word files are read with the Python standard library only (zip + XML).
  Word does **not** need to be installed on the server PC.
* User interface: HTML templates (Jinja), one CSS file and one JavaScript file, no build step

### Folders

```
WordWerkstatt/
├─ start.bat              Windows launcher (sets up .venv on first run)
├─ starten.py             actual entry point (port, data folder)
├─ requirements.txt       required packages (flask, waitress)
├─ Dockerfile, docker-compose.yml
├─ werkstatt/             program code (see B7)
│  └─ vorlage/            parts of a real Word 365 file (for the built-in exercises)
├─ standardaufgaben/      24 built-in exercises (generated, see B8)
├─ templates/             HTML pages
├─ static/                style.css, app.js
├─ tests/                 automated tests
├─ .venv/                 Python environment (created by start.bat, can be deleted)
└─ daten/                 ALL user data – see B3 (not in the repository)
```

## B2. Installation

### Windows

1. Install **Python 3.10 or newer** from https://www.python.org/downloads/.
   In the first installer window, tick **"Add python.exe to PATH"**.
2. Copy the `WordWerkstatt` folder to the server PC, e.g. to `C:\WordWerkstatt`.
   Preferably not on the desktop or in a OneDrive folder, because OneDrive syncing can interfere with the database.
3. Double-click `start.bat`. On the first run, `.venv` is created and `flask`/`waitress` are downloaded.

Different port: `start.bat --port 9000`
Different data folder: `start.bat --daten D:\WW-Daten`

### Linux with Docker

```bash
docker compose up -d --build      # port 8080, data in ./daten
docker compose logs -f            # view output
```

In `docker-compose.yml`, set `WORDWERKSTATT_ADRESSE` to the address the learner PCs should use
(e.g. `http://192.168.1.20:8080`). Inside a container the program cannot detect this address by itself.

### Without the script (e.g. for development)

```bash
python -m venv .venv
.venv/bin/pip install -r requirements-dev.txt     # Windows: .venv\Scripts\pip
.venv/bin/python starten.py --port 8080 --daten ./daten
```

Instead of `--daten` and `--port` you can also use the environment variables
`WORDWERKSTATT_DATEN` and `PORT`.

## B3. Data and backups

All user data is stored in the **`daten/`** folder:

| What | Where |
|---|---|
| learners, attempts, help usage, exercise settings, trainer password | `daten/lernstand.db` (+ `lernstand.db-wal`, `lernstand.db-shm`) |
| submitted Word files | `daten/abgaben/<learner-no>/<exercise-id>/<timestamp>.docx` |
| own exercises | `daten/aufgaben/<folder>/` |
| deleted exercises | `daten/papierkorb/` |

### Backup

* **Copy the whole `daten` folder**, ideally while Word-Werkstatt is stopped (window closed).
  If it is running, make sure to copy all three `lernstand.db*` files.
* Recommendation: weekly, and always before an update.
* **Restore**: stop Word-Werkstatt, replace `daten` with the backup, start again.

### Privacy

* Stored data: first name, picture, picture code, all attempts and the submitted files.
  The data never leaves the server PC.
* The **picture code** is stored in readable form in the database, so the trainer can look it up.
  It prevents mix-ups on shared PCs, it does not protect against attacks.
* Word-Werkstatt is meant **for the internal network only** and must not be exposed to the internet
  (no port forwarding on the router).
* When a person leaves the organisation: **delete** them in the trainer area. This also removes their
  files in `daten/abgaben`.

## B4. Permanent operation: fixed address, autostart

**Fixed address:** so that the favourites on the learner PCs keep working, the server PC should always
have the same IP address. The easiest way is a "DHCP reservation" for the server PC on the router.

**Autostart on Windows:**
* Simple: put a shortcut to `start.bat` into the startup folder
  (Windows key + R → `shell:startup` → drag the shortcut in). Starts as soon as someone logs in on the server PC.
* Without login: create a task "At system startup" in the **Task Scheduler** that runs
  `C:\WordWerkstatt\.venv\Scripts\python.exe` with the argument `C:\WordWerkstatt\starten.py`
  (Start in: `C:\WordWerkstatt`).

**Docker:** `restart: unless-stopped` is already set.

## B5. Installing an update

1. Stop Word-Werkstatt.
2. **Back up `daten`** (B3).
3. Replace all program files with the new version, **except `daten/`**.
   If you use `start.bat`, also delete `.venv/`, so new packages are installed on the next start.
4. Start. Database, submissions and own exercises in `daten/` are used as before.

## B6. Troubleshooting

| Problem | Solution |
|---|---|
| Learner PCs cannot reach the page | Is the window running? Is the address correct (it can change after a restart)? Windows Firewall: allow Python for "Private networks". If the network is set to "Public" in Windows, change it to "Private". |
| "Python ist nicht installiert" (Python is not installed) | Install Python, tick "Add python.exe to PATH", log in to Windows again. |
| "Die Einrichtung hat nicht geklappt" (Setup failed) | Check the internet connection, delete the `.venv` folder, start again. |
| Window closes immediately or "address already in use" | The port is in use (is Word-Werkstatt already running?). Otherwise `start.bat --port 8081`. |
| Trainer password forgotten | Stop Word-Werkstatt, open a command prompt in the `WordWerkstatt` folder and run: `.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('daten/lernstand.db'); c.execute('DELETE FROM einstellungen WHERE schluessel=?', ('trainer_hash',)); c.commit()"`. The next visit to `/trainer` asks for a new password. |
| Learner is locked (too many wrong codes) | Wait 1 minute or save a new picture code in the trainer area. |
| An exercise shows "⚠ Datei kann nicht gelesen werden" (file cannot be read) | The file is damaged or not a .docx. Open it in Word, save it again as .docx, replace it. |
| "Aufgabe und Lösung sind gleich" (exercise and solution are identical) | The change is missing in the solution or was not saved. |
| Error messages in general | They appear in the server's black console window. There is no separate log file. |

To reset all settings of one exercise (title, level, disabled items): delete the row with that
exercise id from the `aufgaben_einstellungen` table in the database.

## B7. Program code

Code identifiers and comments are in German. Overview:

| File | Purpose |
|---|---|
| `werkstatt/docx_model.py` | Reads a .docx and determines the **effective formatting** of every character and paragraph (cascade: document defaults → paragraph style with `basedOn` chain → list level → character style → direct formatting, incl. theme fonts). Also tables, sections, header/footer, fields, pictures. |
| `werkstatt/vergleich.py` | `ableiten(aufgabe, loesung)` ("derive") turns the differences into check items. `pruefen(pruefpunkte, loesung, abgabe)` ("check") evaluates a submission, incl. the "rest" item. Tolerances in `gleich()`. |
| `werkstatt/hilfen.py` | **All texts** for learners: task sentences, states, help (path in Word, steps, shortcuts), categories, praise. |
| `werkstatt/aufgaben.py` | Catalogue: reads exercise folders, applies trainer settings, creates new exercises. |
| `werkstatt/lernstand.py` | Database: learners, login, attempts, help, level unlocking, stars, skills. |
| `werkstatt/vorschau.py` | Renders a document as simplified HTML (with highlights). |
| `werkstatt/app.py` | All pages and flows (Flask). |
| `werkstatt/docx_bauer.py` | Builds .docx files from a short description (for built-in exercises and tests). |
| `werkstatt/standardaufgaben.py` | The 24 built-in exercises. |

### How the checking works

1. Paragraphs of exercise and solution are matched by their text (`difflib`). Empty paragraphs are ignored.
2. Within matched paragraphs, the characters are matched.
3. Every property that differs becomes a check item. Neighbouring characters and paragraphs with the
   same change are merged.
4. Side effects of a changed style (e.g. the font size of a heading) are not required separately.
   The same applies to the indents of a new list.
5. When checking, the submission is matched to the solution in the same way. Each check item is
   evaluated on its own. The "rest" item compares everything else with the solution.
6. Result: score = share of correct check items, passed = all correct.

The check items are calculated when an exercise is loaded and kept in memory. The database only
stores the trainer settings (which items are switched off).

### Database (`lernstand.db`)

| Table | Content |
|---|---|
| `lernende` (learners) | id, name, picture, code (e.g. `1-4-7`), manual level, active, lock |
| `versuche` (attempts) | learner, exercise id, time, score, passed, help level, result (JSON), file path |
| `hilfe_nutzung` (help usage) | highest help level used per learner and exercise |
| `aufgaben_einstellungen` (exercise settings) | trainer settings per exercise (JSON: titel, stufe, anleitung, aktiv, aus) |
| `einstellungen` (settings) | trainer password (hash), session key |

**Important:** attempts are linked to the **exercise id**. The id of an exercise must never change
(built-in exercises: `std-01-fett` etc.).

## B8. Common customisations

### Settings in the code

| What | Where |
|---|---|
| exercises needed for the next level (3) | `lernstand.py` → `FREISCHALTEN_AB` |
| lock after wrong codes (5×, 1 min) | `lernstand.py` → `SPERRE_NACH`, `SPERRE_MINUTEN` |
| pictures for the code, avatars | `lernstand.py` → `CODE_BILDER`, `CODE_NAMEN`, `AVATARE`. Caution: changing the order of the code pictures invalidates all existing codes. |
| star rules | `lernstand.py` → `Lernstand.stand()` |
| auto logout (45 min / 3 h), max. file size (20 MB) | `app.py` → `LERNENDE_ABMELDEN_NACH`, `TRAINER_ABMELDEN_NACH`, `MAX_DATEI` |
| tolerances (size, indent, colour …) | `vergleich.py` → `gleich()` |
| texts, help, shortcuts, praise | `hilfen.py` |
| categories and their base difficulty | `hilfen.py` → `KATEGORIEN` |
| automatic level estimate | `vergleich.py` → `stufe_schaetzen()` |
| look and feel | `static/style.css`, `templates/` |

After every change: run the tests (B9) and restart Word-Werkstatt.

### New built-in exercise

Add an exercise in `werkstatt/standardaufgaben.py`:

```python
aufgabe(25, "einladung", "Eine Einladung gestalten", 3,
        "Einleitung für die Lernenden.",
        Doc([P("Einladung"), P("Am Samstag feiern wir.")]),                       # exercise
        Doc([P("Einladung", ausrichtung="center", fmt={"fett": True, "groesse": 20}),
             P("Am Samstag feiern wir.")]))                                     # solution
```

Options for `P(...)`: `stil="berschrift1"`, `ausrichtung="center|right|both"`,
`liste="punkte|zahlen"`, `ebene`, `zeilenabstand=1.5`, `abstand_vor`/`abstand_nach`
(pt), `einzug_links`/`einzug_erste` (twips, 567 = 1 cm), `seitenumbruch_davor=True`,
`fmt={...}` for the whole paragraph, or text runs as a list
`[("normal ", {}), ("fett", {"fett": True})]`.
`Doc(...)` additionally accepts `kopf`, `fuss`, `fuss_seitenzahl`, `quer`,
`raender=(top, bottom, left, right)` and `spalten`. Tables: `Tabelle([["A", "B"], ["", ""]])`.

Then generate and test:

```bash
python -m werkstatt.standardaufgaben
python -m pytest tests
```

Number and key make up the id (`std-25-einladung`). Never rename existing ids.

### Checking a new property (e.g. character spacing)

1. **`docx_model.py`**: add the name to `ZEICHEN_EIGENSCHAFTEN` or `ABSATZ_EIGENSCHAFTEN`
   and the default value to `STANDARD_ZEICHEN` or `STANDARD_ABSATZ`.
   Read the XML element in `rpr_anwenden()` or `ppr_anwenden()`.
2. **`vergleich.py`**: add a tolerance in `gleich()` if needed. Deriving, checking and the "rest" item
   automatically cover all properties.
3. **`hilfen.py`**: entry in `EIGENSCHAFT_KATEGORIE`, text in `zustand()` and `aufgabe_text()`, help in `HILFE`.
4. **`vorschau.py`**: optionally the rendering (CSS).
5. **`docx_bauer.py`** + a **test** in `tests/test_vergleich.py`.

Page-wide properties (like landscape) are handled in `vergleich.py` in
`_dokument_unterschiede()`, `_Pruefung.dokument()`, `_doc_fund()` and `DOKUMENT_EIGENSCHAFTEN`.

### Word template

`werkstatt/vorlage/` contains the parts of a file saved with Word 365 (styles, theme, settings).
`docx_bauer.py` uses them to build the built-in exercises. If you replace them with another Word file
(all parts except `word/document.xml`), regenerate the built-in exercises and run the tests.
Style ids like `berschrift1` come from this template.

## B9. Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

* `tests/test_vergleich.py`: checking logic with simulated submissions (correct, forgotten,
  over-formatted, typo, different list definition, landscape, page number inserted by Word …)
* `tests/test_app.py`: complete flow with the Flask test client (trainer, login, submission, levels, export)
* `tests/word_dateien/`: real files saved with Word

Tip: if a real submission is graded incorrectly, put the file (with exercise and solution) into
`tests/word_dateien/` and write a test for it before changing the checking logic.

## B10. Known limitations and ideas

* Exercises are downloaded and uploaded again. Opening and saving directly in Word (WebDAV) would be
  more convenient, but is not built in.
* None of the built-in exercises uses pictures yet, although pictures are already checked (count).
* Files saved with LibreOffice instead of Word are almost always graded correctly. However, after a page
  break LibreOffice sets the spacing before the paragraph to 0. The "rest" item reports this as a difference.
* Requires Python 3.10 or newer. Therefore don't use features from 3.11+ in the code
  (e.g. no backslash inside an f-string expression).
