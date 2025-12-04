import os
from textwrap import dedent

BASE = "src"


def write(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(dedent(content).lstrip("\n"))
    print("Created:", path)


def main() -> None:
    # ------------------------------------------------------------------
    # src/__init__.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "__init__.py"),
        '''\
# src package for SIH Logistics Optimizer (Version A - OR-Tools)
''',
    )

    # ------------------------------------------------------------------
    # src/domain.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "domain.py"),
        '''\
from dataclasses import dataclass
from typing import Dict, List


@dataclass
class Vessel:
    vessel_id: str
    name: str
    quality: str
    parcel_mt: float
    possible_ports: List[str]


@dataclass
class Port:
    name: str
    max_stock_mt: float
    max_vessel_calls: int
    rail_cost_per_mt_to_plant: Dict[str, float]


@dataclass
class PlantDemand:
    plant: str
    quality: str
    required_mt: float


@dataclass
class InputData:
    vessels: List[Vessel]
    ports: Dict[str, Port]
    demands: List[PlantDemand]


@dataclass
class AssignmentResult:
    vessel_id: str
    vessel_name: str
    chosen_port: str
    total_parcel_mt: float
    dispatch_to_plants: Dict[str, float]
    approx_cost_inr: float
''',
    )

    # ------------------------------------------------------------------
    # src/inputs.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "inputs.py"),
        '''\
from typing import Dict
from .domain import Vessel, Port, PlantDemand, InputData


def load_sample_inputs() -> InputData:
    """Return a small, hard-coded sample dataset for demo and testing."""

    # Four steel plants
    plants = ["Bokaro", "Rourkela", "Durgapur", "Burnpur"]

    # Ports with simple capacity and cost to each plant
    ports: Dict[str, Port] = {
        "Haldia": Port(
            name="Haldia",
            max_stock_mt=150000.0,
            max_vessel_calls=3,
            rail_cost_per_mt_to_plant={
                "Bokaro": 950.0,
                "Rourkela": 1050.0,
                "Durgapur": 900.0,
                "Burnpur": 980.0,
            },
        ),
        "Vizag": Port(
            name="Vizag",
            max_stock_mt=180000.0,
            max_vessel_calls=3,
            rail_cost_per_mt_to_plant={
                "Bokaro": 1100.0,
                "Rourkela": 970.0,
                "Durgapur": 1200.0,
                "Burnpur": 1180.0,
            },
        ),
        "Dhamra": Port(
            name="Dhamra",
            max_stock_mt=120000.0,
            max_vessel_calls=2,
            rail_cost_per_mt_to_plant={
                "Bokaro": 980.0,
                "Rourkela": 1020.0,
                "Durgapur": 1080.0,
                "Burnpur": 940.0,
            },
        ),
    }

    # Three qualities of coal for demonstration
    # (you can extend this later)
    vessels = [
        Vessel(
            vessel_id="V1",
            name="MV Ganga Glory",
            quality="Coking",
            parcel_mt=70000.0,
            possible_ports=["Haldia", "Vizag"],
        ),
        Vessel(
            vessel_id="V2",
            name="MV Bharat Star",
            quality="Coking",
            parcel_mt=55000.0,
            possible_ports=["Vizag", "Dhamra"],
        ),
        Vessel(
            vessel_id="V3",
            name="MV Odisha Queen",
            quality="Limestone",
            parcel_mt=75000.0,
            possible_ports=["Haldia", "Vizag"],
        ),
        Vessel(
            vessel_id="V4",
            name="MV Steel Infinity",
            quality="Coking",
            parcel_mt=65000.0,
            possible_ports=["Dhamra", "Haldia"],
        ),
    ]

    # Plant demand per quality (simple demo numbers)
    demands = [
        PlantDemand(plant="Bokaro", quality="Coking", required_mt=70000.0),
        PlantDemand(plant="Rourkela", quality="Coking", required_mt=55000.0),
        PlantDemand(plant="Durgapur", quality="Limestone", required_mt=75000.0),
        PlantDemand(plant="Burnpur", quality="Coking", required_mt=65000.0),
    ]

    return InputData(vessels=vessels, ports=ports, demands=demands)
''',
    )

    # ------------------------------------------------------------------
    # src/cost_model.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "cost_model.py"),
        '''\
from .domain import Port


def base_ocean_cost_per_mt(quality: str) -> float:
    """Very simple ocean cost approximation per MT, by quality."""
    if quality.lower() == "coking":
        return 1500.0
    if quality.lower() == "limestone":
        return 900.0
    return 1200.0


def cost_per_mt(quality: str, port: Port, plant: str) -> float:
    """
    Total landed cost per MT from vessel (quality) via port to plant.

    For now:
    - base ocean cost depends on coal quality.
    - rail cost is taken from the port's rail_cost_per_mt_to_plant.
    - no demurrage or risk term yet (can be added later).
    """
    ocean = base_ocean_cost_per_mt(quality)
    rail = port.rail_cost_per_mt_to_plant.get(plant, 1200.0)
    return ocean + rail
''',
    )

    # ------------------------------------------------------------------
    # src/mip_optimizer.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "mip_optimizer.py"),
        '''\
from typing import Dict, List, Tuple
from ortools.sat.python import cp_model

from .domain import Vessel, Port, PlantDemand, AssignmentResult
from .cost_model import cost_per_mt


def run_mip_optimizer(
    vessels: List[Vessel],
    ports: Dict[str, Port],
    demands: List[PlantDemand],
) -> List[AssignmentResult]:
    """
    Core OR-Tools CP-SAT model.
    Decides:
        - which port each vessel goes to
        - how many MT from each vessel via that port goes to each plant
    Objective:
        minimize total landed cost.
    This is a simplified but structured model that you can extend later.
    """

    model = cp_model.CpModel()

    vessel_index = list(range(len(vessels)))
    port_names = list(ports.keys())
    plants = sorted({d.plant for d in demands})

    # aggregate demand per (plant, quality)
    demand_dict: Dict[Tuple[str, str], int] = {}
    for d in demands:
        key = (d.plant, d.quality)
        demand_dict[key] = demand_dict.get(key, 0) + int(d.required_mt)

    # ------------------------------------------------------------------
    # VARIABLES
    # ------------------------------------------------------------------

    # assign[i,p] = 1 if vessel i is assigned to port p
    assign = {}
    for i, v in enumerate(vessels):
        for p in v.possible_ports:
            assign[(i, p)] = model.NewBoolVar(f"assign_{i}_{p}")

    # dispatch[i,p,plant] = MT from vessel i via port p to plant
    dispatch = {}
    for i, v in enumerate(vessels):
        for p in v.possible_ports:
            for plant in plants:
                dispatch[(i, p, plant)] = model.NewIntVar(
                    0, int(v.parcel_mt), f"disp_{i}_{p}_{plant}"
                )

    # ------------------------------------------------------------------
    # CONSTRAINTS
    # ------------------------------------------------------------------

    # 1) Each vessel exactly one port
    for i, v in enumerate(vessels):
        model.Add(sum(assign[(i, p)] for p in v.possible_ports) == 1)

    # 2) Dispatch cannot exceed parcel * assign
    for i, v in enumerate(vessels):
        parcel = int(v.parcel_mt)
        for p in v.possible_ports:
            model.Add(
                sum(dispatch[(i, p, plant)] for plant in plants)
                <= parcel * assign[(i, p)]
            )

    # 3) Port capacity (softened by allowing a little slack, here 90%)
    for pname, port in ports.items():
        model.Add(
            sum(
                dispatch[(i, pname, plant)]
                for i, v in enumerate(vessels)
                for plant in plants
                if (i, pname, plant) in dispatch
            )
            <= int(port.max_stock_mt * 0.9)
        )

    # 4) Max vessel calls per port
    for pname, port in ports.items():
        model.Add(
            sum(assign[(i, pname)] for i, v in enumerate(vessels)
                if (i, pname) in assign)
            <= port.max_vessel_calls
        )

    # 5) Plant demand (relaxed coverage, e.g. at least 80% to avoid infeasibility)
    for (plant, quality), req_mt in demand_dict.items():
        relevant = []
        for i, v in enumerate(vessels):
            if v.quality != quality:
                continue
            for p in v.possible_ports:
                relevant.append(dispatch[(i, p, plant)])

        if relevant:
            model.Add(sum(relevant) >= int(0.8 * req_mt))

    # ------------------------------------------------------------------
    # OBJECTIVE: minimize total cost
    # ------------------------------------------------------------------
    objective_terms = []

    for i, v in enumerate(vessels):
        for p in v.possible_ports:
            port = ports[p]
            for plant in plants:
                cost_int = int(round(cost_per_mt(v.quality, port, plant)))
                objective_terms.append(cost_int * dispatch[(i, p, plant)])

    model.Minimize(sum(objective_terms))

    # ------------------------------------------------------------------
    # SOLVE
    # ------------------------------------------------------------------
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 20.0
    solver.parameters.num_search_workers = 8

    status = solver.Solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print("MIP: no feasible solution (status =", status, ")")
        return []

    # ------------------------------------------------------------------
    # Build result list
    # ------------------------------------------------------------------
    results: List[AssignmentResult] = []

    for i, v in enumerate(vessels):
        chosen_port = None
        for p in v.possible_ports:
            if solver.Value(assign[(i, p)]) == 1:
                chosen_port = p
                break

        if chosen_port is None:
            continue

        dispatch_map: Dict[str, float] = {}

        for plant in plants:
            mt = solver.Value(dispatch[(i, chosen_port, plant)])
            if mt > 0:
                dispatch_map[plant] = float(mt)

        per_mt_cost_example = 0.0
        total_mt = sum(dispatch_map.values())
        if total_mt > 0.0:
            # approximate average cost per MT across plants
            plant = list(dispatch_map.keys())[0]
            per_mt_cost_example = cost_per_mt(v.quality, ports[chosen_port], plant)

        total_cost = per_mt_cost_example * total_mt

        results.append(
            AssignmentResult(
                vessel_id=v.vessel_id,
                vessel_name=v.name,
                chosen_port=chosen_port,
                total_parcel_mt=v.parcel_mt,
                dispatch_to_plants=dispatch_map,
                approx_cost_inr=total_cost,
            )
        )

    return results
''',
    )

    # ------------------------------------------------------------------
    # src/greedy_optimizer.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "greedy_optimizer.py"),
        '''\
from typing import Dict, List, Tuple

from .domain import Vessel, Port, PlantDemand, AssignmentResult
from .cost_model import cost_per_mt


def greedy_assign(
    vessels: List[Vessel],
    ports: Dict[str, Port],
    demands: List[PlantDemand],
) -> List[AssignmentResult]:
    """
    Simple deterministic fallback:
    - sorts (plant, quality) demands
    - for each demand, picks cheapest (vessel, port) combination
      that still has remaining capacity.
    This ensures we always have some plan if the MIP fails.
    """

    # Remaining parcel per vessel
    remaining = {v.vessel_id: v.parcel_mt for v in vessels}
    # Remaining capacity per port
    port_remaining = {name: p.max_stock_mt for name, p in ports.items()}

    # build demand list by descending required_mt
    demand_list: List[Tuple[str, str, float]] = [
        (d.plant, d.quality, d.required_mt) for d in demands
    ]
    demand_list.sort(key=lambda x: x[2], reverse=True)

    # result structure
    assign_port_for_vessel: Dict[str, str] = {}
    dispatch_map: Dict[str, Dict[str, float]] = {v.vessel_id: {} for v in vessels}

    # anchor: map vessel_id -> Vessel
    vessel_by_id = {v.vessel_id: v for v in vessels}

    for plant, quality, req in demand_list:
        remaining_req = req

        # for each demand, loop until fulfilled or nothing more
        while remaining_req > 1e-6:
            best_choice = None
            best_cost = None

            for v in vessels:
                if v.quality != quality:
                    continue

                if remaining[v.vessel_id] <= 0:
                    continue

                for p in v.possible_ports:
                    if port_remaining[p] <= 0:
                        continue

                    port = ports[p]
                    c = cost_per_mt(quality, port, plant)
                    if best_cost is None or c < best_cost:
                        best_cost = c
                        best_choice = (v.vessel_id, p)

            if best_choice is None:
                # cannot satisfy more of this demand
                break

            vid, pname = best_choice
            v = vessel_by_id[vid]

            # how much can we ship
            max_ship = min(remaining_req, remaining[vid], port_remaining[pname])
            if max_ship <= 0:
                break

            # fix vessel port if not set yet
            if vid not in assign_port_for_vessel:
                assign_port_for_vessel[vid] = pname
            else:
                # if already linked to a different port, we skip
                if assign_port_for_vessel[vid] != pname:
                    # try next candidate in outer loops
                    remaining_req -= 0  # no change
                    break

            dispatch_map[vid][plant] = dispatch_map[vid].get(plant, 0.0) + max_ship
            remaining[vid] -= max_ship
            port_remaining[pname] -= max_ship
            remaining_req -= max_ship

    # build AssignmentResult list
    results: List[AssignmentResult] = []
    for v in vessels:
        chosen_port = assign_port_for_vessel.get(v.vessel_id, None)
        if chosen_port is None:
            # not used in greedy
            results.append(
                AssignmentResult(
                    vessel_id=v.vessel_id,
                    vessel_name=v.name,
                    chosen_port="",
                    total_parcel_mt=v.parcel_mt,
                    dispatch_to_plants={},
                    approx_cost_inr=0.0,
                )
            )
            continue

        dmap = dispatch_map[v.vessel_id]
        total_mt = sum(dmap.values())
        avg_cost = 0.0
        if total_mt > 0.0:
            # approximate cost with first plant
            first_plant = list(dmap.keys())[0]
            avg_cost = cost_per_mt(v.quality, ports[chosen_port], first_plant)

        results.append(
            AssignmentResult(
                vessel_id=v.vessel_id,
                vessel_name=v.name,
                chosen_port=chosen_port,
                total_parcel_mt=v.parcel_mt,
                dispatch_to_plants=dmap,
                approx_cost_inr=avg_cost * total_mt,
            )
        )

    return results
''',
    )

    # ------------------------------------------------------------------
    # src/monte_carlo_sim.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "monte_carlo_sim.py"),
        '''\
import random
from typing import Dict, List

from .domain import AssignmentResult


def run_monte_carlo(
    results: List[AssignmentResult],
    iterations: int = 500,
    jitter_pct: float = 0.10,
) -> Dict[str, float]:
    """
    Very simple Monte Carlo:
        - base_cost = sum of approx_cost_inr
        - simulate random jitter in total cost
    """

    base_cost = sum(r.approx_cost_inr for r in results)
    if base_cost <= 0:
        return {
            "base_cost": 0.0,
            "mean_cost": 0.0,
            "p95_cost": 0.0,
            "min_cost": 0.0,
            "max_cost": 0.0,
        }

    costs = []
    for _ in range(iterations):
        factor = random.uniform(1.0 - jitter_pct, 1.0 + jitter_pct)
        costs.append(base_cost * factor)

    costs.sort()
    mean_cost = sum(costs) / len(costs)
    p95 = costs[int(0.95 * (len(costs) - 1))]
    return {
        "base_cost": base_cost,
        "mean_cost": mean_cost,
        "p95_cost": p95,
        "min_cost": costs[0],
        "max_cost": costs[-1],
    }
''',
    )

    # ------------------------------------------------------------------
    # src/scenario_engine.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "scenario_engine.py"),
        '''\
from copy import deepcopy
from typing import Callable, Dict

from .domain import InputData


def scenario_base(data: InputData) -> InputData:
    """Base case: no change."""
    return data


def scenario_high_congestion(data: InputData) -> InputData:
    """Reduce port capacities to simulate congestion."""
    clone = deepcopy(data)
    for p in clone.ports.values():
        p.max_stock_mt *= 0.7
        p.max_vessel_calls = max(1, int(p.max_vessel_calls * 0.7))
    return clone


def scenario_low_rakes(data: InputData) -> InputData:
    """
    For now we have no explicit rakes in the model, but we can approximate
    by reducing effective stock capacity per port.
    """
    clone = deepcopy(data)
    for p in clone.ports.values():
        p.max_stock_mt *= 0.5
    return clone


SCENARIOS: Dict[str, Callable[[InputData], InputData]] = {
    "base": scenario_base,
    "high_congestion": scenario_high_congestion,
    "low_rakes": scenario_low_rakes,
}
''',
    )

    # ------------------------------------------------------------------
    # src/explain.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "explain.py"),
        '''\
from typing import Dict, List

from .domain import AssignmentResult


def generate_plan_explanation(
    results: List[AssignmentResult],
    mc_summary: Dict[str, float],
) -> str:
    """
    Build a simple human-readable explanation string.
    """

    lines: List[str] = []
    base_cost = mc_summary.get("base_cost", 0.0)
    mean_cost = mc_summary.get("mean_cost", 0.0)
    p95_cost = mc_summary.get("p95_cost", 0.0)

    lines.append("=== PLAN SUMMARY ===")
    lines.append(f"Base plan cost:      INR {base_cost:,.0f}")
    lines.append(f"Mean simulated cost: INR {mean_cost:,.0f}")
    lines.append(f"95th percentile:     INR {p95_cost:,.0f}")
    lines.append("")
    lines.append("=== PER-VESSEL DECISIONS ===")

    for r in results:
        if not r.dispatch_to_plants:
            lines.append(
                f"- {r.vessel_name} not used effectively (no dispatch)."
            )
            continue

        dispatch_parts = []
        for plant, mt in r.dispatch_to_plants.items():
            dispatch_parts.append(f"{plant} ({mt:.0f} MT)")
        dispatch_str = ", ".join(dispatch_parts)
        lines.append(
            f"- {r.vessel_name} assigned to {r.chosen_port} with parcel {r.total_parcel_mt:.0f} MT, "
            f"dispatched to: {dispatch_str}. Approximate cost: INR {r.approx_cost_inr:,.0f}."
        )

    return "\\n".join(lines)
''',
    )

    # ------------------------------------------------------------------
    # src/orchestrator.py (optional CLI helper)
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE, "orchestrator.py"),
        '''\
"""
Simple CLI orchestrator to run the optimizer from the command line.

Usage example (from project root D:\\SIH):

    python -m src.orchestrator
    python -m src.orchestrator high_congestion
"""

import sys
from typing import List

from .inputs import load_sample_inputs
from .scenario_engine import SCENARIOS
from .mip_optimizer import run_mip_optimizer
from .greedy_optimizer import greedy_assign
from .monte_carlo_sim import run_monte_carlo
from .explain import generate_plan_explanation
from .domain import AssignmentResult


def run_pipeline(scenario_name: str = "base") -> None:
    print(f"Running scenario: {scenario_name}")

    base_inputs = load_sample_inputs()
    scenario_fn = SCENARIOS.get(scenario_name, SCENARIOS["base"])
    inputs = scenario_fn(base_inputs)

    print("Running MIP optimizer...")
    mip_results: List[AssignmentResult] = run_mip_optimizer(
        inputs.vessels, inputs.ports, inputs.demands
    )

    if mip_results:
        results = mip_results
        print("MIP optimizer produced a feasible plan.")
    else:
        print("MIP failed -> falling back to greedy heuristic.")
        results = greedy_assign(inputs.vessels, inputs.ports, inputs.demands)

    print("Running Monte Carlo simulation...")
    mc_summary = run_monte_carlo(results)

    explanation = generate_plan_explanation(results, mc_summary)
    print()
    print(explanation)


if __name__ == "__main__":
    scenario = "base"
    if len(sys.argv) > 1:
        scenario = sys.argv[1]
    run_pipeline(scenario_name=scenario)
''',
    )

    print("\nsrc (Version A with OR-Tools) created successfully.")


if __name__ == "__main__":
    main()
