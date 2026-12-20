"""Member 1 (Dayan): the simulation loop that joins all three agents.

Each step: 1. flood spreads -> 2. KB labels zones -> 3a. routes -> 3b. teams -> 4. display/log
Run: python main.py scenarios/s2_heavy_rain.json
"""
import sys

from allocation_agent import AllocationAgent
from environment import Environment
from knowledge_base import KnowledgeBase
from routing_agent import RoutingAgent


class Simulation:
    def __init__(self, scenario_path, algorithm="astar", allocator="csp"):
        self.env = Environment(scenario_path)
        self.kb = KnowledgeBase()                       # Dayan
        self.router = RoutingAgent(algorithm)           # Maryam
        self.allocator = AllocationAgent(allocator)     # Rayyan
        self.routes = {}
        self.finished = False

    def step(self):
        """TODO: env.step() -> kb.classify(env) -> router.update(env, zones)
        -> allocator.allocate(env) if kb.changed -> finished when env.time >= env.steps"""
        raise NotImplementedError


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "scenarios/s2_heavy_rain.json"
    # TODO: create Simulation(path) and run it with the Pygame window from ui.py
