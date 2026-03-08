"""content.py — All rooms, items, puzzle logic for Magnetic Hill Mystery

Item descriptions are sarcastic/funny AND functionally informative,
per the design brief. Every item earns its place.
"""

from engine import Room, Item, GameState


# ═══════════════════════════════════════════════════════════════════════════════
#  ITEMS
# ═══════════════════════════════════════════════════════════════════════════════

def build_items():
    return {

    # ── Investigation tools ────────────────────────────────────────────────
    "detective_notebook": Item(
        id="detective_notebook",
        name="Detective's Notebook",
        description=(
            "A small leather notebook with 'CASE NOTES' embossed on the cover "
            "in letters you had embossed yourself, because you are that kind of detective. "
            "It contains your clues, suspect summaries, and a doodle of a cat "
            "that you drew during the carriage ride and now can't stop looking at. "
            "Functional: shows your current clues. Try: READ NOTEBOOK."
        ),
        takeable=True, magnetic=False,
    ),

    "compass": Item(
        id="compass",
        name="Brass Compass",
        description=(
            "A genuine Victorian brass compass, the kind that is supposed to be "
            "reassuringly accurate and is currently pointing 40 degrees off true north "
            "because of the hill's magnetic anomaly, which it is handling very badly. "
            "The needle spins like it's auditioning for a role in a disaster. "
            "Useful for magnetic declination puzzles if you apply the 40° correction. "
            "Current reading: wildly optimistic."
        ),
        takeable=True, magnetic=True,
    ),

    "astronomy_almanac": Item(
        id="astronomy_almanac",
        name="Astronomy Almanac (1987)",
        description=(
            "A battered almanac titled 'Stars and Their Whereabouts, 1987 Edition.' "
            "It is 39 years out of date in one specific and somewhat embarrassing way: "
            "the precession tables are wrong. However, Polaris's position is fine — "
            "Polaris barely moves. The almanac is smug about this. "
            "Contains: Polaris bearing data (353° true north from this latitude), "
            "star-rise tables, and a recipe for astronomical shortbread cookies "
            "that someone has annotated 'DO NOT MAKE THESE' in red."
        ),
        takeable=True,
    ),

    # ── Observatory (crime scene) ──────────────────────────────────────────
    "sundial": Item(
        id="sundial",
        name="Ornate Sundial (Partial)",
        description=(
            "A heavy bronze sundial — or rather, the base of one. "
            "The gnomon is currently lodged in the late Lord Reginald's monocle, "
            "which is lodged in the late Lord Reginald, which is "
            "a crime scene and not something you should pick up. "
            "The base itself is cold and faintly magnetised. "
            "There are engravings along the rim in what appears to be Old Norse. "
            "Viking sundials were, historically, used for navigation. "
            "This one has had a more eventful career than most."
        ),
        takeable=False, magnetic=True,
    ),

    "chalk_circle": Item(
        id="chalk_circle",
        name="Chalk Circle (Drawn)",
        description=(
            "A perfect circle drawn in chalk on the observatory floor, "
            "diameter approximately 2 metres. Inside: iron filings "
            "arranged in concentric rings, a compass bearing of 270° "
            "marked with an arrow, and the word 'LATE' written in "
            "what you hope is rust. "
            "You cannot pick up a chalk circle. You are aware it is not that kind of item. "
            "But you can EXAMINE it repeatedly, which is what detectives do."
        ),
        takeable=False, magnetic=True,
    ),

    "pressure_gauge": Item(
        id="pressure_gauge",
        name="Mercury Barometer",
        description=(
            "A tall mercury barometer mounted to the wall, the kind that is so "
            "old it is probably a health hazard just from proximity. "
            "The mercury column currently reads whatever the weather is doing. "
            "The dial has four zones: FAIR, CHANGE, RAIN, and STORMY, plus a "
            "fifth zone someone has labeled 'SOMETHING IS VERY WRONG' "
            "in extremely small handwriting. You note this zone exists in the ≤980 hPa range. "
            "Try: READ BAROMETER for a current reading."
        ),
        takeable=False,
    ),

    "observatory_logbook": Item(
        id="observatory_logbook",
        name="Observatory Logbook",
        description=(
            "Lord Reginald's logbook of atmospheric measurements, "
            "kept with meticulous care right up until page 47, where the handwriting "
            "suddenly becomes urgent and slightly diagonal. "
            "Page 12 is of particular interest to a detective. "
            "The final entry trails off mid-sentence, which is the most "
            "ominous thing a logbook can do and Reginald would have hated "
            "the grammatical incompleteness of it. "
            "Try: READ LOGBOOK."
        ),
        takeable=True,
    ),

    "blood_message": Item(
        id="blood_message",
        name="Message in Blood (Wall)",
        description=(
            "Scrawled on the observatory wall in what is definitely blood "
            "and definitely not ketchup, a series of symbols: "
            "encoded text that the late Lord Reginald apparently had the presence of mind "
            "to write while dying, which says something admirable about his commitment "
            "to documentation. "
            "The symbols are in a simple Caesar cipher — shifted 7 positions. "
            "You can attempt to decode it (try: DECODE MESSAGE), "
            "or cast REVEALUS to have the spell do the heavy lifting. "
            "Either approach is equally valid. One requires more brain."
        ),
        takeable=False,
    ),

    # ── Library items ──────────────────────────────────────────────────────
    "engineer_notes": Item(
        id="engineer_notes",
        name="Engineer's Notes (Folded)",
        description=(
            "A sheaf of engineering drawings folded to the size of a pamphlet "
            "advertising something deeply boring, which was presumably intentional. "
            "Inside: complete wiring diagrams for three lightning rods on the property, "
            "their ground resistances (Rod A: 0.3Ω, Rod B: 8.7Ω, Rod C: 22.1Ω), "
            "and a note: 'ONLY ROD A IS CORRECTLY GROUNDED. DO NOT USE B OR C "
            "IN LIVE CONDITIONS. I KNOW THIS SEEMS OBVIOUS. I AM WRITING IT ANYWAY.' "
            "Below that, underlined: 'I MEAN IT ABOUT ROD B.'"
        ),
        takeable=True,
    ),

    "magnetic_map": Item(
        id="magnetic_map",
        name="Magnetic Anomaly Map",
        description=(
            "A hand-drawn topographic map of Magnetic Hill and surroundings, "
            "annotated with isogonic lines showing local magnetic declination. "
            "The hill's anomaly creates a 40° eastward deviation from true north "
            "in the immediate vicinity — a fact marked so many times on this map, "
            "in increasingly insistent handwriting, that the paper is slightly worn. "
            "On the back: 'To navigate by compass here, add 40° to any bearing. "
            "Or use Polaris. Or get a better hill. — H.D.'"
        ),
        takeable=True,
    ),

    "cold_spot_map": Item(
        id="cold_spot_map",
        name="Handdrawn Floorplan (With Blue X's)",
        description=(
            "A manor floorplan covered in blue X marks — Lord Reginald's cold spot "
            "survey, apparently conducted over three evenings before his death. "
            "The X's trace a path through the parlour, the hallway, "
            "and up to the Observatory. Dated three days ago. "
            "He has also marked his own bedroom with a blue X, added a question mark, "
            "then crossed it out, then added 'ZELDA???', then crossed that out, "
            "then written 'I need more data.' He did not get more data."
        ),
        takeable=True,
        properties={"clue_id": "cold_spot_map"},
    ),

    # ── Crypt ──────────────────────────────────────────────────────────────
    "mold_lantern": Item(
        id="mold_lantern",
        name="Bioluminescent Mold Clump",
        description=(
            "A clump of bioluminescent mold scraped from the crypt wall, "
            "stored in an old jam jar because you are resourceful. "
            "It emits a cold blue-green light sufficient to read by, "
            "see by, and feel mildly unsettled by. "
            "Scientific basis: Panellus stipticus, a real bioluminescent fungus "
            "that actually does this. Your university education is paying off. "
            "Partially. Slightly. In a jar."
        ),
        takeable=True,
    ),

    "viking_rune_rubbing": Item(
        id="viking_rune_rubbing",
        name="Rune Rubbing (Paper)",
        description=(
            "A charcoal rubbing of the Viking runes on the crypt wall, "
            "taken with a piece of paper and a stick of charcoal "
            "you found behind a very old candelabra. "
            "The runes, when translated — and you have just translated them "
            "from Old Norse using Professor Digby's abandoned phrasebook, "
            "which was just sitting there — read: "
            "'HERE LIES THE IRON VESSEL OF THORVALD THE EXTENSIVELY MAGNETIC. "
            "DO NOT EXCITE IT. WE MEAN THIS. THE COMPASS INCIDENT WAS EMBARRASSING ENOUGH.' "
            "Helpful. Ominous. Very Scandinavian."
        ),
        takeable=True,
        properties={"clue_id": "viking_ship_clue"},
    ),

    # ── Weather Vane Tower ─────────────────────────────────────────────────
    "wind_data_strip": Item(
        id="wind_data_strip",
        name="Barograph Chart Strip",
        description=(
            "A continuous strip of paper from the barograph — an instrument that "
            "records atmospheric pressure over time by dragging a pen across paper, "
            "like an analogue stress test for weather. "
            "This one shows the pressure trace for the last 72 hours: "
            "a slow decline from 1018 hPa, with one anomalous spike at 3:14 AM "
            "(28 hPa drop in 90 seconds, mechanically impossible under natural conditions) "
            "followed by a return to trend. "
            "The 3:14 AM spike is circled in red pencil. "
            "Lord Reginald circled it himself, apparently, before the event in question."
        ),
        takeable=True,
        properties={"clue_id": "pressure_log"},
    ),

    "vane_tail_note": Item(
        id="vane_tail_note",
        name="Note on the Weather Vane Tail",
        description=(
            "Someone has scratched into the sheet-metal tail of the weather vane: "
            "'SW WIND + PRESSURE < 1005 + DEW PT > 12 = STORM WITHIN 4 TURNS. "
            "THIS IS NOT MYSTICAL. THIS IS OROGRAPHIC LIFT. — H.D.' "
            "Below that, in different handwriting: "
            "'IT IS A LITTLE MYSTICAL ON THIS HILL. — R.C.S.IV' "
            "Below that, in a third handwriting, much smaller: "
            "'BOTH CORRECT. — G.'"
        ),
        takeable=False,
    ),

    # ── Moors ──────────────────────────────────────────────────────────────
    "handkerchief_digby": Item(
        id="handkerchief_digby",
        name="Digby's Handkerchief",
        description=(
            "A monogrammed handkerchief — H.D. — with a residue that no reasonable "
            "sweat has any business producing. "
            "It smells of the lower stratosphere: thin, ozone-rich, and cold in a way "
            "that has nothing to do with the current temperature. "
            "Normal people sweat salt water. "
            "This smells like an altocumulus cloud in a slightly bad mood. "
            "You bag it for evidence. You do not touch it with your bare hands."
        ),
        takeable=True,
        properties={"clue_id": "sweat_sample"},
    ),

    "false_rock": Item(
        id="false_rock",
        name="Suspiciously Light Rock",
        description=(
            "A rock. Upon closer inspection: a fibreglass rock. "
            "Upon even closer inspection: a hollow fibreglass rock with a hinge. "
            "Upon the closest possible inspection: the hinge leads to stairs. "
            "This is the worst hidden entrance you have ever seen, "
            "and you once interviewed a suspect behind a bookshelf. "
            "This is worse. This has a handle. "
            "Try: OPEN ROCK."
        ),
        takeable=False,
        properties={"hidden_exit": "magnet_shack"},
    ),

    # ── Magnet Shack ───────────────────────────────────────────────────────
    "electromagnet": Item(
        id="electromagnet",
        name="Industrial Electromagnet (Massive)",
        description=(
            "An electromagnet approximately the size of a small car, "
            "bolted to a concrete plinth, connected to a diesel generator "
            "that is still running and has been, apparently, for some time. "
            "A handwritten sign reads: 'MAGNETIC HILL ENHANCEMENT SYSTEM MK.II "
            "(Developed by G. Grimsby, 2003).' "
            "There is a main switch, a REVERSE POLARITY lever, and a dial "
            "labeled 'TOURIST SETTING / SCIENCE SETTING / OH NO SETTING.' "
            "It is currently on TOURIST SETTING. "
            "The Lodestone Horror would find this professionally interesting."
        ),
        takeable=False,
        magnetic=True,
        properties={"can_reverse_polarity": True, "phase2_weapon": "lodestone_horror"},
    ),

    "grimsbys_logbook": Item(
        id="grimsbys_logbook",
        name="Grimsby's Operations Logbook",
        description=(
            "A meticulously kept logbook recording the electromagnet's activation schedule, "
            "tourist counts, revenue, maintenance notes, and several deeply defensive "
            "footnotes explaining why this is 'technically not fraud.' "
            "Entry highlights include: 'Increased field strength 15% for summer season — "
            "reviews improved significantly,' and 'Tourist asked if the hill was real. "
            "I said yes. I was technically referring to the hill, which is real.' "
            "The final entry is dated two days ago: 'Lord Reginald knows. "
            "Lord Reginald is being difficult about it. "
            "Lord Reginald will need to be managed.' "
            "This is a clue. This is also the saddest sentence a logbook has ever contained."
        ),
        takeable=True,
        properties={"clue_id": "logbook_threat"},
    ),

    "trip_advisor_printout": Item(
        id="trip_advisor_printout",
        name="Trip Advisor Review (Laminated)",
        description=(
            "A laminated Trip Advisor printout, framed. "
            "It reads:\n\n"
            "'⭐⭐⭐⭐⭐ — MOST CONVINCING GRAVITY ANOMALY IN ATLANTIC CANADA.\n"
            "Brought my whole family. Car rolled uphill beautifully. "
            "Wife cried. Kids confused. 10/10.\n"
            "— Trip Advisor User, 2019'\n\n"
            "Below it, Grimsby has added a Post-it: "
            "'Thank you. — G.' "
            "You stand in front of a giant secret illegal electromagnet "
            "in a hidden shack and look at a laminated Trip Advisor review "
            "for a moment. It's a lot."
        ),
        takeable=True,
    ),

    # ── Escape items (Phase 2) ─────────────────────────────────────────────
    "iron_key": Item(
        id="iron_key",
        name="Iron Key (Magnetised)",
        description=(
            "A large iron key that has been magnetised so enthusiastically "
            "that it currently sticks to the ceiling of the key cabinet. "
            "It is the key to the garden gate — the one that leads to the escape road. "
            "It is on the ceiling. The ceiling is 11 feet up. "
            "This is a puzzle. The puzzle is: you need this key and it is on the ceiling. "
            "FLOATUS, applied creatively, may resolve this situation. "
            "Or you could try being very tall. You are not that tall."
        ),
        takeable=True,  # after retrieval puzzle
        magnetic=True,
        properties={"ceiling_stuck": True, "unlocks": "garden_gate"},
    ),

    "lightning_rod_connector": Item(
        id="lightning_rod_connector",
        name="Lightning Rod Connector Cable",
        description=(
            "A heavy copper cable with crocodile clips on each end, "
            "designed to connect a lightning rod to a target for controlled conduction. "
            "It is perfectly safe when connected to a properly grounded rod "
            "and a recipe for a very short biographical paragraph otherwise. "
            "The engineer's notes specify Rod A (0.3Ω ground resistance) as the safe one. "
            "The cable seems aware of this and subtly points toward Rod A "
            "when you hold it up, which it does not actually do, but you "
            "feel like it should, given everything."
        ),
        takeable=True,
    ),

    }  # end items dict


