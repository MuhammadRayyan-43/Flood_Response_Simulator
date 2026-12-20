"""Member 1 (Dayyan): the city grid, the flood rule and the road graph."""
import json
import os

import networkx as nx
import numpy as np

from common import Team, Zone
from config import ELEVATION_STEP, MAX_DEPTH, RIVER_MAX, RIVER_START, SPREAD_RATE, water_level

KIND = {"~": "river", ".": "road", "H": "home", "+": "hospital", "S": "shelter", "B": "base"}
NEIGHBOURS = [(-1, 0), (1, 0), (0, -1), (0, 1)]   # up, down, left, right


class Environment:
    """The simulated city: fully observable, deterministic, dynamic, discrete."""

    def __init__(self, scenario_path):
        with open(scenario_path) as f:
            scenario = json.load(f)
        folder = os.path.dirname(scenario_path)
        self.name = scenario["name"]
        self.steps = scenario["steps"]
        self.rain_rate = scenario["rain_rate"]

        # map file: one text row per grid row, one character per cell (see KIND)
        with open(os.path.join(folder, scenario["map"])) as f:
            self.grid = [list(line.rstrip("\n")) for line in f if line.strip()]
        self.rows, self.cols = len(self.grid), len(self.grid[0])

        # elevation file: numbers, same shape as the map
        with open(os.path.join(folder, scenario["elevation"])) as f:
            self.elevation = np.array([[int(ch) for ch in line.strip()] for line in f if line.strip()])

        self.time = 0
        self.water = np.zeros((self.rows, self.cols))
        self.river = np.array([[ch == "~" for ch in row] for row in self.grid])
        self.water[self.river] = RIVER_START

        self.zones = [Zone(z["id"], self._rect(z["rows"], z["cols"]), z["population"])
                      for z in scenario["zones"]]
        self.teams = [Team(t["id"], tuple(t["base"]), t["vehicle"], t["capacity"], t.get("available", True))
                      for t in scenario["teams"]]
        self.shelters = [(r, c) for r in range(self.rows) for c in range(self.cols)
                         if self.grid[r][c] == "S"]
        self.closed = {tuple(c) for c in scenario.get("blocked_roads", [])}

        self.graph = self._build_graph()
        self._update_graph()

    def _rect(self, rows, cols):
        """All non-river cells inside a rectangle of the map."""
        return [(r, c) for r in range(rows[0], rows[1] + 1) for c in range(cols[0], cols[1] + 1)
                if self.grid[r][c] != "~"]

    def _build_graph(self):
        """One NetworkX node per non-river cell, edges between up/down/left/right neighbours."""
        g = nx.Graph()
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] != "~":
                    g.add_node((r, c))
        for r, c in list(g.nodes):
            for dr, dc in NEIGHBOURS:
                n = (r + dr, c + dc)
                if n in g:
                    g.add_edge((r, c), n)
        return g

    def _update_graph(self):
        """Copy water into the graph: each node gets water, level, blocked, closed."""
        for (r, c) in self.graph.nodes:
            w = float(self.water[r, c])
            level = water_level(w)
            self.graph.nodes[(r, c)]["water"] = w
            self.graph.nodes[(r, c)]["level"] = level
            self.graph.nodes[(r, c)]["blocked"] = level == "CRITICAL"
            self.graph.nodes[(r, c)]["closed"] = (r, c) in self.closed

    def kind(self, cell):
        """'road', 'home', 'hospital', 'shelter', 'base' or 'river'."""
        r, c = cell
        return KIND[self.grid[r][c]]

    def step(self):
        """Advance the flood one time step.
        1. River cells rise by rain_rate (up to RIVER_MAX).
        2. Water flows from a wet cell to each neighbour whose water surface
           (ground height + depth) is lower: the neighbour gains SPREAD_RATE x the difference.
        The new grid is computed from a copy of the old one, so loop order does not matter."""
        old = self.water.copy()
        new = old.copy()
        new[self.river] = np.minimum(RIVER_MAX, old[self.river] + self.rain_rate)
        surface = old + ELEVATION_STEP * self.elevation
        for r in range(self.rows):
            for c in range(self.cols):
                if old[r, c] <= 0.1:
                    continue
                for dr, dc in NEIGHBOURS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols and not self.river[nr, nc]:
                        diff = surface[r, c] - surface[nr, nc]
                        if diff > 0:
                            new[nr, nc] += SPREAD_RATE * diff
        self.water = np.minimum(new, MAX_DEPTH)
        self.time += 1
        self._update_graph()

    def zone_water(self, zone):
        """A zone is as flooded as its deepest cell."""
        return max(self.water[r, c] for r, c in zone.cells)

    def get_graph(self):
        return self.graph