"""Déroulé de l'histoire d'Inazuma Eleven 2 : écrit research/story_flow.md (issue #8, C26–C27).

    research/.venv/bin/python research/scripts/story_steps.py [--out FICHIER]

Lit Firestorm anglais (la référence). Les scripts de début de chapitre `eve21CC0000` contiennent les fonctions de
déclenchement (comme `9C010000` dans IE1) : chacune vérifie la carte (`0x7011`), l'étape de l'histoire (variable
65541) et un déclencheur, puis joue une scène `22CCxxxx`. Chaque scène règle l'étape suivante, lance des matchs et
pose des drapeaux par des fonctions locales dont le n° change d'un script à l'autre (`extract_rom_data.local_roles`).
Seuls des noms et des nombres vont dans story_flow.md, jamais de fichier du jeu.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from extract_rom_data import (
    CHAPTERS,
    OP_ON_MAP,
    REPO,
    STORY_STEP,
    Rom,
    function_bodies,
    is_debug,
    load,
    local_roles,
    match_group,
    md,
    read_matches,
    role_calls,
    story_chapter,
    table,
)
from ssd import Instruction, parse, records

OUT = REPO / "research" / "story_flow.md"
OP_EQUAL = 0x7003  # (a, b) : a = b ; (4, n) suivi d'une commande de déclencheur = « le déclencheur est n »
OP_LESS = 0x7005  # a < b
OP_NOT_MORE = 0x7006  # a ≤ b
TRIGGERS = {0x4015: "perso", 0x401D: "zone", 0x4053: "objet ?"}
"""Commande qui suit `0x7003 (4, n)` dans les conditions : parler au personnage n, entrer dans la zone n (boîte
`0x4020` + `0x4021 (n)` du script de carte), autre (hypothèse)."""
KINDS = {4119: "arrivée", 4118: "zone", 4116: "parler", 4115: "après un match", 4133: "début du chapitre",
         4129: "carte générale ?"}
"""Sorte de fonction de déclenchement (2e argument de `0x3001`), d'après son contenu (hypothèse, comme IE1)."""
SCENE_PREFIXES = (22, 23)
FIRE_SCENES = 2250  # 2250xxxx : variante Firestorm d'une scène, 2251xxxx : Blizzard (choix par 0x40D2, C27)
BLIZ_SCENES = 2251


@dataclass
class Trigger:
    function: int
    kind: str
    maps: list[str] = field(default_factory=list)
    equal: list[int] = field(default_factory=list)
    low: int | None = None
    """Étape ≥ low."""
    high: int | None = None
    """Étape < high."""
    trigger: str = ""
    scenes: list[int] = field(default_factory=list)
    steps: list[int] = field(default_factory=list)

    @property
    def condition(self) -> str:
        if self.equal:
            return " ou ".join(map(str, self.equal))
        if self.low is None and self.high is None:
            return "—"
        return f"{self.low if self.low is not None else ''}–{self.high - 1 if self.high is not None else ''}"

    @property
    def order(self) -> int:
        return min(self.equal) if self.equal else self.low or 0


def step_bound(ins: Instruction) -> tuple[str, int] | None:
    """(« = », « ≥ », « < », « > », « ≤ ») et valeur d'une comparaison de l'étape avec une constante."""
    if ins.opcode not in (OP_EQUAL, OP_LESS, OP_NOT_MORE) or len(ins.args) != 2:
        return None
    if ins.types == (5, 1) and ins.args[0] == STORY_STEP:
        value, flipped = ins.args[1], False
    elif ins.types == (1, 5) and ins.args[1] == STORY_STEP:
        value, flipped = ins.args[0], True
    else:
        return None
    sign = {OP_EQUAL: ("=", "="), OP_LESS: ("<", ">"), OP_NOT_MORE: ("≤", "≥")}[ins.opcode][flipped]
    return sign, value


