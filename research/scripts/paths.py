"""Emplacement du dossier de recherche côté Windows (vu depuis WSL) et des 4 ROM de Claude, à un seul endroit.

Dossier par défaut : C:\\Users\\aurej\\archipelago\\ie2_research. Un autre PC : variable d'environnement
IE2_RESEARCH_DIR (chemin WSL, ex. /mnt/c/Users/moi/ie2_research).
ROM de travail : variable IE2_ROM = fire_en (par défaut : la version anglaise est la principale), fire_fr, bliz_en,
bliz_fr.
"""
from __future__ import annotations

import os
from pathlib import Path

RESEARCH_DIR = Path(os.environ.get("IE2_RESEARCH_DIR", "/mnt/c/Users/aurej/archipelago/ie2_research"))
REMOTE_DIR = RESEARCH_DIR / "remote"  # ordres, comptes rendus, captures
DUMP_DIR = RESEARCH_DIR / "dumps"  # photos de la mémoire
ROMS = {
    "fire_en": RESEARCH_DIR / "ie2_fire_en.nds",  # Firestorm, BEEP rév. 0 (copie de Claude)
    "fire_fr": RESEARCH_DIR / "ie2_fire_fr.nds",  # Tempête de Feu, BEEF rév. 0
    "bliz_en": RESEARCH_DIR / "ie2_bliz_en.nds",  # Blizzard, BEBP rév. 0
    "bliz_fr": RESEARCH_DIR / "ie2_bliz_fr.nds",  # Tempête de Glace, BEBF rév. 0
}
ROM_NAME = os.environ.get("IE2_ROM", "fire_en")
ROM = ROMS[ROM_NAME]
"""La ROM de travail des scripts."""
LANG = ROM_NAME.split("_")[1]
"""Dossier de langue de la ROM de travail dans `data_iz` (« en » ou « fr »)."""
