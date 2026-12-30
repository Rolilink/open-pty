"""Cinta Costera · Canchas de Bella Vista. See cintacanchas.md for the scene register."""
# SPDX-License-Identifier: CC0-1.0
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinta_east import generate

if __name__=="__main__":
    generate("cintacanchas")
