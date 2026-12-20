"""Member 3 (Rayyan): the allocation agent - which rescue team goes to which zone."""
from config import MAX_TRAVEL, TRIPS
from csp import AllocationCSP
from routing_agent import travel_cost


def greedy(zones, teams, travel):
    """Baseline: each zone in list order takes its nearest team with room. Never backtracks."""
    raise NotImplementedError


def count_violations(assignment, zones, teams, travel):
    """Count how many of C1-C5 the assignment breaks."""
    raise NotImplementedError


class AllocationAgent:
    def __init__(self, method="csp"):      # "csp", "plain" (no heuristics) or "greedy"
        self.method = method
        self.assignment = {}
        self.last = {}                     # metrics of the most recent allocation

    def allocate(self, env):
        """Return {zone_id: team_id or None} and fill self.last with metrics."""
        raise NotImplementedError
