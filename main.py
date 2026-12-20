import os
import sys

from allocation_agent import AllocationAgent
from environment import Environment
from knowledge_base import KnowledgeBase
from routing_agent import RoutingAgent

HERE = os.path.dirname(os.path.abspath(__file__))
SCENARIOS = [os.path.join(HERE, "scenarios", name) for name in [
    "s1_light_rain.json",
    "s2_heavy_rain.json",
    "s3_blocked_roads.json",
    "s4_few_teams.json",
]]


class Simulation:
    def __init__(self, scenario_path, algorithm="astar", allocator="csp"):
        self.scenario_path = scenario_path
        self.env = Environment(scenario_path)           # Dayan
        self.kb = KnowledgeBase()                       # Dayan
        self.router = RoutingAgent(algorithm)           # Maryam
        self.allocator = AllocationAgent(allocator)     # Rayyan
        self.routes = {}
        self.finished = False

    def step(self):
        """Advance the whole simulation by one time step."""
        if self.finished:
            return
        self.env.step()                                             # 1. flood spreads
        self.kb.classify(self.env)                                  # 2. zones labelled
        self.routes = self.router.update(self.env, self.env.zones)  # 3a. routes planned / replanned
        if self.kb.changed:                                         # 3b. re-allocate only on change
            self.allocator.allocate(self.env)
            if self.allocator.last:
                self.router.metrics.allocation_log.append(dict(self.allocator.last))
        if self.env.time >= self.env.steps:
            self.finished = True

    def run(self):
        """Run to the last step with no window (used by evaluate.py and --headless)."""
        while not self.finished:
            self.step()
        return self


def headless():
    for path in SCENARIOS:
        sim = Simulation(path).run()
        m = sim.router.metrics
        print(f"{sim.env.name:<18} evacuated={m.evacuated:<4} nodes={m.nodes_expanded:<5} "
              f"replans={m.replans:<3} allocations={len(m.allocation_log)}")


if __name__ == "__main__":
    if "--headless" in sys.argv:
        headless()
    else:
        import ui
        start = 1                                       # S2 heavy rain by default
        if len(sys.argv) > 1 and sys.argv[1].isdigit():
            start = min(max(int(sys.argv[1]) - 1, 0), len(SCENARIOS) - 1)
        ui.run(Simulation, SCENARIOS, start)