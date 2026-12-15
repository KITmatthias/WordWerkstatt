"""Starts the Word-Werkstatt server.

    python starten.py              (port 8080)
    python starten.py --port 9000

Then open the address shown below in the browser on the student PCs.

Environment variables (used by Docker):
    PORT                    port to listen on (default: 8080)
    WORDWERKSTATT_DATEN     folder for the database, submissions and custom tasks
    WORDWERKSTATT_ADRESSE   address shown for the student PCs, e.g. http://10.229.5.21:8080
                            (needed in Docker, because the container only knows
                            its internal address)
"""
import argparse
import os
import socket
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from waitress import serve  # noqa: E402

from werkstatt.app import create_app  # noqa: E402


def own_addresses():
    """Return the IPv4 addresses of this computer, without 127.x.x.x."""
    addresses = set()

    # Main address: "connect" a UDP socket (nothing is actually sent) and ask
    # which local address the operating system would use for it.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            addresses.add(s.getsockname()[0])
    except OSError:
        pass

    # Additional addresses registered for the host name
    # (may include virtual adapters such as Hyper-V, WSL or VMware).
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            addresses.add(info[4][0])
    except OSError:
        pass

    return sorted(a for a in addresses if not a.startswith("127."))


def student_urls(port):
    """Addresses to show for the student PCs.

    If WORDWERKSTATT_ADRESSE is set (e.g. in docker-compose.yml), only that
    address is shown. Otherwise all detected addresses are listed.
    """
    fixed = os.environ.get("WORDWERKSTATT_ADRESSE", "").strip()
    if fixed:
        return [fixed]
    return [f"http://{a}:{port}" for a in own_addresses()]


def main():
    parser = argparse.ArgumentParser(description="Start the Word-Werkstatt")
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PORT", 8080)),
        help="port to listen on (default: 8080)",
    )
    parser.add_argument(
        "--data", "--daten",
        dest="data",
        default=os.environ.get("WORDWERKSTATT_DATEN"),
        help="folder for the database, submissions and custom tasks",
    )
    args = parser.parse_args()

    app = create_app(args.data)

    print()
    print("  Word-Werkstatt is running.")
    print(f"  On this computer:     http://localhost:{args.port}")
    for url in student_urls(args.port):
        print(f"  On the student PCs:   {url}")
    print(f"  Data folder:          {app.config['DATEN']}")
    print("  To stop: close this window (or press Ctrl + C).")
    print()

    serve(app, host="0.0.0.0", port=args.port, threads=8)


if __name__ == "__main__":
    main()