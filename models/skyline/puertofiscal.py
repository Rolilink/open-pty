"""Puerto y Mercado de Mariscos. See puertofiscal.md for source scope and rebuild steps."""
# SPDX-License-Identifier: CC0-1.0
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinta_water import generate

if __name__=="__main__":
    generate("puertofiscal")
