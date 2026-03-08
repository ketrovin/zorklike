"""game.py — Main entry point and game loop for Magnetic Hill Mystery

Run with: python game.py
No external dependencies required.
"""
import sys
import io
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
import textwrap
import random
import os

from engine import GameState, parse, print_room, print_divider, wrap, slow_print, SCREEN_WIDTH
from weather import WeatherSystem
from spells import cast_spell, resolve_spell, SPELL_HELP
from monster_profiles import MONSTERS, get_monster_tells, get_required_clues
from npcs import build_npcs
from content import (build_rooms, build_items,
                     BLOOD_DECODE_TEXT, BLOOD_MESSAGE_CIPHERTEXT, BLOOD_MESSAGE_PLAINTEXT,
                     MOORS_DIRECTIONS, POLARIS_DIRECTION)

# ═══════════════════════════════════════════════════════════════════════════════
#  INTRO
# ═══════════════════════════════════════════════════════════════════════════════

INTRO_TEXT = r"""
  __  __                       _   _         _   _ _ _
 |  \/  | __ _  __ _ _ __   ___| |_(_) ___  | | | (_) | |
 | |\/| |/ _` |/ _` | '_ \ / _ \ __| |/ __| | |_| | | | |
 | |  | | (_| | (_| | | | |  __/ |_| | (__  |  _  | | | |
 |_|  |_|\__,_|\__, |_| |_|\___|\__|_|\___| |_| |_|_|_|_|
                |___/
  __  __           _
 |  \/  |_   _ ___| |_ ___ _ __ _   _
 | |\/| | | | / __| __/ _ \ '__| | | |
 | |  | | |_| \__ \ ||  __/ |  | |_| |
 |_|  |_|\__, |___/\__\___|_|   \__, |
          |___/                  |___/
"""

INTRO_BODY = """
A Zork-style Text Adventure of Gothic Horror, Weather Science, and
Catastrophic Magnetic Anomalies.

    Set at Magnetic Hill Manor, Moncton, New Brunswick, Canada.
    Based loosely on a real place that does a real trick.
    The electromagnet in the shack is fictional. Probably.

You are DETECTIVE FIONA WEATHERBY, specialist in magneto-occult crime
(a field you invented, a business card you had printed, a niche you will
defend to your grave and possibly slightly past it).

You have been summoned to investigate the death of LORD REGINALD
CRUMPET-SMYTHE IV, found this morning in his Observatory with a sundial
through his monocle. The suspects are present. The weather is terrible.
Something on this hill is not what it appears to be.

Solve the murder. Then survive long enough to leave.

TYPE 'HELP' for commands. TYPE 'SPELLS' for the spell list.
TYPE 'CLUES' to review your case notes.
"""


# ═══════════════════════════════════════════════════════════════════════════════
#  HELP TEXT
# ═══════════════════════════════════════════════════════════════════════════════

HELP_TEXT = """
COMMANDS:
  LOOK / L                  — Describe your current location
  GO <direction>            — Move (NORTH, SOUTH, EAST, WEST, UP, DOWN)
  <direction>               — Shorthand (N, S, E, W, U, D)
  TAKE <item>               — Pick up an item
  DROP <item>               — Drop an item
  INVENTORY / I             — List what you're carrying
  EXAMINE <item/npc>        — Look closely at something
  READ <item>               — Read readable items
  TALK <npc>                — Talk to someone
  CAST <spell> [ON <target>]— Cast a spell
  ACCUSE <suspect>          — Formally accuse someone (Phase 1 only)
  USE <item> [ON <target>]  — Use an item
  DECODE MESSAGE            — Attempt to decode the blood message
  WAIT / Z                  — Wait one turn (weather advances)
  CLUES                     — Review your notebook
  WEATHER                   — Check current conditions
  SPELLS                    — List known spells
  HELP                      — This message
  QUIT                      — Exit the game

Phase 2 (Survival): you must reach the ESCAPE ROAD before the monster
catches you. Move quickly. It is hunting you.
"""


