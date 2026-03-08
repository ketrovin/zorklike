"""engine.py — Core text adventure engine for Magnetic Hill Mystery"""
import sys
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
import textwrap
import os

SCREEN_WIDTH = 78

def wrap(text):
    return "\n".join(textwrap.fill(line, SCREEN_WIDTH) if line.strip() else ""
                     for line in text.split("\n"))

def print_divider(char="-"):
    print(char * SCREEN_WIDTH)

def slow_print(text, prefix=""):
    print(wrap(prefix + text))


# ─────────────────────────────────────────────
#  Item
# ─────────────────────────────────────────────
class Item:
    def __init__(self, id, name, description, takeable=True, magnetic=False,
                 flammable=False, properties=None):
        self.id = id
        self.name = name
        self.description = description
        self.takeable = takeable
        self.magnetic = magnetic
        self.flammable = flammable
        self.properties = properties or {}

    def __repr__(self):
        return f"<Item:{self.id}>"


# ─────────────────────────────────────────────
#  Room
# ─────────────────────────────────────────────
class Room:
    def __init__(self, id, name, description, exits=None, dark=False,
                 outdoor=False, magnetic_zone=False, fire_safe=False):
        self.id = id
        self.name = name
        self.description = description          # callable(state) or str
        self.exits = exits or {}                # {direction: room_id}
        self.dark = dark
        self.outdoor = outdoor
        self.magnetic_zone = magnetic_zone
        self.fire_safe = fire_safe
        self.items = []                         # list of Item ids present
        self.npcs = []                          # list of NPC ids present
        self.visited = False
        self.lit = False                        # overrides dark if True

    def get_description(self, state):
        if callable(self.description):
            return self.description(state)
        return self.description

    def is_dark(self):
        return self.dark and not self.lit

    def __repr__(self):
        return f"<Room:{self.id}>"


# ─────────────────────────────────────────────
#  GameState
# ─────────────────────────────────────────────
class GameState:
    def __init__(self):
        self.flags = {}          # arbitrary bool/int/str flags
        self.inventory = []      # list of Item ids
        self.current_room = None
        self.rooms = {}          # id -> Room
        self.items = {}          # id -> Item
        self.npcs = {}           # id -> NPC
        self.turn = 0
        self.phase = 1           # 1=Investigation, 2=Survival
        self.clues_found = set()
        self.monster_type = None # set at game start
        self.accused = None
        self.moves_since_accusation = 0  # Phase 2 timer

    def set_flag(self, key, value=True):
        self.flags[key] = value

    def get_flag(self, key, default=False):
        return self.flags.get(key, default)

    def has_item(self, item_id):
        return item_id in self.inventory

    def room(self):
        return self.rooms[self.current_room]

    def is_magnetic_zone(self):
        return self.room().magnetic_zone

    def add_clue(self, clue_id):
        self.clues_found.add(clue_id)
        return clue_id not in self.clues_found  # True if new


# ─────────────────────────────────────────────
#  Parser
# ─────────────────────────────────────────────
DIRECTION_ALIASES = {
    "n": "north", "s": "south", "e": "east", "w": "west",
    "u": "up", "d": "down",
    "ne": "northeast", "nw": "northwest", "se": "southeast", "sw": "southwest",
}

VERB_ALIASES = {
    "go": "go", "move": "go", "walk": "go", "run": "go", "head": "go",
    "take": "take", "get": "take", "pick": "take", "grab": "take",
    "drop": "drop", "leave": "drop", "put": "drop",
    "look": "look", "examine": "examine", "x": "examine", "read": "read",
    "inventory": "inventory", "i": "inventory", "inv": "inventory",
    "cast": "cast",
    "talk": "talk", "speak": "talk", "ask": "talk",
    "accuse": "accuse", "blame": "accuse",
    "use": "use",
    "help": "help",
    "quit": "quit", "exit": "quit",
    "save": "save", "load": "load",
    "wait": "wait", "z": "wait",
    "north": "go", "south": "go", "east": "go", "west": "go",
    "up": "go", "down": "go",
    "ne": "go", "nw": "go", "se": "go", "sw": "go",
    "northeast": "go", "northwest": "go", "southeast": "go", "southwest": "go",
}

