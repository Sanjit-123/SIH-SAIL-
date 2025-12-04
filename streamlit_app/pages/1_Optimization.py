import os
import sys
import streamlit as st
import pandas as pd

# ---------- FIX IMPORT PATH ----------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "src")
for p in [ROOT, SRC]:
    if p not in sys.path:
        sys.path.insert(0, p)
# -------------------------------------

from src.inputs import load_sample_inputs
from src.scenario_engine import SCENARIOS
from src.mip_optimizer import run_mip_optimizer
from src.greedy_optimizer import greedy_assign
from src.monte_carlo_sim import run_monte_carlo


st.title("🔀 Scenario Comparison")


def run_once(name, iters, jitter):
    base_inputs = load_sample_inputs()
    scenefn = SCENARIOS[name]
    inputs = scenefn(base_inputs)

    mip = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands, inputs.rakes)
    results = mip if mip else greedy_assign(inputs.vessels, inputs.ports, inputs.demands)
    solver = "MIP" if mip else "Greedy"

    mc = run_monte_carlo(results, iterations=iters, jitter_pct=jitter)

    return mc, solver


jitter = st.slider("Jitter (%)", 5, 30, 10)
iters = st.slider("Iterations", 100, 2000, 500)

if st.button("Run All Scenarios"):
    rows = []
    for s in ["base", "high_congestion", "low_rakes"]:
        with st.spinner(f"Running {s}..."):
            mc, solver = run_once(s, iters, jitter)
        rows.append({
            "Scenario": s,
            "Base": mc["base_cost"],
            "Mean": mc["mean_cost"],
            "P95": mc["p95_cost"],
            "Solver": solver,
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True)

    st.bar_chart(df.set_index("Scenario")[["Base", "Mean", "P95"]])
else:
    st.info("Click Run")