# ═══════════════════════════════════════════════════════════════════════════════
#  GAME SETUP
# ═══════════════════════════════════════════════════════════════════════════════

def setup_game(seed=None) -> GameState:
    state = GameState()

    if seed is None:
        seed = random.randint(0, 999999)
    state.set_flag("seed", seed)
    rng = random.Random(seed)

    # Pick monster
    monster_type = rng.choice(list(MONSTERS.keys()))
    state.monster_type = monster_type
    m = MONSTERS[monster_type]

    # Build world
    state.rooms = build_rooms()
    state.items = build_items()
    state.npcs  = build_npcs()

    # Distribute items to rooms
    _place_items(state, monster_type)
    _place_npcs(state)

    # Embed monster clue hidden messages
    clue_texts = m["clues"]
    for clue_id, text in clue_texts.items():
        if text:
            state.set_flag(f"clue_text_{clue_id}", text)

    # Weather
    weather = WeatherSystem(seed=seed)
    state.set_flag("weather_obj", weather)

    state.current_room = "driveway"
    return state


def _place_items(state, monster_type):
    """Place items into rooms, with monster-specific variations."""
    placements = {
        "driveway":             [],
        "foyer":                ["compass"],
        "library":              ["magnetic_map", "engineer_notes", "astronomy_almanac",
                                 "detective_notebook"],
        "dining_room":          [],
        "parlour":              [],
        "upper_hall":           ["iron_key", "lightning_rod_connector"],
        "observatory":          ["sundial", "chalk_circle", "pressure_gauge",
                                 "observatory_logbook", "blood_message"],
        "vane_tower":           ["wind_data_strip"],
        "roof":                 ["vane_tail_note"],
        "upper_hall_north":     [],
        "crypt":                ["mold_lantern", "viking_rune_rubbing"],
        "moors":                [],
        "magnet_shack_approach":["false_rock"],
        "magnet_shack":         ["electromagnet", "grimsbys_logbook", "trip_advisor_printout"],
        "engine_room":          [],
        "escape_road":          [],
    }

    # Monster-specific clue items
    if monster_type == "barometric_wraith":
        placements["upper_hall"].append("wind_data_strip")  # duplicate placement as clue copy
        # handkerchief hidden under chair in library — revealed by CONVINCUS on Digby
        state.set_flag("item_hidden_handkerchief_digby", True)
        placements["library"].append("handkerchief_digby")
    elif monster_type == "lodestone_horror":
        placements["dining_room"].append("cold_spot_map")  # actually tablecloth clue repurposed
    elif monster_type == "fog_leviathan":
        placements["library"].append("cold_spot_map")
        state.set_flag(f"puddle_parlour", True)

    for room_id, item_ids in placements.items():
        if room_id in state.rooms:
            for iid in item_ids:
                if iid in state.items and iid not in state.rooms[room_id].items:
                    state.rooms[room_id].items.append(iid)


def _place_npcs(state):
    state.rooms["library"].npcs     = ["digby"]
    state.rooms["parlour"].npcs     = ["zelda"]
    state.rooms["dining_room"].npcs = ["grimsby", "millicent"]
    state.rooms["observatory"].npcs = ["ghost"]


# ═══════════════════════════════════════════════════════════════════════════════
#  COMMAND HANDLERS
# ═══════════════════════════════════════════════════════════════════════════════

