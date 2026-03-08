"""spells.py — Spell system for Magnetic Hill Mystery

All incantations cast via: cast <spell> [on <target>]

The Magnetic Hill causes a 30% misfire chance in magnetic zones.
Misfires are comedic but never immediately fatal.
"""

import random

# ── Spell registry ───────────────────────────────────────────────────────────
#   Each spell: id, incantations (aliases), handler function name, needs_target
SPELLS = {
    "luminos":   {"aliases": ["luminos", "light", "illuminate"],       "target": False},
    "floatus":   {"aliases": ["floatus", "float", "levitate"],         "target": True },
    "frigidus":  {"aliases": ["frigidus", "freeze", "cold"],           "target": False},
    "revealus":  {"aliases": ["revealus", "reveal", "unveil"],         "target": False},
    "convincus": {"aliases": ["convincus", "convince", "persuade"],    "target": True },
    "meteoramus":{"aliases": ["meteoramus", "weather", "tempestus"],   "target": False},
    "boreas":    {"aliases": ["boreas", "wind", "northwind"],          "target": False},
}

def resolve_spell(incantation: str):
    """Return canonical spell id from any alias, or None."""
    inc = incantation.strip().lower()
    for spell_id, data in SPELLS.items():
        if inc in data["aliases"]:
            return spell_id
    return None


def misfire_roll(state) -> bool:
    """Return True if the spell misfires (30% in magnetic zones, 5% elsewhere)."""
    chance = 0.30 if state.is_magnetic_zone() else 0.05
    return random.random() < chance


# ── Misfire messages ─────────────────────────────────────────────────────────
LUMINOS_MISFIRES = [
    "LUMINOS! A brilliant light floods... the room you just came from. Helpful.",
    "LUMINOS! Your left shoe becomes briefly and inexplicably luminous.",
    "LUMINOS! The darkness thickens, offended. A small bat applauds.",
]

FLOATUS_MISFIRES = [
    "FLOATUS! The item rises majestically to the ceiling and stays there, "
    "defying all future retrieval attempts with smug serenity.",
    "FLOATUS! You float slightly instead. Your feet leave the floor for an "
    "unsettling three seconds before gravity files a complaint.",
    "FLOATUS! Nearby dust motes levitate. They seem pleased about this.",
]

REVEALUS_MISFIRES = [
    "REVEALUS! Hidden writing appears — it's your own grocery list from last Tuesday. "
    "Milk, eggs, bread, and 'FIND BETTER JOB'. You didn't know it was in your coat.",
    "REVEALUS! The spell reveals that this wall is, in fact, a wall. Groundbreaking.",
    "REVEALUS! Your deepest insecurity becomes visible to you for a moment, then politely "
    "fades. The room has the good grace not to comment.",
]

CONVINCUS_MISFIRES = [
    "CONVINCUS! You successfully persuade the chandelier. It sways with enthusiasm. "
    "It is very on your side now. Unfortunately it has no testimony to offer.",
    "CONVINCUS! The spell hits the wrong target entirely — a nearby chair is now "
    "deeply convinced to help you, and leans forward slightly in support.",
    "CONVINCUS! The floorboards creak in a way that suggests they've been swayed "
    "by your argument but want to sleep on it.",
]


# ── Spell handlers ───────────────────────────────────────────────────────────
def cast_luminos(state, target=None, weather=None):
    room = state.room()
    if misfire_roll(state):
        return random.choice(LUMINOS_MISFIRES)
    if not room.dark:
        return ("LUMINOS! Light fills the room. The room was already lit. "
                "The spell feels slightly embarrassed.")
    room.lit = True
    return ("LUMINOS! Pale golden light blooms from your outstretched hand, "
            "illuminating the room. You can now see everything — "
            "including a spider that was very much minding its own business.")


def cast_floatus(state, target=None, weather=None):
    if not target:
        return "Cast floatus on what, exactly? The air? The general concept of gravity?"
    if misfire_roll(state):
        msg = random.choice(FLOATUS_MISFIRES)
        # If it's the ceiling-stick misfire, mark item as ceiling-stuck
        if target and target in state.room().items:
            state.set_flag(f"ceiling_stuck_{target}", True)
        return msg
    # Attempt to levitate target item
    room = state.room()
    if target in room.items:
        state.set_flag(f"floating_{target}", True)
        return (f"FLOATUS! The {target} rises gently into the air, rotating slowly "
                f"with an air of self-importance. You can now reach things "
                f"that were previously beneath it.")
    if target in state.inventory:
        state.set_flag(f"floating_{target}", True)
        return (f"FLOATUS! The {target} floats out of your hand and hovers "
                f"patiently nearby like an eager intern.")
    return f"There's no {target} here to float."


def cast_frigidus(state, target=None, weather=None):
    if weather:
        return weather.frigidus_effect(state)
    return "The air cools slightly. A nearby moth puts on an imaginary coat."