# ═══════════════════════════════════════════════════════════════════════════════
#  ROOMS
# ═══════════════════════════════════════════════════════════════════════════════

def _observatory_desc(state):
    base = (
        "The Observatory is a circular room at the manor's apex, "
        "dominated by a brass telescope aimed at the ceiling rather than the sky "
        "because someone has bolted weather instruments where the dome should open. "
        "This tells you something about Lord Reginald's priorities.\n\n"
        "The room smells of ozone, old paper, and something that takes you a moment "
        "to identify as the atmosphere of a major low-pressure event. "
        "Lord Reginald Crumpet-Smythe IV lies on the floor, looking deceased "
        "and not pleased about it, with a sundial gnomon through his monocle "
        "and a chalk circle around him that someone drew with an impressive "
        "commitment to geometry.\n\n"
        "A mercury barometer on the wall ticks with unnerving independence. "
        "The observatory logbook is open on the desk."
    )
    if not state.get_flag("blood_message_noticed"):
        state.set_flag("blood_message_noticed", True)
        base += (
            "\n\nOn the south wall: text scrawled in blood. "
            "It appears to be encoded. Lord Reginald, right up until the end, "
            "refused to make anything easy. You admire this unreservedly."
        )
    if state.get_flag("ghost_decoded"):
        base += ("\n\n[The ghost's translation is in your notebook. "
                 "The tablecloth clue points to the dining room.]")
    return base


