from common import Metrics
from search import ALGORITHMS, astar, passable


def _zone_id(z):        return getattr(z, "id", getattr(z, "zone_id", None))
def _zone_pos(z):       return getattr(z, "pos", getattr(z, "position", None))
def _needs_evac(z):     return str(getattr(z, "status", "")).upper() == "EVACUATE"
def _shelters(env):     return list(getattr(env, "shelters", []))
def _walkable(env, c):  return passable(env.graph, c, False)


def _bump(metrics, name, amount=1):
    """Increment a Metrics counter if it exists (no crash if the field name differs)."""
    try:
        setattr(metrics, name, getattr(metrics, name, 0) + amount)
    except Exception:
        pass



class RoutingAgent:
    def __init__(self, algorithm="astar"):
        self.algorithm = algorithm
        self.search = ALGORITHMS[algorithm]
        self.groups = {}           # zone_id -> evacuee group walking to a shelter
        self.metrics = Metrics()

    # ---- planning ---------------------------------------------------------
    def _plan(self, env, start):
        """Search from start to the nearest reachable shelter. Returns a path
        (list of cells beginning at start) or None if no route exists."""
        goals = [s for s in _shelters(env) if _walkable(env, s)]
        if not goals:
            return None
        path, _cost, expanded = self.search(env.graph, start, goals, allow_water=False)
        _bump(self.metrics, "nodes_expanded", expanded if isinstance(expanded, int)
              else len(expanded or []))
        _bump(self.metrics, "searches")
        return list(path) if path else None

    def _route_blocked(self, env, path):
        """True if any remaining cell on the route is no longer passable."""
        return any(not _walkable(env, c) for c in path)

    # ---- main loop --------------------------------------------------------
    def update(self, env, zones):
        """Start groups for EVACUATE zones, replan blocked routes, move each group one cell.
        Return {zone_id: remaining path} for the display."""
        # 1. Spawn a group for every zone that has just been ordered to evacuate.
        for z in zones:
            zid = _zone_id(z)
            if _needs_evac(z) and zid not in self.groups:
                start = _zone_pos(z)
                path = self._plan(env, start)
                self.groups[zid] = {
                    "pos": start,
                    "path": path or [start],
                    "arrived": False,
                    "stuck": path is None,
                    "steps": 0,
                }
                _bump(self.metrics, "groups_started")

        # 2. Replan blocked routes, then advance every active group one cell.
        for zid, g in self.groups.items():
            if g["arrived"]:
                continue

            # path[0] is the group's current cell; path[1:] is what is left to walk
            remaining = g["path"][1:]
            if g["stuck"] or self._route_blocked(env, remaining):
                new_path = self._plan(env, g["pos"])
                _bump(self.metrics, "replans")
                if new_path is None:           # no route right now: wait and retry next tick
                    g["stuck"] = True
                    g["path"] = [g["pos"]]
                    _bump(self.metrics, "wait_ticks")
                    continue
                g["path"], g["stuck"] = new_path, False

            # move one cell along the route
            if len(g["path"]) > 1:
                g["path"].pop(0)
                g["pos"] = g["path"][0]
                g["steps"] += 1
                _bump(self.metrics, "steps_walked")

            if g["pos"] in _shelters(env):
                g["arrived"] = True
                _bump(self.metrics, "groups_arrived")

        # 3. Remaining path per zone, for the display
        return {zid: list(g["path"]) for zid, g in self.groups.items()}


def travel_cost(env, start, goal, vehicle):
    """A* route cost for a rescue team (boats may cross CRITICAL water). Used by Rayyan's CSP."""
    _, cost, _ = astar(env.graph, start, [goal], allow_water=(vehicle == "boat"))
    return cost
from search import ALGORITHMS, astar, passable


# ---- adapters: change these if your env/zone/Metrics names differ ----------
def _zone_id(z):        return getattr(z, "id", getattr(z, "zone_id", None))
def _zone_pos(z):       return getattr(z, "pos", getattr(z, "position", None))
def _needs_evac(z):     return str(getattr(z, "status", "")).upper() == "EVACUATE"
def _shelters(env):     return list(getattr(env, "shelters", []))
def _walkable(env, c):  return passable(env.graph, c, False)


def _bump(metrics, name, amount=1):
    """Increment a Metrics counter if it exists (no crash if the field name differs)."""
    try:
        setattr(metrics, name, getattr(metrics, name, 0) + amount)
    except Exception:
        pass
# -----------------------------------------------------------------------------


class RoutingAgent:
    def __init__(self, algorithm="astar"):
        self.algorithm = algorithm
        self.search = ALGORITHMS[algorithm]
        self.groups = {}           # zone_id -> evacuee group walking to a shelter
        self.metrics = Metrics()

    # ---- planning ---------------------------------------------------------
    def _plan(self, env, start):
        """Search from start to the nearest reachable shelter. Returns a path
        (list of cells beginning at start) or None if no route exists."""
        goals = [s for s in _shelters(env) if _walkable(env, s)]
        if not goals:
            return None
        path, _cost, expanded = self.search(env.graph, start, goals, allow_water=False)
        _bump(self.metrics, "nodes_expanded", expanded if isinstance(expanded, int)
              else len(expanded or []))
        _bump(self.metrics, "searches")
        return list(path) if path else None

    def _route_blocked(self, env, path):
        """True if any remaining cell on the route is no longer passable."""
        return any(not _walkable(env, c) for c in path)

    # ---- main loop --------------------------------------------------------
    def update(self, env, zones):
        """Start groups for EVACUATE zones, replan blocked routes, move each group one cell.
        Return {zone_id: remaining path} for the display."""
        # 1. Spawn a group for every zone that has just been ordered to evacuate.
        for z in zones:
            zid = _zone_id(z)
            if _needs_evac(z) and zid not in self.groups:
                start = _zone_pos(z)
                path = self._plan(env, start)
                self.groups[zid] = {
                    "pos": start,
                    "path": path or [start],
                    "arrived": False,
                    "stuck": path is None,
                    "steps": 0,
                }
                _bump(self.metrics, "groups_started")

        # 2. Replan blocked routes, then advance every active group one cell.
        for zid, g in self.groups.items():
            if g["arrived"]:
                continue

            # path[0] is the group's current cell; path[1:] is what is left to walk
            remaining = g["path"][1:]
            if g["stuck"] or self._route_blocked(env, remaining):
                new_path = self._plan(env, g["pos"])
                _bump(self.metrics, "replans")
                if new_path is None:           # no route right now: wait and retry next tick
                    g["stuck"] = True
                    g["path"] = [g["pos"]]
                    _bump(self.metrics, "wait_ticks")
                    continue
                g["path"], g["stuck"] = new_path, False

            # move one cell along the route
            if len(g["path"]) > 1:
                g["path"].pop(0)
                g["pos"] = g["path"][0]
                g["steps"] += 1
                _bump(self.metrics, "steps_walked")

            if g["pos"] in _shelters(env):
                g["arrived"] = True
                _bump(self.metrics, "groups_arrived")

        # 3. Remaining path per zone, for the display
        return {zid: list(g["path"]) for zid, g in self.groups.items()}


def travel_cost(env, start, goal, vehicle):
    """A* route cost for a rescue team (boats may cross CRITICAL water). Used by Rayyan's CSP."""
    _, cost, _ = astar(env.graph, start, [goal], allow_water=(vehicle == "boat"))
    return cost