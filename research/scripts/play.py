"""Avancer dans l'histoire avec la télécommande (sans souris), sur les états de Claude seulement.

    research/.venv/bin/python research/scripts/play.py state [capture]
    research/.venv/bin/python research/scripts/play.py adv [n] [oui]    # passer les dialogues (A, parfois B ; « oui » : jamais B)
    research/.venv/bin/python research/scripts/play.py goto <x> <z>     # se téléporter (unités du jeu)
    research/.venv/bin/python research/scripts/play.py exit <carte>     # aller à la sortie vers <carte> et la prendre
    research/.venv/bin/python research/scripts/play.py zone <n>         # entrer dans la zone n des scripts de chapitre
    research/.venv/bin/python research/scripts/play.py porte <carte>    # entrer par la porte qui mène à <carte>
    research/.venv/bin/python research/scripts/play.py carte [japon]    # ouvrir la carte générale (et celle du Japon)
    research/.venv/bin/python research/scripts/play.py japon <région>   # sur la carte du Japon, aller dans une région
    research/.venv/bin/python research/scripts/play.py npcs                         # personnages de la carte
    research/.venv/bin/python research/scripts/play.py talk <n°>        # parler à un personnage
    research/.venv/bin/python research/scripts/play.py goal [nous eux]  # écrire le score d'un match ou d'un Défi
    research/.venv/bin/python research/scripts/play.py defi [hasard]    # gagner un Défi de l'histoire (ou au hasard)
    research/.venv/bin/python research/scripts/play.py match [nous eux] # jouer un match jusqu'au retour sur la carte

Adresses de research/ram_map.md (Firestorm / Blizzard en anglais). Jamais sur une partie de l'utilisateur.
"""
from __future__ import annotations

import struct
import sys
from itertools import pairwise

from map_boxes import exits, script
from remote import send

STORY_STEP = 0x0DB8B0
CURRENT_MAP = 0x0D3AC8
POSITION = 0x187324
SCENE_STEP = 0x0DFC34
IN_MATCH = 0x0CA255  # 1 de l'avant-match à la fin des résultats (C98)
CHARACTER_SIZE = 0xD4
CHARACTER_ID = -0x64  # u16, n° de personne, avant la position
MAX_CHARACTERS = 24
SCORE = (0x0C9DE8, 0x0F9A58, 0x0F9A60)  # score réel, affiché (2 copies) : nous, eux
TIMER = 0x0C9D60  # u32 chrono écoulé (copie +4), puis les limites des 2 mi-temps (+8, +0xC), en 1/30 s


def reads(*ranges: tuple[int, int]) -> list[bytes]:
    out = send([f"read {offset:06X} {size}" for offset, size in ranges])
    return [bytes(int(value, 16) for value in line.split(":", 1)[1].split())
            for line in out.splitlines() if line.startswith("read")]


