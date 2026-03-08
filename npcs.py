"""npcs.py — NPC definitions for Magnetic Hill Mystery

NPCs are suspects. One is secretly the monster in disguise (determined at runtime).
Each NPC has:
  - dialogue trees (flags-aware)
  - an alibi (one is a lie)
  - a short_desc (seen when entering the room)
  - convinced flag (set by cast convincus)
"""

class NPC:
    def __init__(self, id, name, short_desc_fn, dialogue_fn, alibi):
        self.id = id
        self.name = name
        self._short_desc_fn = short_desc_fn  # callable(state) -> str
        self._dialogue_fn   = dialogue_fn    # callable(state, monster_type) -> str
        self.alibi = alibi
        self.convinced = False
        self.talked_to   = False
        self.accused     = False

    def short_desc(self, state):
        return self._short_desc_fn(state)

    def dialogue(self, state, monster_type):
        self.talked_to = True
        return self._dialogue_fn(state, monster_type, self)


# ── Prof. Humbolt Digby ───────────────────────────────────────────────────────
def _digby_short(state):
    monster = state.monster_type
    base = ("Prof. Humbolt Digby stands nearby, covered in iron filings "
            "and what appears to be genuine academic enthusiasm, which is "
            "somehow the most suspicious thing in the room.")
    if monster == "barometric_wraith" and state.phase == 1:
        # Subtle tell: barometer
        return base + (" The room's barometer needle rotates slowly "
                       "for no obvious reason.")
    return base

