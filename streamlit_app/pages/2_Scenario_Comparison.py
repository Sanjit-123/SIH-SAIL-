import sys, os
BASE = os.path.dirname(os.path.dirname(__file__))
sys.path.append(BASE)
sys.path.append(os.path.join(BASE, "src"))

import pandas as pd
import streamlit as st

from src.inputs import load_sample_inputs
from src.scenario_engine import SCENARIOS
from src.mip_optimizer import run_mip_optimizer
from src.greedy_optimizer import greedy_assign
from src.monte_carlo_sim import run_monte_carlo


SCENARIOS_LIST = ["base", "high_congestion", "low_rakes"]


def run_once(name: str, iterations: int, jitter_pct: float):
    base_inputs = load_sample_inputs()
    inputs = SCENARIOS[name](base_inputs)

    mip_results = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands, inputs.rakes)

    if mip_results:
        results = mip_results
        solver = "MIP"
    else:
        results = greedy_assign(inputs.vessels, inputs.ports, inputs.demands)
        solver = "Greedy"

    mc_summary = run_monte_carlo(results, iterations, jitter_pct)
    return solver, mc_summary


def main():
    st.title("🔀 Scenario Comparison")

    jitter_pct = st.slider("Monte Carlo jitter (%)", 5, 30, 10, 5)
    iterations = st.slider("Monte Carlo iterations", 100, 2000, 500, 100)

    if st.button("Run Comparison"):

        rows = []
        for name in SCENARIOS_LIST:
            with st.spinner(f"Running: {name}"):
                solver, summary = run_once(name, iterations, jitter_pct)

            rows.append({
                "Scenario": name,
                "Base Cost": summary.get("base_cost", 0),
                "Mean Cost": summary.get("mean_cost", 0),
                "P95": summary.get("p95_cost", 0),
                "Solver": solver
            })

        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True)
        st.bar_chart(df.set_index("Scenario")[["Base Cost", "Mean Cost", "P95"]])
    else:
        st.info("Click Run Comparison.")


if __name__ == "__main__":
    main()
