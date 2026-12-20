"""Member 2 (Maryam): the evacuation routing agent (goal-based agent with replanning)."""
from common import Metrics
from search import ALGORITHMS, astar, passable


class RoutingAgent:
    def __init__(self, algorithm="astar"):
        self.algorithm = algorithm
        self.search = ALGORITHMS[algorithm]
        self.groups = {}           # zone_id -> evacuee group walking to a shelter
        self.metrics = Metrics()

    def update(self, env, zones):
        """Start groups for EVACUATE zones, replan blocked routes, move each group one cell.
        Return {zone_id: remaining path} for the display."""
        raise NotImplementedError


def travel_cost(env, start, goal, vehicle):
    """A* route cost for a rescue team (boats may cross CRITICAL water). Used by Rayyan's CSP."""
    _, cost, _ = astar(env.graph, start, [goal], allow_water=(vehicle == "boat"))
    return cost
