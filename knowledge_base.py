"""Member 1 (Dayan): the monitoring agent - propositional knowledge base + forward chaining."""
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


def forward_chain(facts, rules=RULES):
    """Return (every symbol the KB entails, {conclusion: rule that produced it})."""
    raise NotImplementedError


class KnowledgeBase:
    def __init__(self):
        self.previous_water = {}   # internal state, needed for the "Rising" fact
        self.changed = True        # True when any zone's status changed this step

    def percepts(self, env, zone):
        """Turn sensor readings into facts: Shallow, Deep, Critical, Rising, HasHospital, Crowded."""
        raise NotImplementedError

    def classify(self, env):
        """Set zone.status, zone.high_priority and zone.reason for every zone. Return {zone_id: reason}."""
        raise NotImplementedError