def read_triggers(code: list[Instruction], texts: dict[int, list[bytes]]) -> list[Trigger]:
    """Fonctions de déclenchement d'un script de début de chapitre (en-tête `0x3001 (n, sorte)`, sorte ≥ 0x1000 hors
    fonctions locales 0x20xx), avec leurs conditions et ce qu'elles lancent."""
    roles = local_roles(code)
    out = []
    for head, body in function_bodies(code):
        if head is None or len(head.args) < 2 or head.args[1] < 0x1000 or 0x2000 <= head.args[1] < 0x2100:
            continue
        if is_debug(body, texts):
            continue
        trigger = Trigger(head.args[0], KINDS.get(head.args[1], f"sorte {head.args[1]}"))
        for k, ins in enumerate(body):
            if ins.opcode == OP_ON_MAP and texts.get(ins.number):
                trigger.maps.append(texts[ins.number][0].decode("latin-1"))
            elif (bound := step_bound(ins)) is not None:
                sign, value = bound
                if sign == "=":
                    trigger.equal.append(value)
                elif sign in ("≥", ">"):
                    trigger.low = value + (sign == ">")
                else:
                    trigger.high = value + (sign == "≤")
            elif ins.opcode == OP_EQUAL and ins.types == (4, 1) and k + 1 < len(body):
                name = TRIGGERS.get(body[k + 1].opcode)
                if name and not trigger.trigger:
                    trigger.trigger = f"{name} {ins.args[1]}"
        for role, value in role_calls(body, roles):
            if role == "scene":
                trigger.scenes.append(value)
            elif role == "step":
                trigger.steps.append(value)
        if trigger.scenes or trigger.steps:
            out.append(trigger)
    return out


@dataclass
class Scene:
    number: int
    steps: list[int]
    matches: list[int]
    flags: list[int]
    scenes: list[int]
    """Scènes qu'elle enchaîne elle-même."""


def read_scene(number: int, code: list[Instruction], texts: dict[int, list[bytes]]) -> Scene:
    calls: dict[str, list[int]] = defaultdict(list)
    roles = local_roles(code)
    for _, body in function_bodies(code):
        if not is_debug(body, texts):
            for role, value in role_calls(body, roles):
                if value not in calls[role]:
                    calls[role].append(value)
    return Scene(number, calls["step"], calls["match"], calls["flag"], [s for s in calls["scene"] if s != number])


def scene_chapter(number: int) -> int | None:
    """Chapitre d'une scène 22CCxxxx ; variantes de version 2250CCxx / 2251CCxx ; 23xxxxxx : aucun."""
    if number // 10000 in (FIRE_SCENES, BLIZ_SCENES):
        return number // 100 % 100 or None
    return story_chapter(number)


def is_scene(number: int) -> bool:
    return number // 1_000_000 in SCENE_PREFIXES


class Story:
    def __init__(self, rom: Rom) -> None:
        self.rom = rom
        self.triggers: dict[int, list[Trigger]] = {}
        for chapter in range(1, CHAPTERS + 1):
            number = 21_000_000 + chapter * 10_000
            self.triggers[chapter] = read_triggers(parse(rom.eve[number])[0], records(rom.evet[number], 4))
        self.scenes = {n: read_scene(n, parse(rom.eve[n])[0], records(rom.evet.get(n, b"\0" * 4), 4))
                       for n in sorted(rom.eve) if is_scene(n)}
        self.set_steps = ({s for scene in self.scenes.values() for s in scene.steps}
                          | {value for n in rom.eve if n // 1_000_000 == 21 for role, value in rom.calls(n)
                             if role == "step"} | {0})
        games = read_matches(rom.get("data_iz/logic/games.dat"))
        self.opponents = {n: rom.teams.get(team, str(team)) for n, team in games.items()}

    def map_label(self, code: str) -> str:
        name = self.rom.map_names.get(code)
        return f"`{code}` {md(name)}" if name else f"`{code}`"

    def match_label(self, number: int) -> str:
        return f"{number} {md(self.opponents.get(number, '?'))}"

    def scene_label(self, number: int) -> str:
        return f"`{number}`"

    def after(self, scene: int) -> str:
        found = self.scenes.get(scene)
        return " / ".join(map(str, found.steps)) if found else ""

    def opens(self, scene: int) -> str:
        found = self.scenes.get(scene)
        if not found:
            return ""
        labels = []
        for flag in found.flags:
            if 0 < flag < 10:
                labels.append(f"région {flag}")
            elif 10 < flag < 200:
                labels.append(f"zone {flag}")
        return ", ".join(labels)