def _digby_dialogue(state, monster_type, self_npc):
    if self_npc.convinced:
        self_npc.convinced = False  # one use
        if monster_type == "barometric_wraith":
            state.add_clue("sweat_sample")
            return (
                "Digby's eye twitches. Under the spell's influence, he says:\n\n"
                "'I was... in my room at 3 AM. Absolutely. Not anywhere near the "
                "Observatory. Please don't look at my handkerchief.'\n\n"
                "He then looks horrified at himself, stuffs a handkerchief "
                "under the chair cushion, and pretends it didn't happen. "
                "You make a note to examine that handkerchief."
            )
        return ("Digby blinks, then says rapidly: 'I collect rocks. That's all this is. "
                "Very normal rock collection. With iron filings. Good day.' "
                "He seems relieved, as if he expected worse questions.")
    lines = [
        ("'Fascinating property, this hill,' Digby says, not looking up from his "
         "rock samples, each of which appears to be stuck to his sleeve. "
         "'The local magnetic anomaly is consistent with a buried body of "
         "ferromagnetic material — could be a formation, could be something "
         "more artificially embedded. Peculiar either way.'\n\n"
         "He holds up a rock. It immediately sticks to the windowsill."),

        ("'Lord Reginald? Lovely man. Eccentric. Had a sundial in every room. "
         "Do you know how a sundial works indoors? It doesn't. That's what made "
         "him eccentric. My alibi is that I was outside taking readings at 3 AM, "
         "which I realise sounds implausible, but have you MET geologists?'"),

        ("'I've been tracking this magnetic anomaly for six years. I'm close to "
         "proving it's artificial — someone built something under this hill. "
         "Or possibly inside it. Extraordinary. Also possibly relevant to "
         "your murder investigation, but I'd hate to prejudice your findings.'"),
    ]
    idx = min(state.turn // 5, len(lines)-1)
    return lines[idx]


# ── Grimsby the Butler ────────────────────────────────────────────────────────
def _grimsby_short(state):
    monster = state.monster_type
    base = ("Grimsby the Butler stands at precisely the correct posture for "
            "someone who has read the Butler Employment Handbook seventeen times "
            "and has thoughts about chapter nine.")
    if monster == "lodestone_horror" and state.phase == 1:
        return base + (" His silver tray appears to be attached to his hand. "
                       "He hasn't mentioned it.")
    return base

def _grimsby_dialogue(state, monster_type, self_npc):
    if self_npc.convinced:
        self_npc.convinced = False
        if monster_type == "lodestone_horror":
            state.add_clue("compass_lock")
            return (
                "Grimsby stands very still. The spell works, barely.\n\n"
                "'My... shack,' he says slowly, as though the words are being "
                "pulled from him like nails from a wall — appropriately. "
                "'On the moors. Please don't go into my shack.' "
                "He then straightens, blinks, and adds with full Butler composure: "
                "'Will there be anything else?'\n\n"
                "Your compass needle locks to 270° and refuses to leave.\n"
                "You note this vigorously."
            )
        return ("Under the spell, Grimsby says carefully: 'My alibi is complete, "
                "airtight, and entirely not my shack on the moors.' "
                "He blinks. 'I regret saying that.'")
    lines = [
        ("'Detective.' Grimsby inclines his head precisely 15 degrees — "
         "enough to acknowledge you, not enough to suggest enthusiasm. "
         "'Lord Reginald was found at 3:17 AM. I was in the kitchen at that hour, "
         "preparing the midnight decanting of the 1987 Bordeaux. "
         "The Bordeaux will confirm this. Bordeaux does not lie.'"),

        ("'The manor has been in the family since 1883. I have served the family "
         "since 1991. In that time: four burst pipes, two small fires, one exorcism — "
         "'minor,' the priest said, 'very minor' — and now, this. "
         "I take it personally, Detective. Not the murder. The inconvenience.'"),

        ("'If you are inquiring about the shack on the moors — there is no shack. "
         "If you have seen a shack, it was fog. "
         "If you have been inside the shack that does not exist, "
         "I would appreciate knowing how.'"),
    ]
    idx = min(state.turn // 6, len(lines)-1)
    return lines[idx]


# ── Madame Zelda Vex ──────────────────────────────────────────────────────────
def _zelda_short(state):
    monster = state.monster_type
    base = ("Madame Zelda Vex gazes into her crystal ball, which is "
            "currently pointing north and stuck to the radiator. "
            "She seems unbothered.")
    if monster == "fog_leviathan" and state.phase == 1:
        return base + (" Thin tendrils of fog drift at her ankles, "
                       "which she explains is 'mystical ankle ambience'.")
    return base

def _zelda_dialogue(state, monster_type, self_npc):
    if self_npc.convinced:
        self_npc.convinced = False
        if monster_type == "fog_leviathan":
            state.add_clue("brine_residue")
            return (
                "Zelda sways. Beneath the spell's influence, her voice drops "
                "several registers and briefly sounds like a foghorn:\n\n"
                "'I was... meditating. By the east parlour. I did not go near "
                "the Observatory. There may be... saltwater under my chair. "
                "I moisturise aggressively.'\n\n"
                "She snaps back to herself with a shudder and rearranges her turban. "
                "'That was a vision,' she says firmly. 'Not an admission. "
                "The spirits confirm this.'\n\n"
                "The cold spot behind her chair is unmistakable. And wet. And salty."
            )
        return ("Zelda waves her hand mysteriously. 'The spirits say... you are "
                "asking the wrong questions.' She pauses. 'They also say "
                "you need a haircut, but that's beside the point.'")
    lines = [
        ("'I sensed the death of Lord Reginald before it happened,' Zelda says, "
         "adjusting her turban with the gravitas of someone who has practised "
         "adjusting turbans. 'The crystal showed it clearly: a great pressure, "
         "a cold, and a sundial. Of course I couldn't have known it would be "
         "an actual sundial. These things are symbols. Mostly.'\n\n"
         "Her crystal ball rattles against the radiator."),

        ("'My alibi? I was reading auras in the east parlour from midnight to four. "
         "Lady Millicent's aura was an eyebrow-raising shade of amber — "
         "I suspect she's due for a difficult conversation. Not murder. Just... taxes.'\n\n"
         "'Can auras confirm alibis?' you ask.\n\n"
         "'The spirits say yes,' she says."),

        ("'You feel it too, don't you? The hill is alive with something. "
         "Not metaphorically. Something is buried here. Something old. "
         "The crystal keeps showing me a ship. A very old ship. "
         "I would normally dismiss this as symbolic of a journey, "
         "but the smell of the sea in this landlocked hilltop manor '— "
         "she sniffs — 'is a clue even I can follow literally.'"),
    ]
    idx = min(state.turn // 5, len(lines)-1)
    return lines[idx]


# ── Lady Millicent ────────────────────────────────────────────────────────────
def _millicent_short(state):
    return ("Lady Millicent Crumpet-Smythe stands by the window in a posture "
            "of dramatic grief, somewhat undermined by the sandwich she is eating. "
            "It appears to be a good sandwich. She makes no apology for this.")

def _millicent_dialogue(state, monster_type, self_npc):
    if self_npc.convinced:
        self_npc.convinced = False
        return ("Lady Millicent swallows a bite of sandwich and says, "
                "with uncharacteristic directness:\n\n"
                "'Reginald left everything to the hill. Not the manor — the hill itself. "
                "In the will it says: to Magnetic Hill, my estate, on the grounds that "
                "the hill has more personality than my relatives. He may not have been wrong. "
                "'Either way: motive exists, Detective. Not mine. I get the sandwich budget.'")
    lines = [
        ("'Reginald was a complicated man,' Lady Millicent says, pausing for a bite. "
         "'He collected sundials. As you may have gathered from the one through his monocle. "
         "He also collected enemies, theories, and slightly-too-small hats. "
         "He was convinced the hill was haunted. He wrote about it obsessively. "
         "I thought it was a phase. Like the hats.'\n\n"
         "She finishes the sandwich and produces another from somewhere."),

        ("'My alibi is that I was asleep. I know how that sounds. "
         "The thing is, I sleep very well, even in gothic manors during electrical storms. "
         "I find the atmosphere soothing. I realise this is a character flaw. '"),

        ("'Reginald had a theory. He said something was beneath the hill — "
         "something magnetic, old, and getting closer to the surface. "
         "He said he could hear it on quiet nights. "
         "The sound it made, he said, was like a compass spinning in a hurricane. '"),
    ]
    idx = min(state.turn // 6, len(lines)-1)
    return lines[idx]


# ── Ghost of Reginald ─────────────────────────────────────────────────────────
def _ghost_short(state):
    if not state.get_flag("storm_phase_active"):
        return ""  # only appears during thunderstorm
    return ("The ghost of Lord Reginald Crumpet-Smythe IV shimmers near the "
            "Observatory instrument rack, looking both spectral and mildly "
            "aggrieved, which tracks.")

def _ghost_dialogue(state, monster_type, self_npc):
    if state.get_flag("ghost_decoded"):
        return ("The ghost nods sagely at you. He mouths something. "
                "Your decoding spell is still active. It reads:\n\n"
                "  [NORTHWEST. SOUTH-SOUTHEAST.]\n\n"
                "  [Translation: 'WELL DONE. PLEASE LEAVE NOW. "
                "THIS WHOLE SITUATION IS EMBARRASSING FOR EVERYONE.']\n\n"
                "He points emphatically at the exit.")
    return ("The ghost says: 'NORTH. NORTHWEST. DUE EAST. SOUTH.\n\n"
            "SSW. NORTHEAST. SOUTH-SOUTHEAST.'\n\n"
            "He stares at you with the expression of someone trying very hard "
            "to be helpful with the only tool they have left.\n\n"
            "(Try: CAST REVEALUS during a thunderstorm to translate.)")


# ── NPC registry ─────────────────────────────────────────────────────────────
def build_npcs():
    return {
        "digby": NPC(
            id="digby",
            name="Prof. Humbolt Digby",
            short_desc_fn=_digby_short,
            dialogue_fn=_digby_dialogue,
            alibi="claimed to be taking magnetic readings outside at 3 AM — "
                  "plausible for a geologist, deeply suspicious for a weather entity",
        ),
        "grimsby": NPC(
            id="grimsby",
            name="Grimsby",
            short_desc_fn=_grimsby_short,
            dialogue_fn=_grimsby_dialogue,
            alibi="decanting wine in the kitchen — confirmed by the Bordeaux, "
                  "who would not lie, but also cannot speak",
        ),
        "zelda": NPC(
            id="zelda",
            name="Madame Zelda Vex",
            short_desc_fn=_zelda_short,
            dialogue_fn=_zelda_dialogue,
            alibi="reading auras in the east parlour — "
                  "confirmed by the auras, who are not admissible in court",
        ),
        "millicent": NPC(
            id="millicent",
            name="Lady Millicent",
            short_desc_fn=_millicent_short,
            dialogue_fn=_millicent_dialogue,
            alibi="asleep — confirmed by nobody, contested by nobody, "
                  "because she is very calm about the whole thing",
        ),
        "ghost": NPC(
            id="ghost",
            name="The Ghost of Lord Reginald",
            short_desc_fn=_ghost_short,
            dialogue_fn=_ghost_dialogue,
            alibi="deceased — airtight alibi",
        ),
    }
