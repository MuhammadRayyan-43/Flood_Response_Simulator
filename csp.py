from config import MAX_TRAVEL, TRIPS


class AllocationCSP:
    def __init__(self, zones, teams, travel):
        """travel[(team_id, zone_id)] = A* route cost from the team's base to the zone."""
        self.zones = {z.zone_id: z for z in zones}
        self.teams = {t.team_id: t for t in teams}
        self.travel = travel
        self.variables = [z.zone_id for z in zones]
        self.failed_assignments = 0
        self.domains = {v: self.node_consistent_domain(self.zones[v]) for v in self.variables}

    # ---------- unary constraints C1-C4 (node consistency) ----------
    def node_consistent_domain(self, zone):
        domain = []
        for t in self.teams.values():
            if not t.available:                                              # C3
                continue
            if zone.status == "RESTRICTED" and t.vehicle != "boat":          # C1
                continue
            if self.travel[(t.team_id, zone.zone_id)] > MAX_TRAVEL:          # C2
                continue
            domain.append(t.team_id)
        if not zone.high_priority:                                           # C4
            domain.append(None)
        return domain

    # ---------- global constraint C5 ----------
    def load(self, team_id, assignment):
        return sum(self.zones[z].people_left for z, t in assignment.items() if t == team_id)

    def remaining_capacity(self, team_id, assignment):
        return self.teams[team_id].capacity * TRIPS - self.load(team_id, assignment)

    def capacity_ok(self, var, value, assignment):
        return value is None or self.zones[var].people_left <= self.remaining_capacity(value, assignment)

    # ---------- heuristics ----------
    def select_mrv(self, assignment, domains):
        """Minimum remaining values ('fail-first'); ties -> HighPriority first, then more people."""
        unassigned = [v for v in self.variables if v not in assignment]
        return min(unassigned, key=lambda v: (len(domains[v]),
                                              not self.zones[v].high_priority,
                                              -self.zones[v].people_left))

    def order_lcv(self, var, assignment, domains):
        """Least constraining value ('fail-last'): the team that removes fewest options from
        other unassigned zones goes first; ties -> shorter travel. None is always tried last."""
        def ruled_out(team_id):
            left = self.remaining_capacity(team_id, assignment) - self.zones[var].people_left
            return sum(1 for other in self.variables
                       if other not in assignment and other != var
                       and team_id in domains[other] and self.zones[other].people_left > left)
        teams = [t for t in domains[var] if t is not None]
        teams.sort(key=lambda t: (ruled_out(t), self.travel[(t, var)]))
        return teams + ([None] if None in domains[var] else [])

    # ---------- inference ----------
    def forward_check(self, var, value, assignment, domains):
        """Remove `value` from other zones that no longer fit in its remaining capacity."""
        pruned = []
        if value is None:
            return pruned, True
        left = self.remaining_capacity(value, assignment)
        for other in self.variables:
            if other not in assignment and value in domains[other] and self.zones[other].people_left > left:
                domains[other].remove(value)
                pruned.append((other, value))
                if not domains[other]:
                    return pruned, False                     # a domain is empty: fail now
        return pruned, True

    @staticmethod
    def restore(domains, pruned):
        for other, value in pruned:
            domains[other].append(value)

    # ---------- backtracking search ----------
    def backtrack(self, assignment, domains, heuristics):
        if len(assignment) == len(self.variables):
            return dict(assignment)
        if heuristics:
            var = self.select_mrv(assignment, domains)
            values = self.order_lcv(var, assignment, domains)
        else:
            var = next(v for v in self.variables if v not in assignment)
            values = list(domains[var])
        for value in values:
            if self.capacity_ok(var, value, assignment):
                assignment[var] = value
                pruned, ok = self.forward_check(var, value, assignment, domains) if heuristics else ([], True)
                if ok:
                    result = self.backtrack(assignment, domains, heuristics)
                    if result is not None:
                        return result
                self.restore(domains, pruned)
                del assignment[var]
            self.failed_assignments += 1
        return None

    def solve(self, heuristics=True):
        domains = {v: list(d) for v, d in self.domains.items()}
        return self.backtrack({}, domains, heuristics)