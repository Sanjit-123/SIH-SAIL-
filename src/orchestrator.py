"""
Simple CLI orchestrator to run the optimizer from the command line.

Usage example (from project root D:\SIH):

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
