# Präsentation Word-Werkstatt (LaTeX)

Die Präsentation ist reiner Text-Code. Jede Folie und jede Grafik kann in einem
Texteditor geändert werden.

## Dateien

| Datei / Ordner | Inhalt |
|---|---|
| `wordwerkstatt-praesentation.tex` | alle Folien (eine Folie = ein `\begin{frame} … \end{frame}`) |
| `aufbauwerk-stil.sty` | Aussehen: Farben, Schriften, Folienvorlage, Grafik-Bausteine |
| `bilder/` | Bildschirmfotos der Word-Werkstatt |
| `schrift/` | Schriften Inter und Archivo Black (frei nutzbar, Lizenzen liegen dabei) |
| `wordwerkstatt-praesentation.pdf` | fertige Präsentation |

## Übersetzen (PDF erzeugen)

**Mit XeLaTeX**, damit die Schriften aus dem Ordner `schrift/` geladen werden.

* **Overleaf:** Ordner als ZIP hochladen (Neues Projekt → Projekt hochladen),
  dann Menü → Einstellungen → Compiler: **XeLaTeX**.
* **Am PC (MiKTeX oder TeX Live):**
  `xelatex wordwerkstatt-praesentation.tex` (zweimal ausführen)
* **TeXstudio:** Optionen → Erzeugen → Standard-Compiler: XeLaTeX.

## Ändern

* **Text:** direkt in der `.tex`-Datei ändern.
* **Grafiken:** Die Grafiken sind mit TikZ gezeichnet. Koordinaten in cm, die
  Folienmitte ist `(0,0)`; links ist `x = -7`, rechts `x = 7`, unten `y = -3`,
  oben `y = 2.5`. Beispiel: `\node[terrakasten] at (2,1) {Text};`
* **Fertige Bausteine** (in `aufbauwerk-stil.sty`):
  * Kästen: `kasten`, `terrakasten`, `dunkelkasten`, `hellkasten`, `randkasten`
  * Pfeile: `pfeil`, `doppelpfeil`, `duennpfeil`
  * Nummer im Kreis: `nummer`, `nummerdunkel`
  * Symbole: `\pic at (x,y) {bildschirm};` – ebenso `server`, `dokument`,
    `ordner`, `person`, `datenbank`, `schloss`, `haken`, `wolke`, `lautsprecher`,
    `stern`. Farbe wählbar, z. B. `{dokument=terra}`. Größe mit `[scale=0.7]`.
  * Bildschirmfoto mit Rahmen: `\bildschirmfoto{6cm}{bilder/datei.png}`
* **Farben:** oben in `aufbauwerk-stil.sty` (`terra`, `terrahell`, `tinte`, `creme` …).
* **Neue Folie:** einen bestehenden Folien-Block kopieren und anpassen.
* **Folie mit orangem Hintergrund:** `\begin{terrafolie} … \end{terrafolie}` um den Frame.