def _moors_desc(state):
    weather_line = ""
    if state.get_flag("weather_obj"):
        w = state.get_flag("weather_obj")
        weather_line = f"\n\nWeather: {w.phase_label}"
    fog_note = ""
    if state.get_flag("fog_leviathan_active") and state.monster_type == "fog_leviathan":
        fog_note = ("\n\nThe fog here is wrong in a way you can't immediately quantify. "
                    "It comes in from the east, not the sea. It smells of deep water. "
                    "It has opinions.")
    ship_note = ""
    if state.get_flag("ship_emerged"):
        ship_note = ("\n\nRising from the hillside like something that had given up hiding: "
                     "the iron-riveted prow of a Viking longship, black with age and "
                     "absolutely covered in magnetic rock-dust. "
                     "History has, once again, dug itself up at the worst possible moment.")
    return (
        "The Moors stretch away from the manor in every direction that isn't 'the manor.' "
        "The grass is wet. The fog is thick. The compass in your pocket argues with itself. "
        "Far below, you can see the road — correctly straight, "
        "unlike everything else about this place."
        + weather_line + fog_note + ship_note
    )


def _magnet_shack_desc(state):
    base = (
        "You are inside a prefabricated metal shack that smells of diesel, "
        "machine oil, and suppressed guilt. "
        "The dominant feature is an industrial electromagnet the size of a small car, "
        "humming with the contentment of something that has been running continuously "
        "for over twenty years and has no retirement plans. "
        "Three switches are mounted on the control panel: MAIN POWER (on), "
        "REVERSE POLARITY (off), and a third labeled 'EMERGENCY USE ONLY' "
        "that someone has taped over with a Post-it reading 'DO NOT — G.'"
    )
    if state.get_flag("shack_logbook_found"):
        found = ""
    else:
        base += ("\n\nA logbook sits on a makeshift desk next to a framed, "
                 "laminated Trip Advisor review.")
    return base


