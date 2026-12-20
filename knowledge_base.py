"""Member 1 (Dayyan): the monitoring agent - propositional knowledge base + forward chaining."""
from config import CROWDED_POPULATION, water_level

# (rule name, premises joined by AND, conclusion) - all Horn clauses
RULES = [
    ("R1", ["Shallow"], "Watch"),
    ("R2", ["Deep"], "Evacuate"),
    ("R3", ["Shallow", "Rising"], "Evacuate"),
    ("R4", ["Critical"], "Evacuate"),
    ("R5", ["Critical"], "Restricted"),
    ("R6", ["Evacuate", "HasHospital"], "HighPriority"),
    ("R7", ["Evacuate", "Crowded"], "HighPriority"),
]

LEVELS = ["DRY", "SHALLOW", "DEEP", "CRITICAL"]   # order = how bad the water is


def forward_chain(facts, rules=RULES):
    """Return (every symbol the KB entails, {conclusion: rule that produced it})."""
    known = set(facts)
    produced_by = {}
    changed = True
    while changed:                      # repeat until no rule adds anything new
        changed = False
        for name, premises, conclusion in rules:
            if conclusion not in known and all(p in known for p in premises):
                known.add(conclusion)
                produced_by[conclusion] = name
                changed = True
    return known, produced_by


class KnowledgeBase:
    def __init__(self):
        self.previous_water = {}   # internal state, needed for the "Rising" fact
        self.changed = True        # True when any zone's status changed this step

    def percepts(self, env, zone):
        """Turn sensor readings into facts: Shallow, Deep, Critical, Rising, HasHospital, Crowded."""
        facts = set()
        level = water_level(env.zone_water(zone))  # "DRY" / "SHALLOW" / "DEEP" / "CRITICAL"
        rank = LEVELS.index(level)

        if level == "SHALLOW":
            facts.add("Shallow")
        elif level == "DEEP":
            facts.add("Deep")
        elif level == "CRITICAL":
            facts.add("Critical")

        if rank > self.previous_water.get(zone.zone_id, rank):
            facts.add("Rising")                   # worse than the last step
        self.previous_water[zone.zone_id] = rank

        if any(env.kind(cell) == "hospital" for cell in zone.cells):
            facts.add("HasHospital")
        if zone.population >= CROWDED_POPULATION:
            facts.add("Crowded")
        return facts

    def classify(self, env):
        """Set zone.status, zone.high_priority and zone.reason for every zone. Return {zone_id: reason}."""
        reasons = {}
        self.changed = False
        for zone in env.zones:
            known, produced_by = forward_chain(self.percepts(env, zone))

            if "Restricted" in known:
                status = "RESTRICTED"
            elif "Evacuate" in known:
                status = "EVACUATE"
            elif "Watch" in known:
                status = "WATCH"
            else:
                status = "SAFE"

            if status != getattr(zone, "status", None):
                self.changed = True

            zone.status = status
            zone.high_priority = "HighPriority" in known
            zone.reason = ", ".join(f"{rule}->{concl}" for concl, rule in produced_by.items()) or "no rule fired"
            reasons[zone.zone_id] = zone.reason
        return reasons