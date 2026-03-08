"""monster_profiles.py — The three randomised culprits for Magnetic Hill Mystery

Each monster has:
  - id, display_name: internal id and human disguise name
  - tells: room-specific environmental clues (appear based on monster_type flag)
  - clues: clue ids + their discovery text, specific to this monster
  - weakness_description: how to defeat it in Phase 2
  - phase2_speed: turns between each monster move (lower = faster)
  - death_message: what happens when it catches you
  - win_message: flavour text on successful escape
  - ghost_translation: what the ghost says (varies by monster)
"""

MONSTERS = {

    # ─────────────────────────────────────────────────────────────────────
    "barometric_wraith": {
        "id": "barometric_wraith",
        "disguise_npc": "digby",
        "display_name": "THE BAROMETRIC WRAITH",
        "disguise_name": "Prof. Humbolt Digby",

        # Environmental tells (shown in room descriptions when this monster is active)
        "tells": {
            "any":          "The barometer needle gives a nervous little twitch as Prof. Digby enters.",
            "observatory":  "Near Digby, the pressure-gauge on the weather station spins freely, "
                            "even though it is clearly not that kind of gauge.",
            "library":      "The barometric pressure drop when Digby stood here flattened "
                            "a small stack of books by partial vacuum. He blamed the draught.",
        },

        # Clues the player can find (clue_id: discovery_text)
        "clues": {
            "pressure_log": (
                "PRESSURE LOG (Observatory logbook, page 12):\n"
                "'3:14 AM — Pressure at crime scene dropped 28 hPa in 90 seconds. "
                "No meteorological explanation. Subject found dead at 3:16 AM. "
                "Barometer needle melted into S-shape. Classic Wraith signature. "
                "If anyone reads this: it was not lightning. — R.C.S. IV'\n\n"
                "He wrote this right before he died. On the bright side, "
                "his handwriting held together until the very last full stop."
            ),
            "sweat_sample": (
                "Tucked under Digby's chair: a handkerchief with an unusual residue. "
                "It smells of low-pressure air and faintly of stratosphere. "
                "Normal people's sweat does not smell like the upper troposphere. "
                "You note this in your detective's journal, next to 'suspicious'."
            ),
            "ghost_testimony": None,  # filled by ghost decode
        },

        "required_clues": {"pressure_log", "sweat_sample", "ghost_testimony"},

        "weakness_description": (
            "The Barometric Wraith destabilises in HIGH-PRESSURE conditions (≥1020 hPa). "
            "During its weakness window: cast FRIGIDUS in the Engine Room, then connect "
            "the correctly grounded lightning rod. The pressure spike will unravel its form."
        ),

        "phase2_speed": 4,   # moves every 4 turns (moderate)

        "phase2_flavor": (
            "The Professor drops his tweeds. Literally. They fall to the floor, empty. "
            "In their place: a column of churning air that smells of a barometer factory "
            "and bad decisions. It screams — the sound is like a pressure equalisation "
            "event in a submarine. Everyone nearby finds this upsetting."
        ),

        "hunt_messages": [
            "A pressure wave rolls through the corridor. Your ears pop unpleasantly.",
            "The barometer on the wall shatters. The Wraith is getting closer.",
            "The air in the next room has been evacuated. You hear a distant shriek of isobars.",
            "Your hair stands on end. The Wraith is in the adjacent room.",
        ],

        "death_message": (
            "The Barometric Wraith catches you in the east corridor. "
            "The pressure differential is instant and total. "
            "You are found later, slightly flattened, with an expression of "
            "profound scientific interest. Your notes, however, survive. "
            "They are very good notes."
        ),

        "win_message": (
            "The spike of high pressure — real, cold, Atlantic high — "
            "tears the Wraith apart like a weather balloon meeting a jet turbine. "
            "It screams in isobars. Prof. Digby's empty tweed jacket flutters "
            "to the floor. You grab your coat, your notes, and your dignity "
            "(two of three), and run for the driveway.\n\n"
            "Your rental car is still rolling uphill, but you stop it with a rock "
            "and drive to the nearest town, where you order the largest possible "
            "amount of hot soup and file the strangest insurance claim "
            "in Nova Scotia history."
        ),
    },

    # ─────────────────────────────────────────────────────────────────────
    "lodestone_horror": {
        "id": "lodestone_horror",
        "disguise_npc": "grimsby",
        "display_name": "THE LODESTONE HORROR",
        "disguise_name": "Grimsby the Butler",

        "tells": {
            "any":          "Metal objects subtly drift toward Grimsby as he passes.",
            "dining_room":  "The iron filings on the tablecloth have rearranged "
                            "themselves into a face. It looks a bit like Grimsby. "
                            "The fork beside it is pressed flat.",
            "library":      "All the compass-shaped bookmarks point 270° — due west — "
                            "whenever Grimsby is in or near this room.",
        },

        "clues": {
            "tablecloth_face": (
                "The tablecloth bears a pattern in iron filings — a face, "
                "angular and magnetic, with eyes that seem to track your movement "
                "only because you're wearing a belt buckle. "
                "Lord Reginald wrote in the margin of an adjacent place card: "
                "'The Butler did it. Literally. I mean literally not metaphorically. "
                "It is made of magnet. Grimsby is a magnet creature. I cannot stress this enough.'\n\n"
                "In retrospect, this was a very clear note."
            ),
            "compass_lock": (
                "The compass in your pocket locks onto 270° — due west — "
                "whenever you stand within 10 feet of Grimsby. "
                "True magnetic north from here should be about 347°. "
                "The 77-degree discrepancy isn't the hill. "
                "It's him. You write this down and underline it twice."
            ),
            "ghost_testimony": None,
        },

        "required_clues": {"tablecloth_face", "compass_lock", "ghost_testimony"},

        "weakness_description": (
            "The Lodestone Horror is defeated by REVERSE POLARITY. "
            "Use the electromagnet in the Magnet Shack — throw the REVERSE POLARITY lever "
            "while the Horror is within the shack's magnetic field radius. "
            "Its coherence will collapse. This also explains Magnetic Hill to tourists, "
            "which is a bonus."
        ),

        "phase2_speed": 3,   # faster (magnetism moves efficiently)

        "phase2_flavor": (
            "Grimsby's silver tray falls to the floor with a clang. His form "
            "ripples — then expands, iron filings spiralling outward from a "
            "dark core like a time-lapse of a magnet dropped in sand. "
            "It is very tall. It is not smiling, though it is hard to tell "
            "with a creature made of magnetised rock. "
            "Every metal object in the room lurches toward it."
        ),

        "hunt_messages": [
            "The silverware in the next room rattles violently.",
            "Your keys are being pulled sideways through your pocket.",
            "A grandfather clock topples over in the direction you came from.",
            "The door handle is warm and vibrating. Something magnetic is just outside.",
        ],

        "death_message": (
            "The Lodestone Horror catches you near the moors. "
            "The attraction is, in the most literal sense, irresistible — "
            "your belt buckle, keys, pen, and the decorative button on your coat "
            "are absorbed first. You shortly follow. "
            "Future geologists will find you incorporated into the hill's substrate, "
            "which would have been fascinating if you were not in it."
        ),

        "win_message": (
            "The electromagnet hums — then SHRIEKS — then the polarity inverts "
            "with a sound like the world's largest refrigerator door being slammed. "
            "The Lodestone Horror comes apart at the seams, iron filings spraying "
            "across the moor in every direction. Grimsby's uniform falls, empty, "
            "in the heather.\n\n"
            "The Magnetic Hill effect immediately intensifies — the shack's magnet "
            "is now running backwards. Your car rolls downhill correctly. "
            "You drive away at considerable speed, "
            "giving a one-star Trip Advisor review for 'atmosphere, murder rate.'"
        ),
    },

    # ─────────────────────────────────────────────────────────────────────
    "fog_leviathan": {
        "id": "fog_leviathan",
        "disguise_npc": "zelda",
        "display_name": "THE FOG LEVIATHAN",
        "disguise_name": "Madame Zelda Vex",

        "tells": {
            "any":          "Tendrils of fog seem to follow Madame Zelda at shin height, "
                            "even indoors. She claims it's 'mystical ambience.' It smells of the sea.",
            "parlour":      "The cold spot near Zelda is persistent, localized, and smells "
                            "of deep ocean brine — unusual for a hilltop in New Brunswick.",
            "crypt":        "Fog seeps under the crypt door whenever Zelda approaches, "
                            "as if heralding her. She insists this is coincidence.",
        },

        "clues": {
            "brine_residue": (
                "Behind Zelda's chair: a persistent cold spot and a salt-tide residue "
                "on the floorboards. The pattern suggests something large evaporated here. "
                "The residue is ocean brine — specific gravity 1.025 g/mL, "
                "characteristic of deep Atlantic water. "
                "This is 200 km inland. You write three question marks in your journal "
                "and then a fourth, just to be thorough."
            ),
            "cold_spot_map": (
                "A hand-drawn floorplan of the manor, found folded in the fireplace. "
                "Someone has marked cold spots with blue X's — they form a trail "
                "directly through every room Zelda has visited tonight. "
                "The handwriting is dated three days ago. "
                "Lord Reginald drew this. It is his last known artistic work. "
                "It is not his best, but it is certainly his most relevant."
            ),
            "ghost_testimony": None,
        },

        "required_clues": {"brine_residue", "cold_spot_map", "ghost_testimony"},

        "weakness_description": (
            "The Fog Leviathan cannot enter fire-lit rooms — fire disperses its cohesion. "
            "To destroy it: lure it outdoors during a THUNDERSTORM, "
            "then cast BOREAS to generate a true north wind. "
            "The Leviathan is a maritime fog entity — cold continental air tears it apart. "
            "This is, scientifically, just what happens when maritime fog meets a cold front."
        ),

        "phase2_speed": 5,   # slower, but seeps through walls (bypasses some exits)
        "phase2_seep": True, # can bypass certain locked doors as fog

        "phase2_flavor": (
            "Madame Zelda smiles — too wide — then simply... spreads. "
            "Her outline blurs, wisps, and expands into a rolling fog bank "
            "that fills the doorway floor to ceiling. Two vast eyes coalesce within it, "
            "ancient and oceanic. The crystal ball rolls off the table and "
            "shatters, and the fog sighs, which is the most unsettling thing "
            "you've experienced and you once attended a faculty meeting."
        ),

        "hunt_messages": [
            "Fog seeps under the door to your east. It smells of deep ocean.",
            "The temperature drops five degrees. The Leviathan is close.",
            "A foghorn sound echoes through the manor. Inside. On a hill. In a storm.",
            "Cold brine moisture coats the walls of the corridor you just left.",
        ],

        "death_message": (
            "The Fog Leviathan finds you in the library. "
            "The fog is gentle about it, which is somehow worse than violence. "
            "You simply... become cold. Then very cold. Then an interesting "
            "temperature-related statistic in the New Brunswick coroner's report. "
            "Your detective's notebook is found preserved in a block of sea ice. "
            "The case notes are excellent. They don't help."
        ),

        "win_message": (
            "The north wind hits the Leviathan like a wall of atmospheric spite. "
            "Cold, dry, continental air meets the warm maritime fog entity with "
            "the enthusiasm of two weather fronts that have been waiting to meet. "
            "The Leviathan shreds apart with a sound like a wave breaking on rock. "
            "Zelda's turban lands in a puddle.\n\n"
            "You stand on the moors, soaked, vindicated, and shivering. "
            "Your car is at the bottom of the hill, correctly parked for once. "
            "You get in, dry your face with a map, and drive south. "
            "The radio plays something cheerful. You turn it off. You've earned silence."
        ),
    },
}


def get_monster_tells(monster_type: str, room_id: str):
    """Return a monster's environmental tell for a given room, or None."""
    m = MONSTERS.get(monster_type, {})
    tells = m.get("tells", {})
    return tells.get(room_id) or tells.get("any")


def get_required_clues(monster_type: str) -> set:
    return MONSTERS[monster_type]["required_clues"]
