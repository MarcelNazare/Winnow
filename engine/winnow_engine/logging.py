from __future__ import annotations
import logging, sys

def configure(level: str = "info") -> None:
    h = logging.StreamHandler(sys.stderr)
    h.setFormatter(logging.Formatter("[winnow-engine] %(levelname)-5s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(h)
    root.setLevel(level.upper())