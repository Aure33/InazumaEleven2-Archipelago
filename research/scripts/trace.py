"""Pilote trace.lua (traçage des accès mémoire dans BizHawk).

    python3 research/scripts/trace.py on "W 020CACED" "R 020CB100"   # trace l'écriture / la lecture de ces adresses
    python3 research/scripts/trace.py show                           # affiche remote/trace.txt
    python3 research/scripts/trace.py off                            # arrête le traçage

BizHawk doit tourner avec trace.lua (session ie2_research/trace_session.luases : télécommande + traçage).
"""
from __future__ import annotations

import re
import sys

from paths import REMOTE_DIR

LINE = re.compile(r"^[RWX] [0-9A-Fa-f]{1,8}$")


def main(argv: list[str]) -> None:
    if not argv or argv[0] not in ("on", "off", "show"):
        raise SystemExit(__doc__)
    command, orders = argv[0], argv[1:]
    if command == "on":
        bad = [order for order in orders if not LINE.match(order)]
        if not orders or bad:
            raise SystemExit(f"Ordres attendus : « R|W|X <adresse hex> » ; refusés : {bad or 'aucun ordre'}")
        (REMOTE_DIR / "trace_on.txt").write_text("\n".join(orders) + "\n", encoding="ascii")
    elif command == "off":
        (REMOTE_DIR / "trace_on.txt").unlink(missing_ok=True)
    else:
        trace = REMOTE_DIR / "trace.txt"
        print(trace.read_text(encoding="ascii", errors="replace") if trace.exists() else "Pas encore de trace.")


if __name__ == "__main__":
    main(sys.argv[1:])
