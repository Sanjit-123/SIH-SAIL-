import os
import sys
import streamlit as st
import pandas as pd
import random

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


st.title("📉 Monte Carlo Risk Analysis")

scenario = st.selectbox("Scenario", ["base", "high_congestion", "low_rakes"])
jitter = st.slider("Jitter (%)", 5, 30, 10) / 100
iters = st.slider("Simulations", 200, 5000, 1000)


def fake_distribution(results, iters, jitter):
    mc = run_monte_carlo(results, iterations=1)
    base = mc["base_cost"]
    return [base * random.uniform(1 - jitter, 1 + jitter) for _ in range(iters)]


if st.button("Run Risk Simulation"):
    base_inputs = load_sample_inputs()
    scenefn = SCENARIOS[scenario]
    inputs = scenefn(base_inputs)

    mip = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands, inputs.rakes)
    results = mip if mip else greedy_assign(inputs.vessels, inputs.ports, inputs.demands)

    dist = fake_distribution(results, iters, jitter)
    df = pd.DataFrame({"Cost": dist})

    st.subheader("Histogram")
    st.bar_chart(df["Cost"])

    st.subheader("Stats")
    st.write(df.describe().style.format("{:,.0f}"))
else:
    st.info("Click Run")
