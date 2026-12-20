import heapq
import itertools
from collections import deque

from config import ALPHA, RISK


# ----- adapters: change these if your graph/config names differ ---------------
def _neighbors(graph, cell):
    return graph.neighbors(cell)


def _status(graph, cell):
    return graph.nodes[cell]["level"]


def _risk(graph, cell):
    """Numeric risk of a cell. Works if RISK maps level -> number."""
    level = _status(graph, cell)
    value = RISK.get(level, 0) if hasattr(RISK, "get") else 0
    return value if isinstance(value, (int, float)) else 0
# -----------------------------------------------------------------------------


def passable(graph, cell, allow_water=False):
    """Closed roads stop everyone; CRITICAL water stops walkers and trucks, not boats."""
    if graph.nodes[cell]["closed"]:
        return False
    level = _status(graph, cell)
    if level == "CRITICAL":
        return bool(allow_water)
    return True


def step_cost(graph, a, b):
    """Cost of moving from a into b: 1 + ALPHA * risk(b)."""
    return 1 + ALPHA * _risk(graph, b)


def manhattan_to_nearest(goals):
    """Return h(n): Manhattan distance from n to the nearest goal (admissible and consistent)."""
    goal_list = list(goals)

    def h(n):
        return min(abs(n[0] - g[0]) + abs(n[1] - g[1]) for g in goal_list)

    return h


def _reconstruct(parent, node):
    path = []
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def astar(graph, start, goals, h=None, allow_water=False):
    """Return (path, cost, nodes_expanded). path is None when no route exists."""
    goal_set = set(goals)
    if not goal_set:
        return None, float("inf"), 0
    if h is None:
        h = manhattan_to_nearest(goal_set)

    counter = itertools.count()                 # tie-breaker so the heap never compares cells
    g_best = {start: 0}
    parent = {start: None}
    frontier = [(h(start), next(counter), 0, start)]   # (f, tie, g, cell)
    closed = set()
    expanded = 0

    while frontier:
        _f, _t, g, node = heapq.heappop(frontier)
        if node in closed:
            continue                            # stale heap entry
        if g > g_best.get(node, float("inf")):
            continue
        closed.add(node)
        expanded += 1

        if node in goal_set:
            return _reconstruct(parent, node), g, expanded

        for nxt in _neighbors(graph, node):
            if nxt in closed or not passable(graph, nxt, allow_water):
                continue
            new_g = g + step_cost(graph, node, nxt)
            if new_g < g_best.get(nxt, float("inf")):
                g_best[nxt] = new_g
                parent[nxt] = node
                heapq.heappush(frontier, (new_g + h(nxt), next(counter), new_g, nxt))

    return None, float("inf"), expanded


def ucs(graph, start, goals, allow_water=False):
    """Uniform-cost search = A* with h(n) = 0."""
    return astar(graph, start, goals, h=lambda n: 0, allow_water=allow_water)


def bfs(graph, start, goals, allow_water=False):
    """Fewest moves, ignores flood risk. Return (path, cost, nodes_expanded)."""
    goal_set = set(goals)
    if not goal_set:
        return None, float("inf"), 0

    parent = {start: None}
    queue = deque([start])
    expanded = 0

    while queue:
        node = queue.popleft()
        expanded += 1

        if node in goal_set:
            path = _reconstruct(parent, node)
           
            cost = sum(step_cost(graph, a, b) for a, b in zip(path, path[1:]))
            return path, cost, expanded

        for nxt in _neighbors(graph, node):
            if nxt not in parent and passable(graph, nxt, allow_water):
                parent[nxt] = node
                queue.append(nxt)

    return None, float("inf"), expanded


ALGORITHMS = {"bfs": bfs, "ucs": ucs, "astar": astar}
