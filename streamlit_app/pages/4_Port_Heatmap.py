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


def compute_port_loads(results):
    loads = {}
    for r in results:
        mt = sum(r.dispatch_to_plants.values()) if r.dispatch_to_plants else 0
        loads[r.chosen_port] = loads.get(r.chosen_port, 0) + mt
    return pd.DataFrame([{"Port": p, "MT": mt} for p, mt in loads.items()])


st.title("🗺 Port Heatmap")

scenario = st.selectbox("Scenario", ["base", "high_congestion", "low_rakes"])

if st.button("Compute"):
    base_inputs = load_sample_inputs()
    scenefn = SCENARIOS[scenario]
    inputs = scenefn(base_inputs)

    mip = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands, inputs.rakes)
    results = mip if mip else greedy_assign(inputs.vessels, inputs.ports, inputs.demands)

    df = compute_port_loads(results)
    st.dataframe(df, use_container_width=True)

    st.bar_chart(df.set_index("Port")["MT"])
else:
    st.info("Click Compute")