def chapter_rows(story: Story, chapter: int) -> list[tuple[object, ...]]:
    grouped: dict[tuple, list[str]] = defaultdict(list)
    for trigger in story.triggers[chapter]:
        scenes = [s for s in trigger.scenes if is_scene(s)]
        if not scenes and not trigger.steps:
            continue  # scènes annexes 25xxxxxx (dialogues, boutiques…) : hors déroulé
        for scene in scenes or [0]:
            never = trigger.equal and not any(e in story.set_steps for e in trigger.equal)
            key = (trigger.order, trigger.condition + (" †" if never else ""), trigger.kind, trigger.trigger, scene,
                   " / ".join(map(str, trigger.steps)))
            grouped[key].extend(trigger.maps)
    rows = []
    for (_, condition, kind, how, scene, steps), maps in sorted(grouped.items(), key=lambda kv: (kv[0][0], kv[0][4])):
        found = story.scenes.get(scene)
        rows.append((condition, ", ".join(story.map_label(m) for m in dict.fromkeys(maps)) or "—",
                     f"{kind} ({how})" if how else kind, story.scene_label(scene) if scene else "—",
                     story.after(scene) or steps,
                     ", ".join(story.match_label(m) for m in found.matches) if found else "",
                     story.opens(scene)))
    return rows


def triggered(story: Story) -> set[int]:
    """Scènes jouées par une fonction de déclenchement ou enchaînées par une autre scène."""
    seen = {s for triggers in story.triggers.values() for t in triggers for s in t.scenes}
    todo = list(seen)
    while todo:
        found = story.scenes.get(todo.pop())
        for nxt in found.scenes if found else ():
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return seen