def build_rooms():
    return {

    "driveway": Room(
        id="driveway",
        name="Fog-Drenched Driveway",
        description=(
            "You stand at the base of Magnetic Hill, where the driveway "
            "meets the gate. Your rental car is behind you — or rather, "
            "above you — rolling gently uphill of its own accord. "
            "You watch it go with the equanimity of someone who paid for the full insurance.\n\n"
            "The manor looms at the top of the hill: gothic in the thorough, "
            "committed way that suggests the architect had a thesis to prove. "
            "Gargoyles line the roofline. At least two of them are facing the wrong way, "
            "which the architect probably intended and you find deeply unsettling regardless.\n\n"
            "The fog is thick enough to eat. The driveway runs north to the manor entrance."
        ),
        exits={"north": "foyer"},
        outdoor=True, magnetic_zone=True,
    ),

    "foyer": Room(
        id="foyer",
        name="The Grotesque Foyer",
        description=(
            "The foyer is what happens when someone with infinite money "
            "and very specific tastes decides that subtlety is not a value. "
            "Black marble floors. Wood paneling the colour of old secrets. "
            "A chandelier made from what appears to be genuine iron antlers "
            "(the iron antlers of what, exactly, you elect not to think about).\n\n"
            "Portrait gallery along the east wall: twelve generations of Crumpet-Smythes, "
            "each looking slightly more disappointed than the last. "
            "Their eyes follow you with unnerving accuracy — then correct "
            "about five degrees too far, as if overcompensating for magnetic drift. "
            "The portraits have been compensating incorrectly since the electromagnet was installed.\n\n"
            "A staircase rises to the upper floor. Doors lead to the library (west) "
            "and the dining room (east)."
        ),
        exits={"south": "driveway", "west": "library", "east": "dining_room",
               "up": "upper_hall", "north": "parlour"},
        magnetic_zone=True,
    ),

    "library": Room(
        id="library",
        name="The Library",
        description=(
            "Floor-to-ceiling bookshelves, except that 'floor-to-ceiling' is doing a lot "
            "of work here because the books have rearranged themselves by magnetic attraction "
            "rather than Dewey Decimal System. Books with iron clasps cluster together on one shelf. "
            "Books about compasses have drifted east. The poetry section is scattered "
            "across the floor in what appears to be a pattern, but isn't — or is it? "
            "(It isn't.)\n\n"
            "Lord Reginald's reference collection is impressive: geology, meteorology, "
            "Old Norse, navigation, and — interestingly — one slim volume entitled "
            "'How To Tell If Your Butler Is A Geological Entity: A Practical Guide' "
            "that he apparently self-published in 2021. "
            "It has three reviews online, all five stars, all from the same account."
        ),
        exits={"east": "foyer"},
    ),

    "dining_room": Room(
        id="dining_room",
        name="The Dining Room",
        description=(
            "A long table set for eleven, because Lord Reginald had exactly four guests "
            "and apparently felt that leaving extra places expressed optimism. "
            "The silverware has migrated to one end of the table as if attending "
            "its own separate dinner party. "
            "The tablecloth is white damask, except where iron filings have rearranged "
            "themselves into a pattern that the careful observer might describe as a face."
        ),
        exits={"west": "foyer"},
    ),

    "parlour": Room(
        id="parlour",
        name="The East Parlour",
        description=(
            "A comfortable room designed for conversations that are technically optional "
            "but socially mandatory. Velvet armchairs the colour of arterial something sit "
            "around a cold fireplace. A crystal ball on the side table is pressed against "
            "the radiator with surprising force for a glass sphere. "
            "Zelda's chair has a persistent cold spot."
        ),
        exits={"south": "foyer", "north": "upper_hall"},
        fire_safe=True,
    ),

    "upper_hall": Room(
        id="upper_hall",
        name="The Upper Hall",
        description=(
            "A long hallway connecting the manor's upper rooms. "
            "The carpet is red — or was, before time and mild supernatural events "
            "faded it to a colour best described as 'committed burgundy.' "
            "A key cabinet is mounted to the west wall. "
            "The barometer is mounted to the east wall and is currently reading whatever "
            "the current pressure is, which you can examine directly."
        ),
        exits={"down": "foyer", "east": "observatory", "west": "vane_tower",
               "north": "upper_hall_north"},
    ),

    "observatory": Room(
        id="observatory",
        name="The Observatory",
        description=_observatory_desc,
        exits={"west": "upper_hall"},
        magnetic_zone=True,
    ),

    "vane_tower": Room(
        id="vane_tower",
        name="The Weather Vane Tower",
        description=(
            "A narrow stone tower accessible through a door in the upper hall. "
            "Wind instruments cover every surface: anemometer, barograph, hygroscope, "
            "a wet-bulb thermometer. Lord Reginald took his atmospheric readings seriously. "
            "Through the narrow slit windows you can see the moors and, "
            "if the weather cooperates, the weather vane on the roof — "
            "which you can reach via the roof hatch (up)."
        ),
        exits={"east": "upper_hall", "up": "roof"},
    ),

    "roof": Room(
        id="roof",
        name="The Roof",
        description=(
            "The manor roof in a gothic storm: exactly as dramatic as advertised, "
            "and considerably wetter. Three lightning rods stand at the roof's "
            "three corners, labeled (helpfully) A, B, and C. "
            "A weather vane points in whichever direction the current wind is coming from. "
            "Something is scratched on its tail. "
            "The view of the moors is extraordinary, "
            "assuming you find lightning, fog, and rising Viking ships extraordinary. "
            "(You do.)"
        ),
        exits={"down": "vane_tower"},
        outdoor=True, magnetic_zone=True,
    ),

    "upper_hall_north": Room(
        id="upper_hall_north",
        name="North Wing Corridor",
        description=(
            "A corridor leading to the guest rooms and, at the end, "
            "a door that Grimsby has very quietly nailed shut, then un-nailed, "
            "then re-nailed, then covered with a landscape painting. "
            "The painting is of a door. This is either art or a mistake. "
            "It opens to the crypt stairs if you think to push it."
        ),
        exits={"south": "upper_hall", "down": "crypt"},
    ),

    "crypt": Room(
        id="crypt",
        name="The Crypt",
        description=(
            "The family crypt, which is exactly as cheerful as it sounds. "
            "Bioluminescent mold covers the north wall in a cold blue-green sheet, "
            "providing light that is technically sufficient and atmospherically devastating. "
            "Stone sarcophagi line the walls. On the south wall: "
            "Viking runes carved into the limestone, which is both archaeologically "
            "significant and deeply inappropriate for a family crypt "
            "that predates the Crumpet-Smythes by approximately 900 years.\n\n"
            "The mold smells of damp and something ancient. "
            "The runes smell of Scandinavia. "
            "The overall atmosphere is five stars, would not revisit."
        ),
        exits={"up": "upper_hall_north"},
        dark=False,  # lit by mold
        magnetic_zone=True,
    ),

    "moors": Room(
        id="moors",
        name="The Moors",
        description=_moors_desc,
        exits={"north": "magnet_shack_approach", "east": "foyer", "south": "escape_road"},
        outdoor=True, magnetic_zone=True,
    ),

    "magnet_shack_approach": Room(
        id="magnet_shack_approach",
        name="North Moors (Rocky Outcrop)",
        description=(
            "A rocky outcrop on the north moors, identifiable by the unusual density "
            "of the compass-scrambling and a faint diesel hum that has no business "
            "being 400 metres from the nearest road. "
            "Rocks of various sizes. One of them is not a rock."
        ),
        exits={"south": "moors"},
        outdoor=True, magnetic_zone=True,
    ),

    "magnet_shack": Room(
        id="magnet_shack",
        name="Grimsby's Secret Shack",
        description=_magnet_shack_desc,
        exits={"out": "magnet_shack_approach"},
        magnetic_zone=True,
    ),

    "engine_room": Room(
        id="engine_room",
        name="The Magnetism Engine Room",
        description=(
            "Below the manor, accessible via a trapdoor in the crypt floor "
            "that you almost missed because it is disguised as a flagstone "
            "and would have been completely undetectable except for the "
            "hum and the smell of ozone. "
            "Iron filings cover the floor in concentric rings around a central column "
            "from which the magnetic field radiates. "
            "Someone has drawn a ritual circle in the filings. "
            "It is unclear if this was intentional or just what happens "
            "when you sweep in a magnetic field."
        ),
        exits={"up": "crypt"},
        magnetic_zone=True,
    ),

    "escape_road": Room(
        id="escape_road",
        name="The Escape Road",
        description=(
            "A gravel road leading south away from the hill. "
            "The gate is locked — iron key required. "
            "Beyond it: the main road, then civilisation, "
            "then a very long hot bath and a letter to your professional association "
            "redefining what constitutes a billable case hour."
        ),
        exits={"north": "moors"},
        outdoor=True,
    ),

    }  # end rooms dict


