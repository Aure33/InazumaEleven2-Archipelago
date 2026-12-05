"""Avancer dans l'histoire avec la télécommande (sans souris), sur les états de Claude seulement.

    research/.venv/bin/python research/scripts/play.py state [capture]
    research/.venv/bin/python research/scripts/play.py adv [n] [oui]    # passer les dialogues (A, parfois B ; « oui » : jamais B)
    research/.venv/bin/python research/scripts/play.py goto <x> <z>     # se téléporter (unités du jeu)
    research/.venv/bin/python research/scripts/play.py exit <carte>     # aller à la sortie vers <carte> et la prendre
    research/.venv/bin/python research/scripts/play.py npcs                         # personnages de la carte
    research/.venv/bin/python research/scripts/play.py talk <n°>        # parler à un personnage
    research/.venv/bin/python research/scripts/play.py goal [nous eux]  # écrire le score d'un match ou d'un Défi

Adresses de research/ram_map.md (Firestorm / Blizzard en anglais). Jamais sur une partie de l'utilisateur.
"""
from __future__ import annotations

import struct
import sys

from map_boxes import exits
from remote import send

STORY_STEP = 0x0DB8B0
CURRENT_MAP = 0x0D3AC8
POSITION = 0x187324
SCENE_STEP = 0x0DFC34
MATCH_PHASE = 0x0CA27D
CHARACTER_SIZE = 0xD4
CHARACTER_ID = -0x64  # u16, n° de personne, avant la position
MAX_CHARACTERS = 24
SCORE = (0x0C9DE8, 0x0F9A58, 0x0F9A60)  # score réel, affiché (2 copies) : nous, eux


def reads(*ranges: tuple[int, int]) -> list[bytes]:
    out = send([f"read {offset:06X} {size}" for offset, size in ranges])
    return [bytes(int(value, 16) for value in line.split(":", 1)[1].split())
            for line in out.splitlines() if line.startswith("read")]


def state() -> tuple[str, int, int, int, tuple[int, int, int]]:
    """(carte, étape de l'histoire, étape de scène, phase de match, position)."""
    name, step, scene, phase, position = reads((CURRENT_MAP, 8), (STORY_STEP, 4), (SCENE_STEP, 4), (MATCH_PHASE, 1),
                                               (POSITION, 12))
    return (name.split(b"\0")[0].decode("latin-1"), int.from_bytes(step, "little"), int.from_bytes(scene, "little"),
            phase[0], struct.unpack("<3i", position))


def advance(presses: int, decline: bool = True) -> None:
    """Appuyer pour passer les dialogues, jusqu'à avoir la main (étape de scène 0) ou un match. Avec decline, 1 appui sur
    4 est B (certains dialogues ignorent A), ce qui répond « Non » aux questions : sans lui, on répond « Oui »."""
    send(["speed 800"])
    for i in range(presses):
        send(["press B 10" if decline and i % 4 == 3 else "press A 10", "wait 40"])
        if i % 5 == 4:
            _, _, scene, phase, _ = state()
            if scene == 0 or phase:
                break
    send(["speed 100", "wait 30"])


def goto(x: int, z: int, y: int | None = None) -> None:
    height = state()[4][1] if y is None else y
    send([f"write {POSITION:06X} " + struct.pack("<3i", x, height, z).hex(" "), "wait 30"])


def take_exit(target: str, index: int = 0) -> bool:
    """Une sortie ne se déclenche qu'en y entrant à pied : se placer devant la boîte, puis marcher dedans."""
    name = state()[0]
    x, y, z, width, _, depth = [box for label, box in exits(name) if label == target][index]
    for margin in (6000, -2000):
        if width <= depth:  # sortie sur un bord gauche / droit
            sign = 1 if x > 0 else -1
            goto(x - sign * (width + margin), z, y)
            direction = "Right" if sign > 0 else "Left"
        else:
            sign = 1 if z > 0 else -1
            goto(x, z - sign * (depth + margin), y)
            direction = "Down" if sign > 0 else "Up"
        send([f"press {direction} 90", "wait 30", "press A 10", "wait 150"])
        if state()[0] != name:
            return True
    return False


def characters() -> list[tuple[int, int, tuple[int, int, int]]]:
    """(rang, n° de personne, position) des personnages de la carte. Rang 0 = le personnage du joueur."""
    data = reads((POSITION + CHARACTER_ID, CHARACTER_SIZE * MAX_CHARACTERS - CHARACTER_ID))[0]
    found = []
    for rank in range(MAX_CHARACTERS):
        at = CHARACTER_SIZE * rank
        person = struct.unpack_from("<H", data, at)[0]
        if person:
            found.append((rank, person, struct.unpack_from("<3i", data, at - CHARACTER_ID)))
    return found


def talk(person: int, decline: bool = True) -> bool:
    """Parler au personnage de n° donné (« perso n » des scripts) : se placer de chaque côté et appuyer sur A."""
    x, y, z = next(position for _, number, position in characters() if number == person)
    before = state()[1]
    for dx, dz, direction in ((0, 3500, "Up"), (3500, 0, "Left"), (0, -3500, "Down"), (-3500, 0, "Right")):
        goto(x + dx, z + dz, y)
        send([f"press {direction} 20", "wait 10", "press A 4", "wait 90"])
        if state()[2]:
            advance(120, decline)
            return True
        if state()[1] != before:
            return True
    return False


def goal(us: int = 1, them: int = 0) -> None:
    send([f"write {offset:06X} {us:02x} {them:02x}" for offset in SCORE] + ["wait 200"])


def main(argv: list[str]) -> None:
    command, rest = (argv[0], argv[1:]) if argv else ("state", [])
    if command == "adv":
        advance(int(rest[0]) if rest else 40, "oui" not in rest)
    elif command == "goto":
        goto(int(rest[0]), int(rest[1]))
    elif command == "exit":
        print("sortie prise" if take_exit(rest[0], int(rest[1]) if len(rest) > 1 else 0) else "sortie non prise")
    elif command == "talk":
        print("parlé" if talk(int(rest[0]), "oui" not in rest) else "personne n'a répondu")
    elif command == "npcs":
        for character in characters():
            print(*character)
    elif command == "goal":
        goal(*(int(v) for v in rest))
    elif command != "state":
        raise SystemExit(__doc__)
    name, step, scene, phase, position = state()
    print(f"carte {name} · étape {step} · scène {scene} · phase {phase} · position {position}")
    if command == "state" and rest:
        send([f"shot {rest[0]}"])


if __name__ == "__main__":
    main(sys.argv[1:])