def cast_revealus(state, target=None, weather=None):
    if misfire_roll(state):
        return random.choice(REVEALUS_MISFIRES)
    room = state.room()

    # Check for hidden messages in this room
    hidden_key = f"hidden_message_{room.id}"
    if state.get_flag(hidden_key):
        msg = state.get_flag(hidden_key)
        state.set_flag(f"revealed_{room.id}", True)
        return f"REVEALUS! Hidden text shimmers into visibility:\n\n  {msg}"

    # Check for ghost communication during storm
    if room.id == "observatory" and weather and weather.is_thunderstorm():
        return cast_revealus_ghost(state)

    return ("REVEALUS! You look around expectantly. The room declines to "
            "reveal anything new. It has already told you everything it knows "
            "and would appreciate some privacy.")


def cast_revealus_ghost(state):
    """Special: translates ghost compass-direction speech."""
    state.set_flag("ghost_decoded", True)
    state.add_clue("ghost_testimony")
    return (
        "REVEALUS! A translucent shape coalesces — Lord Reginald Crumpet-Smythe IV, "
        "looking both deceased and mildly put out about it.\n\n"
        "  Ghost: 'NORTH-NORTHWEST. SOUTH. DUE EAST. NORTHWEST.'\n\n"
        "The spell helpfully subtitles this:\n\n"
        "  [Translation: 'IT WAS NOT HUMAN. THE COLD CAME FIRST. "
        "CHECK THE TABLECLOTH.']\n\n"
        "The ghost glances at the tablecloth, nods vigorously, then dissipates "
        "with the air of someone who has finally filed a very important complaint form."
    )


def cast_convincus(state, target=None, weather=None):
    if not target:
        return "Convince whom? The moths? They're already on your side."
    if misfire_roll(state):
        return random.choice(CONVINCUS_MISFIRES)

    npc_map = {npc.id: npc for npc in state.npcs.values()}
    # Try to find NPC by name fragment
    for nid, npc in state.npcs.items():
        if target.lower() in npc.name.lower() or target.lower() in nid.lower():
            if nid == state.monster_type and state.phase == 1:
                # Convincing the monster-in-disguise has a special tell
                state.set_flag("convincus_monster_used", True)
                return (f"CONVINCUS! {npc.name} sways slightly, as if buffeted by "
                        f"an internal wind. For just a moment, something flickers "
                        f"behind their eyes — something old, and not particularly fond "
                        f"of being persuaded by mortals. They recover and smile thinly. "
                        f"'Quite a peculiar little parlour trick,' they say, "
                        f"straightening their lapel (which is frost-covered).")
            npc.convinced = True
            return (f"CONVINCUS! {npc.name} blinks, then becomes remarkably agreeable. "
                    f"They will answer one question honestly before the spell fades. "
                    f"Try: TALK TO {npc.name.split()[0].upper()}")
    return f"There's no '{target}' here to convince. Try being normally persuasive."


def cast_meteoramus(state, target=None, weather=None):
    if weather:
        return weather.meteoramus_effect(state)
    return ("METEORAMUS! You gesture dramatically at the sky. The sky is unimpressed "
            "and continues doing whatever it was doing.")


def cast_boreas(state, target=None, weather=None):
    if weather:
        return weather.boreas_effect(state)
    return ("BOREAS! A wind stirs. It seems unsure which direction it's supposed "
            "to be going and settles for 'roughly sideways'.")


# ── Dispatch table ───────────────────────────────────────────────────────────
SPELL_HANDLERS = {
    "luminos":    cast_luminos,
    "floatus":    cast_floatus,
    "frigidus":   cast_frigidus,
    "revealus":   cast_revealus,
    "convincus":  cast_convincus,
    "meteoramus": cast_meteoramus,
    "boreas":     cast_boreas,
}


def cast_spell(spell_id: str, state, target=None, weather=None) -> str:
    handler = SPELL_HANDLERS.get(spell_id)
    if not handler:
        return f"You mutter '{spell_id}' with great conviction. Nothing happens."
    return handler(state, target=target, weather=weather)


# ── Spell help text ──────────────────────────────────────────────────────────
SPELL_HELP = """
KNOWN INCANTATIONS:
  cast luminos          — Illuminates dark rooms
  cast floatus on <x>   — Levitates an item (useful for retrieving things)
  cast frigidus         — Lowers temperature; can freeze water
  cast revealus         — Reveals hidden writing or translates the ghost
  cast convincus on <x> — Temporarily persuades an NPC to cooperate
  cast meteoramus       — Nudges the weather cycle (unreliable near the hill)
  cast boreas           — Summons a north wind (also unreliable near the hill)

NOTE: Spells have a 30% misfire rate inside magnetic zones.
The hill's electromagnet is not sorry about this.
"""
