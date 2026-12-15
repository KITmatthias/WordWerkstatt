"""Startet die Word-Werkstatt.

    python starten.py              (Port 8080)
    python starten.py --port 9000

Danach im Browser der Schüler-PCs die angezeigte Adresse öffnen.
"""
import argparse
import os
import socket
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from waitress import serve  # noqa: E402

from werkstatt.app import create_app  # noqa: E402


def eigene_adressen():
    adressen = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        adressen.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            adressen.add(info[4][0])
    except OSError:
        pass
    return sorted(a for a in adressen if not a.startswith("127."))


def main():
    p = argparse.ArgumentParser(description="Word-Werkstatt starten")
    p.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8080)))
    p.add_argument("--daten", default=os.environ.get("WORDWERKSTATT_DATEN"), help="Ordner für Datenbank, Abgaben und eigene Aufgaben")
    args = p.parse_args()
    app = create_app(args.daten)
    print()
    print("  Word-Werkstatt läuft.")
    print(f"  Auf diesem PC:        http://localhost:{args.port}")
    for a in eigene_adressen():
        print(f"  Auf den Schüler-PCs:  http://{a}:{args.port}")
    print(f"  Daten liegen in:      {app.config['DATEN']}")
    print("  Beenden: dieses Fenster schließen (oder Strg + C).")
    print()
    serve(app, host="0.0.0.0", port=args.port, threads=8)


if __name__ == "__main__":
    main()