def state() -> tuple[str, int, int, int, tuple[int, int, int]]:
    """(carte, étape de l'histoire, étape de scène, phase de match, position)."""
    name, step, scene, phase, position = reads((CURRENT_MAP, 8), (STORY_STEP, 4), (SCENE_STEP, 4), (IN_MATCH, 1),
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


def zone_box(name: str, number: int) -> tuple[int, ...]:
    """Boîte (x, y, z, largeur, hauteur, profondeur) de la zone n des scripts de chapitre sur la carte."""
    code, _ = script(name)
    for box, label in pairwise(code):
        if box.opcode == 0x4020 and label.opcode == 0x4021 and tuple(label.args[:2]) == (1, number):
            return tuple(box.args[1:7])
    raise KeyError(f"pas de zone {number} sur {name}")


def enter_zone(number: int) -> bool:
    """Entrer à pied dans la zone : se placer à côté, puis marcher jusqu'au centre, dans les 4 directions."""
    name, before = state()[:2]
    x, y, z, *_ = zone_box(name, number)
    for dx, dz, direction in ((0, 9000, "Up"), (0, -9000, "Down"), (9000, 0, "Left"), (-9000, 0, "Right")):
        goto(x + dx, z + dz, y)
        send([f"press {direction} 60", "wait 60"])
        _, step, scene, _, _ = state()
        if scene or step != before:
            return True
    return False


WORLD_MAP = "globalma"
JAPAN = {"tokyo": (204, 152), "nara": (122, 170), "hokkaido": (200, 36), "kyoto": (124, 122), "ehime": (76, 162),
         "osaka": (116, 146), "fukuoka": (28, 154), "okinawa": (56, 54), "fuji": (164, 146)}
"""Régions sur la carte du Japon (écran du bas), à toucher deux fois."""


def world_map(japan: bool = False) -> bool:
    """Aller à pied dans une sortie vers la carte générale (boîte `0x4021 (10, zone)`), choisir « Map » si le menu
    « Map / Bus / Back » s'ouvre, puis, avec japan, toucher l'icône de la carte du Japon."""
    name = state()[0]
    code, _ = script(name)
    for box, label in pairwise(code):
        if not (box.opcode == 0x4020 and label.opcode == 0x4021 and label.args[0] == 10):
            continue
        x, y, z, width, _, depth = box.args[1:7]
        for dx, dz, direction in ((0, depth + 9000, "Up"), (0, -depth - 9000, "Down"), (width + 9000, 0, "Left"),
                                  (-width - 9000, 0, "Right")):
            goto(x + dx, z + dz, y)
            send([f"press {direction} 60", "wait 90"])
            current, _, scene, _, _ = state()
            if current == name and scene:
                send(["touch 205 68 8", "wait 200"])  # menu « Map / Bus / Back »
                current = state()[0]
            if current == WORLD_MAP:
                if japan:
                    send(["touch 211 180 8", "wait 60", "touch 211 180 8", "wait 150"])
                return True
    return False


def travel(region: str) -> None:
    """Sur la carte du Japon : choisir une région (sa carte s'ouvre)."""
    x, y = JAPAN[region]
    send([f"touch {x} {y} 8", "wait 60", f"touch {x} {y} 8", "wait 300"])


def door(target: str) -> bool:
    """Entrer par la porte qui mène à <target> : se placer de chaque côté de la boîte, marcher vers elle, appuyer sur A."""
    code, texts = script(state()[0])
    name = state()[0]
    for box, label in pairwise(code):
        if box.opcode == 0x4020 and label.opcode == 0x4021 and texts.get(label.number, [b""])[0] == target.encode():
            x, y, z = box.args[1:4]
            for dx, dz, direction in ((0, 9000, "Up"), (0, -9000, "Down"), (9000, 0, "Left"), (-9000, 0, "Right")):
                goto(x + dx, z + dz, y)
                send([f"press {direction} 40", "press A 10", "wait 150"])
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


def match(us: int = 5, them: int = 0, rounds: int = 80) -> None:
    """Finir un vrai match ou un Défi : écrire le score et pousser le chrono juste avant la limite de la mi-temps
    (C41), en passant les écrans (A, B « Finish », « Next » et « Start » au stylet). S'arrête de retour sur la carte."""
    send(["speed 800"])
    start, idle = state()[1], 0
    for i in range(rounds):
        _, step, scene, phase, _ = state()
        idle = idle + 1 if scene == phase == 0 else 0
        if step != start or idle > 8:  # la phase vaut 0 avant le coup d'envoi : attendre plusieurs tours
            break
        elapsed, _, first, second = struct.unpack("<4I", reads((TIMER, 16))[0])
        limit = first if elapsed < first else second
        orders = [f"write {offset:06X} {us:02x} {them:02x}" for offset in SCORE]
        if limit - 60 > elapsed:
            orders += [f"write {offset:06X} " + struct.pack("<I", limit - 60).hex(" ") for offset in (TIMER, TIMER + 4)]
        send(orders)
        touch = ("touch 228 176 6", "touch 70 176 6", "touch 128 60 6", "touch 128 150 6")[i % 4]
        send(["press A 10", "wait 40", touch, "wait 40"] + (["press B 10", "wait 40"] if i % 3 == 2 else []))
    send(["speed 100", "wait 30"])


def challenge(story: bool = True) -> None:
    """Gagner un Défi « premier but » : passer les dialogues, toucher « Start » (à gauche dans un Défi de l'histoire, au
    milieu dans un Défi au hasard, où le bouton de gauche est « Run away »), lancer le jeu, puis écrire 1-0 (C32).
    Jamais le bouton Start de la console : il propose de revenir à l'écran titre."""
    start = "touch 68 178 10" if story else "touch 128 178 10"
    goal = [f"write {SCORE[0]:06X} 01 00", "touch 128 60 6", "wait 200"]  # réécrit : un duel peut le retarder
    send(["speed 400"] + ["press A 10", "wait 50"] * 12 + [start, "wait 150"] + goal * 4
         + ["press A 10", "wait 50"] * 25 + ["speed 100", "wait 30"])


def main(argv: list[str]) -> None:
    command, rest = (argv[0], argv[1:]) if argv else ("state", [])
    if command == "adv":
        advance(int(rest[0]) if rest else 40, "oui" not in rest)
    elif command == "goto":
        goto(int(rest[0]), int(rest[1]))
    elif command == "exit":
        print("sortie prise" if take_exit(rest[0], int(rest[1]) if len(rest) > 1 else 0) else "sortie non prise")
    elif command == "zone":
        print("zone prise" if enter_zone(int(rest[0])) else "rien")
    elif command == "carte":
        print("carte ouverte" if world_map("japon" in rest) else "pas de sortie vers la carte")
    elif command == "japon":
        travel(rest[0])
    elif command == "porte":
        print("porte prise" if door(rest[0]) else "porte non prise")
    elif command == "talk":
        print("parlé" if talk(int(rest[0]), "oui" not in rest) else "personne n'a répondu")
    elif command == "npcs":
        for character in characters():
            print(*character)
    elif command == "goal":
        goal(*(int(v) for v in rest))
    elif command == "defi":
        challenge("hasard" not in rest)
    elif command == "match":
        match(*(int(v) for v in rest))
    elif command != "state":
        raise SystemExit(__doc__)
    name, step, scene, phase, position = state()
    print(f"carte {name} · étape {step} · scène {scene} · phase {phase} · position {position}")
    if command == "state" and rest:
        send([f"shot {rest[0]}"])


if __name__ == "__main__":
    main(sys.argv[1:])
