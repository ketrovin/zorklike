"""weather.py — Atmospheric simulation for Magnetic Hill Mystery

Models a simplified but scientifically grounded pressure / weather cycle.

  Pressure (hPa) drives weather phases:
    >= 1020  → Eerie Calm (high pressure, clear sky, Polaris visible)
    1005–1019 → Drizzle / Overcast
    990–1004 → Heavy Rain / Squall
    < 990    → Thunderstorm (lightning events possible, orographic lift peak)

Pressure changes each turn by a realistic ±2-4 hPa drift with a sinusoidal
long-period oscillation, simulating a passing low-pressure system.

Orographic lift effect: The hill forces maritime air upward. When wind is from
the SW (oceanic) and pressure drops below 1005, clouds form rapidly and add
+8 hPa equivalent forcing to the drop (acceleration).
"""
import math
import random


PHASE_CALM        = "eerie_calm"
PHASE_DRIZZLE     = "drizzle"
PHASE_SQUALL      = "squall"
PHASE_THUNDERSTORM = "thunderstorm"

PHASE_LABELS = {
    PHASE_CALM:        "An eerie, windless calm — the sky is unnervingly clear.",
    PHASE_DRIZZLE:     "A grey drizzle muffles everything. The moors smell of wet peat.",
    PHASE_SQUALL:      "Heavy rain lashes the manor. Gutters overflow with muddy water.",
    PHASE_THUNDERSTORM:"A violent thunderstorm. Lightning illuminates the moors every few seconds.",
}

WIND_DIRECTIONS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