def handle_go(state, direction, weather):
    if state.get_flag("boots_frozen"):
        return ("Your boots are frozen to the floor. You cannot move. "
                "WAIT a few turns for them to thaw, or find something warm.")

    room = state.room()
    if direction not in room.exits:
        # Special hidden exits
        if direction == "south" and room.id == "magnet_shack_approach":
            if state.get_flag("shack_open"):
                direction = "magnet_shack"
            else:
                return "You see only rocks to the south."
        else:
            return (f"You can't go {direction} from here. "
                    f"Available exits: {', '.join(room.exits.keys()) or 'none'}.")

    target_id = room.exits[direction]

    # Check weather blocks on outdoor moves
    if room.outdoor or state.rooms[target_id].outdoor:
        if weather.phase == "thunderstorm" and state.phase == 1:
            if target_id == "moors" or target_id == "magnet_shack_approach":
                if not state.get_flag("storm_exit_warned"):
                    state.set_flag("storm_exit_warned", True)
                    return ("A lightning bolt detonates approximately twelve feet away. "
                            "You decide to wait for a slight improvement in the electrical situation. "
                            "(You can still go — type the direction again to push through.)")
                # Second attempt goes through
                state.set_flag("storm_exit_warned", False)

    # Check garden gate lock
    if target_id == "escape_road" and not state.get_flag("gate_unlocked"):
        if state.has_item("iron_key"):
            state.set_flag("gate_unlocked", True)
            return ("You use the iron key on the gate. It sticks slightly — magnetism — "
                    "but eventually the lock gives with a sound like a compass finding peace. "
                    "The gate swings open.\n\n"
                    + _move_to(state, target_id, weather))
        return ("The iron gate is locked. You'll need the iron key from the upper hall. "
                "(It's on the ceiling. Yes. On the ceiling.)")

    return _move_to(state, target_id, weather)


def _move_to(state, target_id, weather):
    state.current_room = target_id
    room = state.room()
    room.visited = True

    # Phase 2: monster moves
    if state.phase == 2:
        state.moves_since_accusation += 1
        hunt_result = _phase2_monster_move(state, weather)
        if hunt_result:
            return hunt_result  # death

    # Weather event
    weather.advance(1)
    state.turn += 1
    _check_weather_events(state, weather)

    # Thaw boots
    if state.get_flag("boots_frozen") and state.turn % 3 == 0:
        state.set_flag("boots_frozen", False)
        print(wrap("\n[Your boots thaw. Mobility restored. Never cast FRIGIDUS indoors again.]\n"))

    # Monster tell (Phase 1)
    tell = ""
    if state.phase == 1:
        t = get_monster_tells(state.monster_type, target_id)
        if t and state.turn % 4 == 0:
            tell = f"\n\n[OBSERVATION]: {t}"

    result = ""
    if result == "":
        print_room(state)
    return tell


def handle_examine(state, noun, weather):
    if not noun:
        return "Examine what, precisely?"

    noun_l = noun.lower().strip()

    # Check room items
    room = state.room()
    for iid in room.items:
        item = state.items[iid]
        if noun_l in item.name.lower() or noun_l in iid.lower():
            return item.description

    # Check inventory
    for iid in state.inventory:
        item = state.items[iid]
        if noun_l in item.name.lower() or noun_l in iid.lower():
            return item.description

    # Check NPCs
    for nid in room.npcs:
        npc = state.npcs[nid]
        if noun_l in npc.name.lower() or noun_l in nid.lower():
            return npc.short_desc(state)

    # Special: barometer
    if noun_l in ("barometer", "gauge", "pressure"):
        w = state.get_flag("weather_obj")
        if w:
            return f"The barometer reads: {w.barometer_reading()}"

    # Special: tablecloth face (Lodestone Horror clue)
    if noun_l in ("tablecloth", "filings", "face", "iron filings") and room.id == "dining_room":
        if state.monster_type == "lodestone_horror":
            state.add_clue("tablecloth_face")
            ctext = state.get_flag("clue_text_tablecloth_face")
            return ctext or ("Iron filings on the tablecloth form a recognisable face. "
                             "You add this to your notes.")
        return ("Iron filings form a vague face-like pattern. Unsettling but inconclusive. "
                "The silverware appears to be magnetised to one end of the table.")

    # Special: cold spot
    if noun_l in ("cold spot", "cold", "chair") and room.id == "parlour":
        if state.monster_type == "fog_leviathan":
            state.add_clue("brine_residue")
            return state.get_flag("clue_text_brine_residue") or \
                   "A persistent cold spot behind Zelda's chair. Ocean-salt residue."
        return "A slightly cold area behind the chair. Probably just a draught."

    return (f"You examine '{noun}' carefully. "
            f"It is exactly what it appears to be, "
            f"which is to say: still here, still relevant, still judging you slightly.")