class ParsedCommand:
    def __init__(self, verb, noun=None, prep=None, obj=None, raw=""):
        self.verb = verb
        self.noun = noun
        self.prep = prep    # "on", "with", "at", etc.
        self.obj = obj      # object of preposition
        self.raw = raw

    def __repr__(self):
        return f"<Cmd:{self.verb} {self.noun} {self.prep} {self.obj}>"


def parse(raw: str) -> ParsedCommand:
    raw = raw.strip()
    tokens = raw.lower().split()
    if not tokens:
        return ParsedCommand("", raw=raw)

    first = tokens[0]

    # Handle bare directions
    if first in DIRECTION_ALIASES:
        return ParsedCommand("go", noun=DIRECTION_ALIASES[first], raw=raw)
    if first in ("north","south","east","west","up","down",
                 "northeast","northwest","southeast","southwest"):
        return ParsedCommand("go", noun=first, raw=raw)

    verb = VERB_ALIASES.get(first, first)

    # "go north" → verb=go, noun=north
    if verb == "go" and len(tokens) >= 2:
        direction = DIRECTION_ALIASES.get(tokens[1], tokens[1])
        return ParsedCommand("go", noun=direction, raw=raw)

    # "cast luminos on butler"
    if verb == "cast":
        rest = tokens[1:]
        if "on" in rest:
            idx = rest.index("on")
            spell = " ".join(rest[:idx])
            target = " ".join(rest[idx+1:])
            return ParsedCommand("cast", noun=spell, prep="on", obj=target, raw=raw)
        if "at" in rest:
            idx = rest.index("at")
            spell = " ".join(rest[:idx])
            target = " ".join(rest[idx+1:])
            return ParsedCommand("cast", noun=spell, prep="at", obj=target, raw=raw)
        return ParsedCommand("cast", noun=" ".join(rest), raw=raw)

    # "talk to butler" / "talk grimsby"
    if verb == "talk":
        rest = tokens[1:]
        if rest and rest[0] in ("to", "with"):
            rest = rest[1:]
        return ParsedCommand("talk", noun=" ".join(rest), raw=raw)

    # "use item on target"
    if verb == "use":
        rest = tokens[1:]
        if "on" in rest:
            idx = rest.index("on")
            return ParsedCommand("use", noun=" ".join(rest[:idx]),
                                 prep="on", obj=" ".join(rest[idx+1:]), raw=raw)
        return ParsedCommand("use", noun=" ".join(rest), raw=raw)

    # "accuse butler"
    if verb == "accuse":
        return ParsedCommand("accuse", noun=" ".join(tokens[1:]), raw=raw)

    # "read note"
    rest = " ".join(tokens[1:])
    return ParsedCommand(verb, noun=rest if rest else None, raw=raw)


# ─────────────────────────────────────────────
#  Display helpers
# ─────────────────────────────────────────────
def print_room(state: GameState):
    room = state.room()
    print()
    print_divider("═")
    print(f"  {room.name.upper()}")
    print_divider("═")

    if room.is_dark():
        print(wrap("It is pitch dark. You are likely to be eaten by something. "
                    "Or trip over something. Either way, not ideal."))
    else:
        print(wrap(room.get_description(state)))

        if room.items:
            visible = [state.items[i].name for i in room.items
                       if not state.get_flag(f"item_hidden_{i}")]
            if visible:
                print()
                print(wrap("You can see: " + ", ".join(visible) + "."))

        if room.npcs:
            for nid in room.npcs:
                npc = state.npcs[nid]
                print()
                print(wrap(npc.short_desc(state)))

    exits = list(room.exits.keys())
    if exits:
        print()
        print(wrap("Exits: " + ", ".join(exits)))
    print_divider()