# ═══════════════════════════════════════════════════════════════════════════════
#  BLOOD MESSAGE (decoded via REVEALUS or DECODE command)
# ═══════════════════════════════════════════════════════════════════════════════

BLOOD_MESSAGE_CIPHERTEXT = "NPCL OPT HU H"
BLOOD_MESSAGE_PLAINTEXT  = "GIVE HIM AN A"

BLOOD_DECODE_TEXT = (
    "The blood-scrawled text on the observatory wall, "
    "when decoded from its Caesar cipher (shift of 7):\n\n"
    "  Ciphertext: NPCL OPT HU H\n"
    "  Plaintext:  GIVE HIM AN A\n\n"
    "Lord Reginald's final words, apparently, were a grade recommendation.\n\n"
    "You sit with this for a moment.\n\n"
    "Then: 'Him.' He was referring to someone specific. "
    "Someone who asked for a grade. Someone studying something. "
    "Prof. Humbolt Digby has been researching the hill for six years. "
    "He submitted a paper to Lord Reginald — who sat on the university's "
    "ethics board — three weeks ago. The paper proposed that the hill's "
    "magnetic anomaly was artificial. Lord Reginald flagged it for rejection. "
    "Digby's funding depended on the grade.\n\n"
    "You write: 'MOTIVE — ACADEMIC REVENGE(??)' in your notebook. "
    "Then, underneath: 'Or Reginald was just dying and wanted everyone to be nicer. "
    "Either way. Important note.'"
)

