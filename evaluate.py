"""Member 2 (Maryam): run every scenario without the UI, save results.csv and charts.

Compares routing (BFS vs UCS vs A*) and allocation (CSP vs plain backtracking vs greedy).
Run: python evaluate.py
"""
import csv

SCENARIOS = [
    "scenarios/s1_light_rain.json",
    "scenarios/s2_heavy_rain.json",
    "scenarios/s3_blocked_roads.json",
    "scenarios/s4_few_teams.json",
]


def main():
    # TODO: for each scenario x algorithm, run Simulation headless and record the metrics
    # TODO: write results/results.csv and draw bar charts with matplotlib
    raise NotImplementedError


if __name__ == "__main__":
    main()
