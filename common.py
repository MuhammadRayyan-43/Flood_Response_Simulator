"""Shared data classes used by every module. Agreed by all three members."""
from dataclasses import dataclass, field


@dataclass
class Zone:
    zone_id: str            # "Z1", "Z2", ...
    cells: list             # list of (row, col) inside the zone
    population: int
    status: str = "SAFE"    # SAFE / WATCH / EVACUATE / RESTRICTED (set by the knowledge base)
    high_priority: bool = False
    people_left: int = 0    # people still in the zone (drops to 0 when they reach a shelter)
    reason: str = ""        # which rule set the status, for the display

    def __post_init__(self):
        self.people_left = self.population

    @property
    def centre(self):
        """The zone cell closest to the zone's middle. Used as the pickup / start point."""
        mean_r = sum(r for r, _ in self.cells) / len(self.cells)
        mean_c = sum(c for _, c in self.cells) / len(self.cells)
        return min(self.cells, key=lambda rc: abs(rc[0] - mean_r) + abs(rc[1] - mean_c))


@dataclass
class Team:
    team_id: str            # "T1", "T2", ...
    base: tuple             # (row, col) of its base
    vehicle: str            # "truck" or "boat"
    capacity: int           # people per trip
    available: bool = True


@dataclass
class Metrics:
    """Numbers collected during one run, used by evaluate.py and the side panel."""
    nodes_expanded: int = 0
    routes_planned: int = 0
    total_route_cost: float = 0.0
    total_exposure: float = 0.0
    replans: int = 0
    planning_ms: float = 0.0
    evacuated: int = 0
    allocation_log: list = field(default_factory=list)
