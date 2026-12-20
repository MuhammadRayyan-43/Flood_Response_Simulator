"""Member 1 (Dayyan): the city grid, the flood rule and the road graph."""
import json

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

        # map file: one text row per grid row, one character per cell (see KIND)
        with open(scenario["map"]) as f:
            self.grid = [list(line.rstrip("\n")) for line in f if line.strip()]
        self.rows, self.cols = len(self.grid), len(self.grid[0])

        # elevation file: numbers, same shape as the map
        try:
            self.elevation = np.loadtxt(scenario["elevation"], delimiter=",")
        except ValueError:
            self.elevation = np.loadtxt(scenario["elevation"])

        self.time = 0
        self.water = np.zeros((self.rows, self.cols))
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == "~":
                    self.water[r, c] = RIVER_START

        self.zones = [Zone(**z) for z in scenario.get("zones", [])]
        self.teams = [Team(**t) for t in scenario.get("teams", [])]
        self.shelters = [(r, c) for r in range(self.rows) for c in range(self.cols)
                         if self.grid[r][c] == "S"]
        self.closed = {tuple(c) for c in scenario.get("closed", [])}

        self.graph = self._build_graph()
        self._update_graph()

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
            self.graph.nodes[(r, c)]["blocked"] = level in ("deep", "critical")
            self.graph.nodes[(r, c)]["closed"] = (r, c) in self.closed

    def kind(self, cell):
        """'road', 'home', 'hospital', 'shelter', 'base' or 'river'."""
        r, c = cell
        return KIND[self.grid[r][c]]

    def step(self):
        """Advance the flood one time step (compute the new water grid from a copy of the old one)."""
        old = self.water.copy()
        new = old.copy()
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == "~":
                    new[r, c] = min(RIVER_MAX, old[r, c] + 1)      # river keeps rising
                    continue
                best = old[r, c]
                for dr, dc in NEIGHBOURS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        climb = max(0, self.elevation[r, c] - self.elevation[nr, nc])
                        inflow = old[nr, nc] * SPREAD_RATE - ELEVATION_STEP * climb
                        best = max(best, inflow)
                new[r, c] = min(MAX_DEPTH, best)
        self.water = new
        self.time += 1
        self._update_graph()

    def zone_water(self, zone):
        """A zone is as flooded as its deepest cell."""
        return max(self.water[r, c] for r, c in zone.cells)

    def get_graph(self):
        return self.graph