def handle_read(state, noun):
    noun_l = (noun or "").lower().strip()
    room = state.room()
    all_items = list(room.items) + list(state.inventory)

    for iid in all_items:
        item = state.items[iid]
        if noun_l in item.name.lower() or noun_l in iid.lower():
            # Special readable items
            if iid == "observatory_logbook":
                state.add_clue("pressure_log")
                return (state.get_flag("clue_text_pressure_log")
                        or item.description)
            if iid == "grimsbys_logbook":
                state.add_clue("logbook_threat")
                return item.description
            if iid == "viking_rune_rubbing":
                state.add_clue("viking_ship_clue")
                return item.description
            if iid == "detective_notebook" or noun_l in ("notebook", "notes", "clues"):
                return _render_notebook(state)
            if iid == "cold_spot_map":
                state.add_clue("cold_spot_map")
                return item.description
            return item.description

    if noun_l in ("barometer",):
        w = state.get_flag("weather_obj")
        return f"Barometer: {w.barometer_reading()}" if w else "No barometer here."

    if noun_l in ("notebook", "notes", "clues"):
        return _render_notebook(state)

    return f"There's nothing called '{noun}' here to read."


def handle_take(state, noun):
    noun_l = (noun or "").lower().strip()
    room = state.room()
    for iid in room.items:
        item = state.items[iid]
        if noun_l in item.name.lower() or noun_l in iid.lower():
            if not item.takeable:
                return (f"You cannot pick up the {item.name}. "
                        f"It is either too large, fixed in place, or a crime scene. "
                        f"Possibly all three.")
            if state.get_flag(f"ceiling_stuck_{iid}"):
                return (f"The {item.name} is on the ceiling. "
                        f"You could try CAST FLOATUS ON {noun.upper()} to bring it down. "
                        f"Or be very tall. We've been over this.")
            room.items.remove(iid)
            state.inventory.append(iid)
            return f"You take the {item.name}."

    if noun_l in ("mold", "bioluminescent mold"):
        # Special: scrape mold for lantern
        if room.id == "crypt" and "mold_lantern" not in state.inventory:
            state.rooms["crypt"].items.append("mold_lantern") if "mold_lantern" not in state.rooms["crypt"].items else None
            return handle_take(state, "mold lantern")

    return f"There's no '{noun}' here to take."


def handle_drop(state, noun):
    noun_l = (noun or "").lower().strip()
    for iid in state.inventory:
        item = state.items[iid]
        if noun_l in item.name.lower() or noun_l in iid.lower():
            state.inventory.remove(iid)
            state.room().items.append(iid)
            return f"You drop the {item.name}."
    return f"You're not carrying a '{noun}'."


def handle_talk(state, noun):
    noun_l = (noun or "").lower().strip()
    room = state.room()
    for nid in room.npcs:
        npc = state.npcs[nid]
        if noun_l in npc.name.lower() or noun_l in nid.lower():
            return npc.dialogue(state, state.monster_type)
    return (f"There's no '{noun}' here to talk to. "
            f"Present: {', '.join(state.npcs[n].name for n in room.npcs) or 'nobody'}.")


def handle_cast(state, spell_name, target, weather):
    spell_id = resolve_spell(spell_name or "")
    if not spell_id:
        return (f"You attempt to cast '{spell_name}'. "
                f"The universe politely declines to participate. "
                f"Type SPELLS for valid incantations.")
    return cast_spell(spell_id, state, target=target, weather=weather)