# ═══════════════════════════════════════════════════════════════════════════════
#  NAVIGATION PUZZLE DATA (Magnetic Declination)
# ═══════════════════════════════════════════════════════════════════════════════

MOORS_DIRECTIONS = {
    # (compass_bearing_input) -> outcome
    # True north to escape road: 180° (south)
    # Compass reads 220° due to 40° eastward local declination
    # Player must add 40° correction: input 220° → corrected 180° = south = correct
    "220": ("escape_road",
            "Applying the 40° eastward declination correction from the magnetic map "
            "to your compass bearing, you navigate true south across the moors. "
            "The escape road appears through the fog exactly where it should be."),
    "180": ("bog",
            "You navigate by compass bearing 180° — south, apparently. "
            "But the 40° local declination means you've walked 40° east of south "
            "into the bog. It is cold. It is deep. "
            "You extract yourself with considerable dignity intact "
            "and considerably less of your boots. Try the magnetic map's correction."),
    "270": ("magnet_shack_approach",
            "You walk due west by compass — which, corrected for declination, "
            "is actually WNW. You find the rocky outcrop. Not the escape road, "
            "but not the bog either. Progress, technically."),
}

POLARIS_DIRECTION = (
    "You locate Polaris at a bearing of 353° true north — "
    "the almanac confirms this is accurate for this latitude (46°N). "
    "True south is therefore 173°. Correcting for the hill's terrain slope, "
    "you head 180° and find the escape road through the fog."
)
