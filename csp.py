"""Member 3 (Rayyan): rescue-team allocation as a Constraint Satisfaction Problem.

Variables: affected zones | Domains: teams + None
C1 vehicle type (unary)  C2 reachability (unary)  C3 availability (unary)
C4 priority (unary)      C5 capacity (global, per team)
"""
from config import MAX_TRAVEL, TRIPS


class AllocationCSP:
    def __init__(self, zones, teams, travel):
        """travel[(team_id, zone_id)] = A* cost from the team's base to the zone."""
        self.zones = {z.zone_id: z for z in zones}
        self.teams = {t.team_id: t for t in teams}
        self.travel = travel
        self.variables = [z.zone_id for z in zones]
        self.failed_assignments = 0
        self.domains = {v: self.node_consistent_domain(self.zones[v]) for v in self.variables}

    def node_consistent_domain(self, zone):
        """Apply C1-C4 once before search."""
        raise NotImplementedError

    def capacity_ok(self, var, value, assignment):
        """Constraint C5."""
        raise NotImplementedError

    def select_mrv(self, assignment, domains):
        raise NotImplementedError

    def order_lcv(self, var, assignment, domains):
        raise NotImplementedError

    def forward_check(self, var, value, assignment, domains):
        """Return (pruned list, ok)."""
        raise NotImplementedError

    def backtrack(self, assignment, domains, heuristics):
        raise NotImplementedError

    def solve(self, heuristics=True):
        domains = {v: list(d) for v, d in self.domains.items()}
        return self.backtrack({}, domains, heuristics)
