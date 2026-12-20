"""Member 1 (Dayan): the city grid, the flood rule and the road graph."""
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
        # TODO: load the scenario JSON, the map file and the elevation file
        # TODO: create self.water, self.zones, self.teams, self.shelters, self.closed
        # TODO: self.graph = self._build_graph(); self._update_graph()
        raise NotImplementedError

    def _build_graph(self):
        """One NetworkX node per non-river cell, edges between up/down/left/right neighbours."""
        raise NotImplementedError

    def _update_graph(self):
        """Copy water into the graph: each node gets water, level, blocked, closed."""
        raise NotImplementedError

    def kind(self, cell):
        """'road', 'home', 'hospital', 'shelter', 'base' or 'river'."""
        raise NotImplementedError

    def step(self):
        """Advance the flood one time step (compute the new water grid from a copy of the old one)."""
        raise NotImplementedError

    def zone_water(self, zone):
        """A zone is as flooded as its deepest cell."""
        raise NotImplementedError

    def get_graph(self):
        return self.graph