def milestone_rows(story: Story) -> list[tuple[object, ...]]:
    """Scènes de l'histoire qui lancent un match de l'histoire (fiches 1–50) ou finissent un chapitre."""
    rows = []
    for number, scene in story.scenes.items():
        chapter = scene_chapter(number)
        if chapter is None:
            continue
        story_matches = [m for m in scene.matches if m < 51]
        ends = [s // 10_000 - 1 for s in scene.steps if s % 10_000 == 0 and s // 10_000 > 1]
        if not story_matches and not ends:
            continue
        version = {FIRE_SCENES: "Firestorm", BLIZ_SCENES: "Blizzard"}.get(number // 10000, "")
        rows.append((chapter, story.scene_label(number), version,
                     ", ".join(f"{story.match_label(m)} ({match_group(m).split(', ')[-1]})" for m in story_matches),
                     " / ".join(map(str, scene.steps)), ", ".join(map(str, ends)),
                     ", ".join(f"`{n}`" for n in scene.scenes)))
    return rows


def markdown(story: Story) -> str:
    played = triggered(story)
    lines = ["# Déroulé de l'histoire (généré)", "",
             ("Produit par `research/scripts/story_steps.py` à partir de Firestorm anglais. **Lecture de la ROM, rien "
              "n'est encore vérifié en jeu** (jalon M2). Constats : C26–C27 de [decisions.md](decisions.md)."), "",
             ("- **Étape** = variable 65541 du script (chapitre × 10 000 + étape) : elle choisit la scène suivante et la "
             "carte d'arrivée de chaque zone. Son adresse en mémoire reste à trouver (M2)."),
             ("- Chaque chapitre a un script de début `eve21CC0000` : ses fonctions de déclenchement vérifient la carte, "
             "l'étape et un déclencheur, puis jouent une scène `22CCxxxx`."),
             ("- Une scène règle l'**étape suivante**, lance des **matchs** (fiche de `games.dat`) et pose des "
             "**drapeaux** (ouverture d'une région 1–9 ou d'une zone 13–110 de la carte, voir `rom_names.md`)."),
             ("- Déclencheurs : *arrivée* sur la carte, *zone* n (il faut y entrer à pied), *parler* au perso n, "
             "*début du chapitre*, *après un match* ; les autres sortes sont notées par leur n°. Lecture des sortes : "
             "hypothèse reprise d'IE1."),
             ("- † = étape qu'aucune scène ne règle : la scène n'est sans doute jamais jouée. Les 13 scènes absentes "
              "de la ROM française (`eve.pkb` français : 3 459 scripts contre 3 472) sont toutes dans ce cas ou sans "
              "déclencheur (C27)."),
             ("- Le match 500 (Raimon) est lancé par beaucoup de scènes : sans doute un match d'entraînement ou une "
             "valeur par défaut (hypothèse)."), ""]
    rows = milestone_rows(story)
    lines += ["## Jalons", "",
              ("Scènes qui lancent un match de l'histoire (fiches 1–50 de `games.dat`) ou finissent le chapitre "
               "(étape suivante = chapitre suivant × 10 000). **Fin de l'histoire** : le match contre les Dark Emperors "
               "(`22101200`, fiche 11) enchaîne `22101250` (fiche 28, films `a2m40` / `a2m41`), `22111200` puis "
               "`22111300`, qui règle l'étape 110000 ; le chapitre 11 est l'après-jeu (`22110100` met la variable "
               "GameClear 65547 à 1, C27). Une scène lance souvent deux fois le même match : le "
               "match et sa reprise après une défaite (hypothèse). Les variantes `2250xxxx` / `2251xxxx` sont celles "
               "de Firestorm / Blizzard."), "",
              *table(["Chapitre", "Scène", "Version", "Matchs de l'histoire", "Étape suivante", "Finit le chapitre",
                      "Enchaîne"],
                     rows), ""]
    for chapter in range(1, CHAPTERS + 1):
        scenes = sorted(n for n in story.scenes if scene_chapter(n) == chapter)
        lonely = [n for n in scenes if n not in played]
        lines += [f"## Chapitre {chapter}", "",
                  (f"Script de début `eve{21_000_000 + chapter * 10_000}`. {len(scenes)} scènes, dont "
                   f"{len(scenes) - len(lonely)} jouées par un déclencheur ou enchaînées par une autre scène."), "",
                  *table(["Étape", "Carte(s)", "Déclencheur", "Scène", "Étape suivante", "Matchs lancés", "Ouvre"],
                         chapter_rows(story, chapter)), ""]
        if lonely:
            lines += [("Scènes sans déclencheur trouvé (jouées par un autre moyen, à voir) : "
                       + ", ".join(f"`{n}`" for n in lonely) + "."), ""]
    others = [n for n in story.scenes if scene_chapter(n) is None]
    games = Counter(m for n in others for m in story.scenes[n].matches)
    stepping = [f"`{n}` (étape {story.after(n)})" for n in others if story.scenes[n].steps]
    lines += ["## Autres scripts `23xxxxxx`", "",
              (f"{len(others)} scripts hors chapitres (personnages des cartes : défis, recrues ? à voir). Matchs les "
               "plus lancés : " + ", ".join(f"{story.match_label(m)} ×{k}" for m, k in games.most_common(4))
               + f". Règlent l'étape : {', '.join(stepping) or 'aucun'}."), ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    story = Story(load("fire_en"))
    args.out.write_text(markdown(story), encoding="utf-8")
    print(f"{args.out} écrit")


if __name__ == "__main__":
    main()
