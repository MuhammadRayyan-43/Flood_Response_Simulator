import time

from config import MAX_TRAVEL, TRIPS
from csp import AllocationCSP
from routing_agent import travel_cost


def affected_zones(zones):
    return [z for z in zones if z.status in ("EVACUATE", "RESTRICTED") and z.people_left > 0]


def travel_table(env, zones, teams):
    return {(t.team_id, z.zone_id): travel_cost(env, t.base, z.centre, t.vehicle) for t in teams for z in zones}


def greedy(zones, teams, travel):
    used = {t.team_id: 0 for t in teams}
    assignment = {}
    for z in zones:
        options = [t for t in teams if t.available and travel[(t.team_id, z.zone_id)] < float("inf")
                   and used[t.team_id] + z.people_left <= t.capacity * TRIPS]
        if options:
            best = min(options, key=lambda t: travel[(t.team_id, z.zone_id)])
            assignment[z.zone_id] = best.team_id
            used[best.team_id] += z.people_left
        else:
            assignment[z.zone_id] = None
    return assignment


def count_violations(assignment, zones, teams, travel):
    """Check every constraint C1-C5 and count how many are broken."""
    zone_by_id = {z.zone_id: z for z in zones}
    team_by_id = {t.team_id: t for t in teams}
    violations = 0
    load = {t.team_id: 0 for t in teams}
    for zid, tid in assignment.items():
        z = zone_by_id[zid]
        if tid is None:
            violations += z.high_priority                                         # C4
            continue
        t = team_by_id[tid]
        violations += (z.status == "RESTRICTED" and t.vehicle != "boat")          # C1
        violations += travel[(tid, zid)] > MAX_TRAVEL                             # C2
        violations += not t.available                                             # C3
        load[tid] += z.people_left
    violations += sum(load[t.team_id] > t.capacity * TRIPS for t in teams)       # C5
    return violations


class AllocationAgent:
    def __init__(self, method="csp"):
        self.method = method
        self.assignment = {}
        self.last = {}          # metrics of the most recent allocation

    def allocate(self, env):
        zones = affected_zones(env.zones)
        if not zones:
            self.assignment, self.last = {}, {}
            return self.assignment
        travel = travel_table(env, zones, env.teams)
        t0 = time.perf_counter()
        failed = 0
        if self.method == "greedy":
            result = greedy(zones, env.teams, travel)
        else:
            csp = AllocationCSP(zones, env.teams, travel)
            result = csp.solve(heuristics=(self.method == "csp"))
            failed = csp.failed_assignments
        ms = (time.perf_counter() - t0) * 1000
        solved = result is not None
        if not solved:
            result = {z.zone_id: None for z in zones}       # no valid allocation exists
        priority = [z for z in zones if z.high_priority]
        self.assignment = result
        self.last = {
            "time": env.time, "zones": len(zones), "solved": solved,
            "covered": sum(result[z.zone_id] is not None for z in zones),
            "priority_total": len(priority),
            "priority_covered": sum(result[z.zone_id] is not None for z in priority),
            "violations": count_violations(result, zones, env.teams, travel) if solved else 0,
            "failed_assignments": failed, "ms": ms,
        }
        return self.assignment