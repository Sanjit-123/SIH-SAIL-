import os
import sys
import streamlit as st
import pandas as pd
import io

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


def build_alloc_df(results):
    rows = []
    for r in results:
        if r.dispatch_to_plants:
            for plant, mt in r.dispatch_to_plants.items():
                rows.append({"Vessel": r.vessel_name, "Port": r.chosen_port, "Plant": plant, "MT": mt})
    return pd.DataFrame(rows)


st.title("📄 Allocation Viewer / Exporter")

scenario = st.selectbox("Scenario", ["base", "high_congestion", "low_rakes"])

if st.button("Load"):
    base_inputs = load_sample_inputs()
    scenefn = SCENARIOS[scenario]
    inputs = scenefn(base_inputs)

    mip = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands, inputs.rakes)
    results = mip if mip else greedy_assign(inputs.vessels, inputs.ports, inputs.demands)

    df = build_alloc_df(results)
    st.dataframe(df, use_container_width=True)

    csv = io.StringIO()
    df.to_csv(csv, index=False)

    st.download_button(
        "Download CSV",
        csv.getvalue(),
        file_name=f"allocations_{scenario}.csv",
        mime="text/csv"
    )
else:
    st.info("Click Load")
