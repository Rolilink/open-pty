"""Cinta Costera · Balboa y Fuente Anayansi. See cinta.md for sources and build steps."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cinta

if __name__=="__main__":
    cinta.build("cintabalboa")
