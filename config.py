"""Shared settings. Agreed by all three members - change only after telling the others."""

# ---------- Water levels (metres) ----------
SHALLOW_MIN = 0.1    # below this the cell is DRY
DEEP_MIN = 0.3       # 0.1 - 0.3 m  -> SHALLOW
CRITICAL_MIN = 0.6   # 0.3 - 0.6 m  -> DEEP, above 0.6 m -> CRITICAL (blocked for walkers and trucks)


def water_level(depth):
    """Turn a water depth in metres into one of four named levels."""
    if depth < SHALLOW_MIN:
        return "DRY"
    if depth < DEEP_MIN:
        return "SHALLOW"
    if depth < CRITICAL_MIN:
        return "DEEP"
    return "CRITICAL"


# ---------- Flood simulation (Dayan) ----------
ELEVATION_STEP = 0.6    # metres of height per elevation level (0..3)
SPREAD_RATE = 0.25      # share of the height difference that flows to a neighbour each step
RIVER_START = 0.3       # starting depth of river cells
RIVER_MAX = 1.8         # river stops rising here
MAX_DEPTH = 2.0         # no cell gets deeper than this

# ---------- Knowledge base (Dayan) ----------
CROWDED_POPULATION = 50

# ---------- Search (Maryam) ----------
RISK = {"DRY": 0, "SHALLOW": 1, "DEEP": 4, "CRITICAL": 4}
ALPHA = 2               # weight of flood risk in the step cost: cost = 1 + ALPHA * risk

# ---------- CSP allocation (Rayyan) ----------
MAX_TRAVEL = 30         # a team only serves zones within this route cost of its base
TRIPS = 3               # trips each team can make in the time window

# ---------- Display (Rayyan) ----------
CELL_SIZE = 40
PANEL_WIDTH = 380
FPS = 2                 # simulation steps per second when playing