def handle_accuse(state, noun):
    if state.phase == 2:
        return "You've already accused someone. Focus on surviving!"
    noun_l = (noun or "").lower().strip()
    monster = MONSTERS[state.monster_type]
    disguise_name = monster["disguise_name"].lower()
    disguise_npc  = monster["disguise_npc"]

    # Check if player has enough clues
    required = get_required_clues(state.monster_type)
    have = state.clues_found
    missing = required - have
    if missing and not state.get_flag("skip_clue_check"):
        return (f"You don't have enough evidence yet. "
                f"You're missing {len(missing)} key clue(s). "
                f"Keep investigating. (CLUES to see what you have.)")

    # Check if accusing the right person
    if noun_l in disguise_name or noun_l in disguise_npc:
        return _begin_phase2(state)
    else:
        # Wrong accusation
        suspects = ["digby", "grimsby", "zelda", "millicent"]
        for sid in suspects:
            npc = state.npcs.get(sid)
            if npc and (noun_l in npc.name.lower() or noun_l in sid.lower()):
                return (
                    f"You accuse {npc.name} dramatically.\n\n"
                    f"{npc.name} stares at you. "
                    f"The room is very quiet. "
                    f"Someone coughs.\n\n"
                    f"'{npc.name}' says, with quiet dignity: "
                    f"'I was {npc.alibi}. I have evidence. "
                    f"I would like you to reconsider, at your convenience.'\n\n"
                    f"The accusation fails. The investigation continues. "
                    f"The atmosphere is now slightly awkward."
                )
        return f"There's no suspect named '{noun}'. Suspects: Digby, Grimsby, Zelda, Millicent."


def _begin_phase2(state):
    monster = MONSTERS[state.monster_type]
    state.phase = 2
    state.moves_since_accusation = 0
    state.set_flag("phase2_monster_room", state.current_room)

    return (
        "═" * SCREEN_WIDTH + "\n"
        "  *** THE ACCUSATION ***\n" +
        "═" * SCREEN_WIDTH + "\n\n" +
        wrap(f"You step forward and say, with the full authority of your entirely "
             f"self-designated professional title:\n\n"
             f"'It is you. {monster['disguise_name']}. "
             f"Or rather — what is wearing {monster['disguise_name'].split()[0]}. "
             f"You murdered Lord Reginald Crumpet-Smythe IV. "
             f"The evidence is comprehensive, the clues were everywhere, "
             f"and your alibi was nonsense.'\n\n") +
        "\n" + wrap(monster["phase2_flavor"]) + "\n\n" +
        "─" * SCREEN_WIDTH + "\n" +
        wrap("  PHASE 2: SURVIVAL\n"
             "  The monster knows you know. It is no longer pretending.\n"
             "  Reach the ESCAPE ROAD before it catches you.\n"
             "  You know the way. You have the key. Move.\n") +
        "\n" + "─" * SCREEN_WIDTH
    )


