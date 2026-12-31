"""Reassemble the checked Costa del Este library after a saved tile bake."""
# SPDX-License-Identifier: CC0-1.0
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2] / "scripts"))
from block_study import library


if __name__ == "__main__":
    library("costa-este","Costa del Este · Waterfront, shops and public buildings")
