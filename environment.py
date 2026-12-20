"""Environment for the Flood Response Simulator (AI-211 project).

World model
-----------
* Grid of cells (row, col). Each cell has a flood level: 0 dry, 1 shallow, 2 deep, 3 impassable.
* Roads can also be blocked outright (debris, collapsed bridge).
* Rescue teams start at/near a depot; victims wait at fixed cells with an urgency and a head-count.

Course concepts used
--------------------
* State-space search: `RoutingProblem` is a formal problem (initial state, actions,
  transition, goal test, step cost, heuristic) for BFS / UCS / A*.
* CSP: victims = variables, teams = values; the domains come from knowledge_base.py.
"""
import copy
import json
import random
from dataclasses import dataclass, field

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
MAX_PASSABLE = 2          # flood level 3 or more cannot be driven through


@dataclass
class Team:
    id: str
    pos: tuple
    capacity: int = 4                       # people carried per trip
    assigned: list = field(default_factory=list)


@dataclass
class Victim:
    id: str
    pos: tuple
    urgency: int = 1                        # 1 low, 2 medium, 3 critical
    people: int = 1
    rescued: bool = False


class Environment:
    def __init__(self, name, rows, cols, rain="light", blocked=None, flood=None,
                 depot=(0, 0), teams=None, victims=None, seed=42):
        self.name, self.rows, self.cols, self.rain = name, rows, cols, rain
        self.depot = tuple(depot)
        self.seed = seed
        self.blocked = {tuple(b) for b in (blocked or [])}
        self.flood = [[0] * cols for _ in range(rows)]
        for r, c, lvl in (flood or []):
            self.flood[r][c] = lvl
        self.teams = [Team(t["id"], tuple(t["pos"]), t.get("capacity", 4)) for t in (teams or [])]
        self.victims = [Victim(v["id"], tuple(v["pos"]), v.get("urgency", 1), v.get("people", 1))
                        for v in (victims or [])]
        self.time = 0
        self.rng = random.Random(seed)
        self._initial = copy.deepcopy((self.flood, self.teams, self.victims))

    # ---------- loading / resetting ----------
    @classmethod
    def from_json(cls, path):
        with open(path) as f:
            d = json.load(f)
        return cls(d.get("name", path), d["rows"], d["cols"], d.get("rain", "light"),
                   d.get("blocked"), d.get("flood"), d.get("depot", (0, 0)),
                   d.get("teams"), d.get("victims"), d.get("seed", 42))

    load = from_json                         # alias

    def reset(self):
        """Back to the scenario's starting state (so every algorithm gets the same world)."""
        self.flood, self.teams, self.victims = copy.deepcopy(self._initial)
        self.time = 0
        self.rng = random.Random(self.seed)

    # ---------- map queries ----------
    def in_bounds(self, cell):
        r, c = cell
        return 0 <= r < self.rows and 0 <= c < self.cols

    def flood_level(self, cell):
        return self.flood[cell[0]][cell[1]]

    def is_passable(self, cell):
        return (self.in_bounds(cell) and cell not in self.blocked
                and self.flood_level(cell) <= MAX_PASSABLE)

    def neighbors(self, cell):
        r, c = cell
        for dr, dc in DIRS:
            n = (r + dr, c + dc)
            if self.is_passable(n):
                yield n

    def move_cost(self, cell):
        """Cost of ENTERING a cell: dry = 1, shallow = 3, deep = 5."""
        return 1 + 2 * self.flood_level(cell)

    def path_cost(self, path):
        return sum(self.move_cost(c) for c in path[1:])

    @staticmethod
    def heuristic(a, b):
        """Manhattan distance. Admissible and consistent because every move costs >= 1."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    # ---------- dynamics ----------
    def step(self):
        """One tick. Deep water spreads to neighbours: often in heavy rain, rarely in light rain."""
        self.time += 1
        prob = 0.30 if self.rain == "heavy" else 0.05
        grow = []
        for r in range(self.rows):
            for c in range(self.cols):
                if self.flood[r][c] >= 2:
                    for dr, dc in DIRS:
                        n = (r + dr, c + dc)
                        if self.in_bounds(n) and self.flood_level(n) < 3 and self.rng.random() < prob:
                            grow.append(n)
        for r, c in grow:
            self.flood[r][c] = min(3, self.flood[r][c] + 1)

    def remaining_victims(self):
        return [v for v in self.victims if not v.rescued]

    def get_victim(self, vid):
        return next(v for v in self.victims if v.id == vid)

    def get_team(self, tid):
        return next(t for t in self.teams if t.id == tid)

    def rescue(self, victim_id):
        self.get_victim(victim_id).rescued = True

    def render(self):
        """Text map: D depot, T team, V victim, # blocked, digits = flood level."""
        tpos = {t.pos for t in self.teams}
        vpos = {v.pos for v in self.remaining_victims()}
        lines = []
        for r in range(self.rows):
            row = ""
            for c in range(self.cols):
                cell = (r, c)
                if cell == self.depot: row += "D"
                elif cell in tpos: row += "T"
                elif cell in vpos: row += "V"
                elif cell in self.blocked: row += "#"
                else: row += str(self.flood[r][c]) if self.flood[r][c] else "."
            lines.append(row)
        return "\n".join(lines)


class RoutingProblem:
    """Formal search problem: find a cheap path from `start` to `goal` on the grid.

    Used by BFS (ignores costs), UCS (uses step_cost) and A* (adds h).
    """
    def __init__(self, env, start, goal):
        self.env, self.initial, self.goal = env, tuple(start), tuple(goal)

    def actions(self, state):
        return list(self.env.neighbors(state))     # an action = "move to that neighbour"

    def result(self, state, action):
        return action

    def step_cost(self, state, action):
        return self.env.move_cost(action)

    def is_goal(self, state):
        return state == self.goal

    def h(self, state):
        return self.env.heuristic(state, self.goal)
    