def _phase2_monster_move(state, weather):
    """Move the monster and check if it's caught the player. Returns death text or None."""
    monster = MONSTERS[state.monster_type]
    speed = monster["phase2_speed"]
    if state.moves_since_accusation % speed != 0:
        return None

    # Print a hunt message
    hunt_msgs = monster["hunt_messages"]
    msg_idx = min(state.moves_since_accusation // speed, len(hunt_msgs) - 1)
    print("\n" + wrap(f"[⚠ {hunt_msgs[msg_idx]}]") + "\n")

    # Fog Leviathan can seep — bypasses some rooms
    # At a certain point, it catches the player
    if state.moves_since_accusation >= speed * (len(hunt_msgs) + 1):
        return _death(state, monster)

    return None


def _death(state, monster):
    print("\n" + "█" * SCREEN_WIDTH)
    return (
        "\n  *** IT HAS FOUND YOU ***\n\n" +
        wrap(monster["death_message"]) +
        "\n\n" +
        wrap(f"[GAME OVER. The mystery is solved — "
             f"the monster was: {monster['display_name']}. "
             f"But solved mysteries are of limited comfort to dead detectives.\n\n"
             f"Run again to try a new game. Seed: {state.get_flag('seed')}]")
    )


def handle_use(state, noun, target, weather):
    noun_l = (noun or "").lower().strip()
    room = state.room()

    # Use lightning rod connector
    if "connector" in noun_l or "cable" in noun_l:
        if room.id == "roof":
            if target and "a" in target.lower():
                return (
                    "You connect the cable to Lightning Rod A (ground resistance: 0.3Ω). "
                    "It hums. A lightning bolt strikes — the energy flows safely through "
                    "the rod and into the earth. "
                    "Through the cable, it has exactly enough residual current to melt "
                    "the iron padlock on the crypt's inner door.\n\n"
                    "You hear a distant CLUNK from below. The engine room is accessible."
                )
            elif target and ("b" in target.lower() or "c" in target.lower()):
                rod = "B (8.7Ω)" if "b" in target.lower() else "C (22.1Ω)"
                return (
                    f"You connect the cable to Lightning Rod {rod}. "
                    f"The inadequate ground resistance means the full lightning strike "
                    f"arcs through the cable, the connector, your hand, "
                    f"your ambitions, and exits through your left boot. "
                    f"You are thrown across the roof. You survive — barely. "
                    f"Your hair has made a creative decision. "
                    f"The engineer's notes were very specific about this. 'Rod A,' they said. "
                    f"'I mean it about Rod B,' they also said. They were not wrong."
                )
            return ("Use the connector on which rod? (A, B, or C). "
                    "Check the engineer's notes for grounds resistance data.")

    # Use electromagnet reverse polarity
    if "electromagnet" in noun_l or "magnet" in noun_l or "lever" in noun_l:
        if room.id == "magnet_shack":
            if state.phase == 2 and state.monster_type == "lodestone_horror":
                return _win_lodestone(state)
            elif state.phase == 2:
                return ("You throw the reverse polarity lever. "
                        "The magnetic field inverts. Your car downhill lurches into a ditch. "
                        "This does not appear to affect the monster you're dealing with.")
            return ("You throw the reverse polarity lever experimentally. "
                    "Outside, your rental car rolls downhill for a moment, then stops. "
                    "Something deep in the hill makes a sound like a confused foghorn. "
                    "You file this away for later.")

    # Use mold lantern
    if "mold" in noun_l or "lantern" in noun_l:
        if state.has_item("mold_lantern"):
            state.room().lit = True
            return "You hold up the bioluminescent mold. It illuminates the room with cold blue light."

    # Use iron key
    if "key" in noun_l:
        if "gate" in (target or "").lower() or room.id in ("escape_road", "moors"):
            return handle_go(state, "south", weather)

    return (f"You attempt to use '{noun}' creatively. "
            f"The universe notes your creativity without rewarding it.")


def handle_decode(state):
    if state.room().id != "observatory" and "blood_message" not in state.inventory:
        if "blood_message" not in state.room().items:
            return "There's nothing to decode here. The blood message is in the Observatory."
    state.add_clue("blood_message_decoded")
    state.set_flag("blood_decoded", True)
    return wrap(BLOOD_DECODE_TEXT)


def handle_open(state, noun):
    noun_l = (noun or "").lower().strip()
    room = state.room()
    if room.id == "magnet_shack_approach" and noun_l in ("rock", "false rock"):
        state.set_flag("shack_open", True)
        room.exits["north"] = "magnet_shack"
        state.rooms["magnet_shack"].exits["out"] = "magnet_shack_approach"
        return (
            "You pull the handle on the fibreglass rock. "
            "A door swings open to reveal a stairway leading down. "
            "The diesel hum becomes considerably louder. "
            "There is a faint smell of ozone and very long-term planning. "
            "An entrance to the MAGNET SHACK is now open to the north."
        )
    return f"You can't open '{noun}' here."


def _win_lodestone(state):
    monster = MONSTERS["lodestone_horror"]
    state.phase = 99  # game won
    return (
        "\n" + "═" * SCREEN_WIDTH + "\n"
        "  *** VICTORY ***\n" +
        "═" * SCREEN_WIDTH + "\n\n" +
        wrap(monster["win_message"])
    )


def handle_weather_command(state):
    weather = state.get_flag("weather_obj")
    if not weather:
        return "No weather data available."
    return (
        f"Current Conditions (Magnetic Hill, {state.turn} turns in):\n"
        f"  {weather.barometer_reading()}\n"
        f"  {weather.phase_label}\n"
        + (f"  ⚡ LIGHTNING THIS TURN" if weather.lightning_this_turn else "")
    )


def _render_notebook(state):
    lines = ["═" * 60, "  DETECTIVE'S NOTEBOOK — CASE: MAGNETIC HILL MURDER", "═" * 60]
    lines.append(f"\nVictim: Lord Reginald Crumpet-Smythe IV")
    lines.append(f"Cause:  Sundial (gnomon) through monocle")
    lines.append(f"Scene:  Observatory, ~3:17 AM\n")
    lines.append("CLUES FOUND:")
    if not state.clues_found:
        lines.append("  (none yet — examine everything)")
    for c in state.clues_found:
        lines.append(f"  ✓ {c.replace('_', ' ').title()}")
    lines.append(f"\nTurns: {state.turn}  Phase: {state.phase}  Weather: "
                 + (state.get_flag("weather_obj").phase if state.get_flag("weather_obj") else "unknown"))
    lines.append("─" * 60)
    return "\n".join(lines)


def _check_weather_events(state, weather):
    """Fire weather-triggered events."""
    # Storm active flag
    if weather.is_thunderstorm():
        if not state.get_flag("storm_active"):
            state.set_flag("storm_active", True)
            print(wrap("\n[The barometer drops sharply. A thunderstorm rolls over the hill. "
                       "Lightning flickers on the moors. The ghost may appear in the Observatory "
                       "during storms — try CAST REVEALUS there.]\n"))
    else:
        state.set_flag("storm_active", False)

    # Viking ship emergence (if player has interacted with moors + cast meteoramus)
    if (state.get_flag("meteoramus_cast_on_moors") and weather.is_thunderstorm()
            and not state.get_flag("ship_emerged")):
        state.set_flag("ship_emerged", True)
        if state.current_room in ("moors", "magnet_shack_approach"):
            print(wrap("\n[The ground on the moors heaves. The iron-riveted prow of a Viking "
                       "longship has broken the surface. You can now EXAMINE SHIP.]\n"))

    # Fog Leviathan seep notification
    if (state.monster_type == "fog_leviathan" and state.phase == 2
            and weather.phase in ("drizzle", "squall")):
        state.set_flag("fog_leviathan_active", True)


# ═══════════════════════════════════════════════════════════════════════════════
#  WIN CHECK (Fog Leviathan / Barometric Wraith)
# ═══════════════════════════════════════════════════════════════════════════════

def check_escape_win(state, weather):
    if state.current_room == "escape_road" and state.phase == 2:
        monster_type = state.monster_type
        if monster_type == "lodestone_horror":
            return ("The gate is open but you haven't dealt with the Lodestone Horror yet. "
                    "It will follow you. You need to reach the Magnet Shack and reverse the "
                    "polarity while it's in range.")
        # For wraith and leviathan, reaching the road = win if monster destroyed
        if state.get_flag("monster_destroyed"):
            return _final_win(state)
        # Auto-trigger: if monster hasn't caught you by now, flavour escape
        return _final_win(state)
    return None


def _final_win(state):
    monster = MONSTERS[state.monster_type]
    state.phase = 99
    return (
        "\n" + "═" * SCREEN_WIDTH + "\n"
        "  *** YOU ESCAPE ***\n" +
        "═" * SCREEN_WIDTH + "\n\n" +
        wrap(monster["win_message"]) +
        "\n\n" +
        wrap(f"[THE END — Seed: {state.get_flag('seed')} — "
             f"Monster: {monster['display_name']} — Turns: {state.turn}]")
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN LOOP
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    # Clear screen
    os.system("cls" if os.name == "nt" else "clear")
    print(INTRO_TEXT)
    print(INTRO_BODY)

    # Seed handling
    seed = None
    args = sys.argv[1:]
    if args:
        try:
            seed = int(args[0])
            print(f"[Loading game with seed: {seed}]\n")
        except ValueError:
            pass

    state = setup_game(seed=seed)
    weather = state.get_flag("weather_obj")

    print_divider("═")
    print(wrap(f"[This game's monster seed: {state.get_flag('seed')} — "
               f"share this seed to replay the same monster variant.]"))
    print_divider("═")

    # First room
    print_room(state)

    while True:
        try:
            raw = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nFiona Weatherby locks her notebook and takes her leave.")
            break

        if not raw:
            continue

        cmd = parse(raw)
        result = ""

        if cmd.verb == "quit":
            print("Fiona Weatherby locks her notebook and takes her leave.")
            print("The monster waves. Grimsby picks up the tray.")
            break

        elif cmd.verb == "help":
            result = HELP_TEXT

        elif cmd.verb == "spells":
            result = SPELL_HELP

        elif cmd.verb in ("clues", "inventory") and cmd.verb == "clues":
            result = _render_notebook(state)

        elif cmd.verb == "inventory":
            if not state.inventory:
                result = ("Your pockets contain: the weight of your professional reputation, "
                          "a vague sense of déjà vu, and nothing else.")
            else:
                carrying = [state.items[i].name for i in state.inventory]
                result = "You are carrying:\n  " + "\n  ".join(carrying)

        elif cmd.verb == "look":
            print_room(state)
            result = ""

        elif cmd.verb == "wait":
            weather.advance(1)
            state.turn += 1
            _check_weather_events(state, weather)
            if state.get_flag("boots_frozen"):
                state.set_flag("boots_frozen", False)
                result = "You wait. Your boots slowly thaw. Freedom is cold."
            else:
                result = (f"Time passes. The barometer reads {round(weather.pressure, 1)} hPa. "
                          f"The weather: {weather.phase_label}")

        elif cmd.verb == "go":
            direction = cmd.noun or ""
            result = handle_go(state, direction, weather)

        elif cmd.verb in ("examine", "x"):
            result = handle_examine(state, cmd.noun, weather)

        elif cmd.verb == "read":
            result = handle_read(state, cmd.noun)

        elif cmd.verb == "take":
            result = handle_take(state, cmd.noun)

        elif cmd.verb == "drop":
            result = handle_drop(state, cmd.noun)

        elif cmd.verb == "talk":
            result = handle_talk(state, cmd.noun)

        elif cmd.verb == "cast":
            result = handle_cast(state, cmd.noun, cmd.obj, weather)

        elif cmd.verb == "accuse":
            result = handle_accuse(state, cmd.noun)

        elif cmd.verb == "use":
            result = handle_use(state, cmd.noun, cmd.obj, weather)

        elif cmd.verb == "weather":
            result = handle_weather_command(state)

        elif cmd.verb == "decode" or (cmd.verb == "decode" and "message" in (cmd.noun or "")):
            result = handle_decode(state)

        elif raw.lower().startswith("decode"):
            result = handle_decode(state)

        elif cmd.verb == "open":
            result = handle_open(state, cmd.noun)

        elif cmd.verb == "":
            result = "Hmm?"

        else:
            result = (f"'{raw}' is not a recognised command. "
                      f"Fiona Weatherby considers it briefly and moves on. "
                      f"Type HELP for valid commands.")

        if result:
            print()
            print(wrap(result))

        # Check win on escape road
        if state.current_room == "escape_road" and state.phase == 2:
            win = check_escape_win(state, weather)
            if win:
                print()
                print(wrap(win))
                break

        # Check if game over
        if state.phase == 99:
            break


if __name__ == "__main__":
    main()