class WeatherSystem:
    """
    Self-updating atmospheric model. Call .advance(turns=1) each game turn.
    """

    def __init__(self, seed=None):
        rng = random.Random(seed)
        # Start in a mid-pressure drizzle state for gothic atmosphere
        self.pressure = rng.uniform(1005, 1015)   # hPa
        self.dew_point = rng.uniform(8, 14)        # °C, maritime NB
        self.wind_index = rng.randint(4, 6)        # start SW-ish (index 5=SW)
        self.turn = 0
        self._rng = rng
        self._trend = -1   # -1 = pressure falling, +1 = rising
        self._trend_remaining = rng.randint(8, 20)
        self.lightning_this_turn = False

    # ── Public accessors ──────────────────────────────────────────────────
    @property
    def wind(self):
        return WIND_DIRECTIONS[self.wind_index % 8]

    @property
    def phase(self):
        if self.pressure >= 1020:
            return PHASE_CALM
        elif self.pressure >= 1005:
            return PHASE_DRIZZLE
        elif self.pressure >= 990:
            return PHASE_SQUALL
        else:
            return PHASE_THUNDERSTORM

    @property
    def phase_label(self):
        return PHASE_LABELS[self.phase]

    def barometer_reading(self):
        """Return a descriptive barometer string as the player would read it."""
        p = round(self.pressure, 1)
        if p >= 1020:
            tendency = "FAIR"
        elif p >= 1005:
            tendency = "CHANGE"
        elif p >= 990:
            tendency = "RAIN"
        else:
            tendency = "STORMY"
        arrow = "↓" if self._trend < 0 else "↑"
        return (f"{p} hPa  [{tendency}]  Trend: {arrow}  "
                f"Wind: {self.wind}  Dew pt: {round(self.dew_point,1)}°C")

    def is_thunderstorm(self):
        return self.phase == PHASE_THUNDERSTORM

    def is_high_pressure(self):
        return self.pressure >= 1020

    def is_maritime_sw(self):
        """True when wind is oceanic SW — triggers orographic lift acceleration."""
        return self.wind in ("SW", "W", "SSW")

    def polaris_visible(self):
        """Polaris visible only in calm, clear night."""
        return self.phase == PHASE_CALM

    # ── Simulation ────────────────────────────────────────────────────────
    def advance(self, turns=1):
        for _ in range(turns):
            self._step()

    def _step(self):
        self.turn += 1
        self.lightning_this_turn = False

        # Sinusoidal long-period pressure variation (48-turn period ≈ 2-day cycle)
        sinusoidal = 0.5 * math.sin(2 * math.pi * self.turn / 48)

        # Random short-term fluctuation
        noise = self._rng.gauss(0, 1.2)

        # Orographic lifting: accelerates pressure drop when SW wind + mid-pressure
        orographic = 0
        if (self.is_maritime_sw() and 990 < self.pressure < 1010):
            orographic = -2.0  # extra drop per turn

        delta = (self._trend * 2.5) + sinusoidal + noise + orographic
        self.pressure = max(975, min(1035, self.pressure + delta))

        # Slowly shift trend
        self._trend_remaining -= 1
        if self._trend_remaining <= 0:
            self._trend *= -1
            self._trend_remaining = self._rng.randint(8, 20)

        # Wind slowly rotates
        if self._rng.random() < 0.15:
            self.wind_index += self._rng.choice([-1, 1])

        # Dew point rises with low pressure / SW wind
        if self.is_maritime_sw():
            self.dew_point = min(16, self.dew_point + self._rng.gauss(0.3, 0.2))
        else:
            self.dew_point = max(4, self.dew_point + self._rng.gauss(-0.1, 0.2))

        # Lightning event
        if self.phase == PHASE_THUNDERSTORM and self._rng.random() < 0.4:
            self.lightning_this_turn = True

    # ── Spell interactions ────────────────────────────────────────────────
    def meteoramus_effect(self, state):
        """
        `cast meteoramus` tries to advance or retreat the weather cycle.
        30% magnetic misfire chance (the hill).
        Returns a description string.
        """
        import random as _r
        if state.is_magnetic_zone() and _r.random() < 0.30:
            # Misfire: summon weather from 3 days ago (go backwards hardcore)
            self.pressure = min(1035, self.pressure + 12)
            return ("There is a deep THRUM from beneath the hill. The clouds briefly "
                    "organise themselves into a weather pattern from three days ago — "
                    "apparently it was quite nice then. Then the present reasserts itself "
                    "with a sigh. The pressure spikes oddly.")
        # Success: nudge pressure downward to approach storm
        if self.phase != PHASE_THUNDERSTORM:
            self.pressure = max(978, self.pressure - 10)
            self._trend = -1
            return ("You feel the air pressure drop sharply. The clouds above darken "
                    "and begin to organise with unusual — possibly supernatural — "
                    "purpose. A storm is gathering.")
        else:
            self.pressure = min(1022, self.pressure + 15)
            self._trend = 1
            return ("The storm above stutters, confused. Clouds scatter. "
                    "A brief window of calm opens — you estimate 4-6 game turns.")

    def boreas_effect(self, state):
        """
        `cast boreas` — summons north wind.
        On Magnetic Hill, magnetic north ≠ true north (40° deviation),
        so the spell often summons the wrong wind.
        """
        import random as _r
        if state.is_magnetic_zone() and _r.random() < 0.45:
            self.wind_index = 4  # South
            return ("BOREAS answers! ...Briefly. Then the hill's magnetic field "
                    "intercepts the spell and redirects it 180 degrees. "
                    "A warm southerly breeze arrives instead, ruffling your notes. "
                    "Your compass spins indignantly.")
        self.wind_index = 0  # North
        return ("A cold northerly gale howls across the moors, scattering fog "
                "and making your coat deeply regret its life choices.")

    def frigidus_effect(self, state):
        """
        `cast frigidus` — lowers local temperature, can freeze puddles.
        Misfire: freezes caster's boots.
        """
        import random as _r
        if state.is_magnetic_zone() and _r.random() < 0.30:
            state.set_flag("boots_frozen", True)
            return ("FRIGIDUS! Ice crystallises beautifully around... your feet. "
                    "Your boots are now frozen solid to the floor. "
                    "You will need to wait for them to thaw (try WAIT several times).")
        # Success: freeze any water in room (useful for puddle/ship puzzle)
        room = state.room()
        if room.get_flag("has_puddle") if hasattr(room, 'get_flag') else state.get_flag(f"puddle_{room.id}"):
            state.set_flag(f"puddle_{room.id}_frozen", True)
            return ("The puddle freezes with a satisfying crackle. "
                    "You could probably walk across it now.")
        # Lower pressure slightly (cold air = denser = higher pressure)
        self.pressure = min(1030, self.pressure + 6)
        return ("The temperature drops noticeably. Condensation freezes on the "
                "windowpanes in delicate fern-like patterns. The barometer "
                "ticks upward slightly — cold air is denser.")
