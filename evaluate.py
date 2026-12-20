import csv
import os
import time

import matplotlib
matplotlib.use("Agg")                   
import matplotlib.pyplot as plt

from environment import Simulation

SCENARIOS = [
    "scenarios/s1_light_rain.json",
    "scenarios/s2_heavy_rain.json",
    "scenarios/s3_blocked_roads.json",
    "scenarios/s4_few_teams.json",
]

ROUTING_ALGOS = ["bfs", "ucs", "astar"]
ALLOC_METHODS = ["csp", "plain", "greedy"]
DEFAULT_ROUTING = "astar"                  # used while comparinng allocation methods
DEFAULT_ALLOC = "csp"                      # used while comparing routing algorithms
MAX_TICKS = 500                            # safety cap so a bad run cannot loop forever
OUT_DIR = "results"


# ---- adapters: change these if your Simulation / agent names differ ---------
def make_sim(scenario, routing, allocation):
    return Simulation(scenario, routing=routing, allocation=allocation)


def sim_finished(sim):
    return bool(getattr(sim, "done", False))


def routing_metrics(sim):
    m = getattr(getattr(sim, "routing_agent", None), "metrics", None)
    return dict(vars(m)) if m is not None else {}


def allocation_metrics(sim):
    return dict(getattr(getattr(sim, "allocation_agent", None), "last", {}) or {})
# -----------------------------------------------------------------------------


def run_one(scenario, routing, allocation):
    """Run one headless simulation and return a flat dict of metrics."""
    name = os.path.splitext(os.path.basename(scenario))[0]
    row = {"scenario": name, "routing": routing, "allocation": allocation}
    try:
        sim = make_sim(scenario, routing, allocation)
        start = time.perf_counter()
        ticks = 0
        while not sim_finished(sim) and ticks < MAX_TICKS:
            sim.step()
            ticks += 1
        row["runtime_ms"] = round((time.perf_counter() - start) * 1000, 2)
        row["ticks"] = ticks
        row["hit_tick_cap"] = ticks >= MAX_TICKS
        row.update(routing_metrics(sim))
        row.update({f"alloc_{k}": v for k, v in allocation_metrics(sim).items()})
        row["error"] = ""
    except Exception as exc:               # one broken run must not kill the whole evaluation
        row["error"] = f"{type(exc).__name__}: {exc}"
    return row


def run_all():
    """Two experiments: vary routing with allocation fixed, then vary allocation with routing fixed."""
    rows = []
    for scenario in SCENARIOS:
        for algo in ROUTING_ALGOS:
            row = run_one(scenario, algo, DEFAULT_ALLOC)
            row["experiment"], row["algorithm"] = "routing", algo
            rows.append(row)
            print(f"[routing]    {row['scenario']:<20} {algo:<6} {row.get('error') or 'ok'}")
        for method in ALLOC_METHODS:
            row = run_one(scenario, DEFAULT_ROUTING, method)
            row["experiment"], row["algorithm"] = "allocation", method
            rows.append(row)
            print(f"[allocation] {row['scenario']:<20} {method:<6} {row.get('error') or 'ok'}")
    return rows


def write_csv(rows, path):
    lead = ["experiment", "scenario", "algorithm", "routing", "allocation"]
    extra = sorted({k for r in rows for k in r} - set(lead))
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=lead + extra, restval="")
        writer.writeheader()
        writer.writerows(rows)
    print(f"saved {path}")


def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def bar_chart(rows, experiment, metric, path):
    """Grouped bar chart: x = scenario, one bar per algorithm, y = metric."""
    subset = [r for r in rows if r["experiment"] == experiment and _is_number(r.get(metric))]
    if not subset:
        return                              # metric does not exist in this project, skip it
    scenarios = [os.path.splitext(os.path.basename(s))[0] for s in SCENARIOS]
    algos = ROUTING_ALGOS if experiment == "routing" else ALLOC_METHODS
    width = 0.8 / len(algos)

    fig, ax = plt.subplots(figsize=(9, 5))
    for i, algo in enumerate(algos):
        values = []
        for sc in scenarios:
            match = [r[metric] for r in subset if r["scenario"] == sc and r["algorithm"] == algo]
            values.append(match[0] if match else 0)
        xs = [j + i * width for j in range(len(scenarios))]
        ax.bar(xs, values, width, label=algo)
    ax.set_xticks([j + 0.4 - width / 2 for j in range(len(scenarios))])
    ax.set_xticklabels(scenarios, rotation=15)
    ax.set_ylabel(metric)
    ax.set_title(f"{experiment}: {metric}")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"saved {path}")


def draw_charts(rows):
    routing_metrics_to_plot = ["nodes_expanded", "replans", "steps_walked", "runtime_ms"]
    alloc_metrics_to_plot = ["alloc_violations", "alloc_assigned", "alloc_nodes", "runtime_ms"]
    for m in routing_metrics_to_plot:
        bar_chart(rows, "routing", m, os.path.join(OUT_DIR, f"routing_{m}.png"))
    for m in alloc_metrics_to_plot:
        bar_chart(rows, "allocation", m, os.path.join(OUT_DIR, f"allocation_{m}.png"))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = run_all()
    write_csv(rows, os.path.join(OUT_DIR, "results.csv"))
    draw_charts(rows)


if __name__ == "__main__":
    main()