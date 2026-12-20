"""Member 2 (Maryam): BFS, UCS and A* on the road graph.

State: cell (row, col) | Actions: up/down/left/right | Goal: any shelter
Path cost: sum of step costs, step cost = 1 + ALPHA * risk(cell entered)
"""
import heapq
import itertools
from collections import deque

from config import ALPHA, RISK


def passable(graph, cell, allow_water=False):
    """Closed roads stop everyone; CRITICAL water stops walkers and trucks, not boats."""
    raise NotImplementedError


def step_cost(graph, a, b):
    raise NotImplementedError


def manhattan_to_nearest(goals):
    """Return h(n): Manhattan distance from n to the nearest goal (admissible and consistent)."""
    raise NotImplementedError


def astar(graph, start, goals, h=None, allow_water=False):
    """Return (path, cost, nodes_expanded). path is None when no route exists."""
    raise NotImplementedError


def ucs(graph, start, goals, allow_water=False):
    """Uniform-cost search = A* with h(n) = 0."""
    return astar(graph, start, goals, h=lambda n: 0, allow_water=allow_water)


def bfs(graph, start, goals, allow_water=False):
    """Fewest moves, ignores flood risk. Return (path, cost, nodes_expanded)."""
    raise NotImplementedError


ALGORITHMS = {"bfs": bfs, "ucs": ucs, "astar": astar}
