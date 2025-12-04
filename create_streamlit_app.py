import os

BASE = "streamlit_app"
PAGES = os.path.join(BASE, "pages")


def write(path: str, content: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print("Created:", path)


# ===========================================================
# MAIN APP
# ===========================================================
APP_PY = """
import streamlit as st

st.set_page_config(page_title="SIH Logistics Optimizer", layout="wide")

st.title("🚢 SIH Port → Plant Logistics Optimizer")

st.markdown(\"""
Welcome to the SIH Analytics Dashboard.

Select a page using the left sidebar:
- Optimization Engine
- Scenario Comparison
- Monte Carlo Risk
- Port Load Heatmap
- Allocation Viewer
\""")
"""


# ===========================================================
# OPTIMIZATION PAGE
# ===========================================================
PAGE1 = """
import streamlit as st
import pandas as pd

from src.inputs import load_sample_inputs
from src.scenario_engine import SCENARIOS
from src.mip_optimizer import run_mip_optimizer
from src.greedy_optimizer import greedy_assign
from src.monte_carlo_sim import run_monte_carlo
from src.orchestrator import save_allocations_csv, save_summary_csv
from src.explain import generate_plan_explanation
from src.domain import AssignmentResult


st.title("📊 Optimization Engine")

scenario = st.selectbox("Select Scenario", ["base", "high_congestion", "low_rakes"])

col1, col2 = st.columns(2)
jitter_pct = col1.slider("Monte Carlo Jitter (%)", 5, 30, 10, 5)
iterations = col2.slider("Monte Carlo Iterations", 100, 2000, 500, 100)


def build_df(results):
    rows = []
    for r in results:
        if r.dispatch_to_plants:
            for p, mt in r.dispatch_to_plants.items():
                rows.append({
                    "Vessel": r.vessel_name,
                    "Port": r.chosen_port,
                    "Plant": p,
                    "MT": mt,
                    "Cost": r.approx_cost_inr
                })
        else:
            rows.append({
                "Vessel": r.vessel_name,
                "Port": r.chosen_port,
                "Plant": "-",
                "MT": 0,
                "Cost": r.approx_cost_inr
            })
    return pd.DataFrame(rows)


if st.button("Run Optimization"):
    with st.spinner("Running backend optimizer..."):
        base_inputs = load_sample_inputs()
        inputs = SCENARIOS[scenario](base_inputs)

        # Try MIP
        mip = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands, inputs.rakes)

        if mip:
            results = mip
            solver = "MIP Solver"
        else:
            results = greedy_assign(inputs.vessels, inputs.ports, inputs.demands)
            solver = "Greedy Fallback"

        mc = run_monte_carlo(results, iterations, jitter_pct)
        df_alloc = build_df(results)

    st.success(f"Solver used: {solver}")

    st.dataframe(df_alloc, use_container_width=True)

    st.metric("Base Cost", f"{mc.get('base_cost',0):,}")
    st.metric("Mean Cost", f"{mc.get('mean_cost',0):,}")
    st.metric("P95 Cost", f"{mc.get('p95_cost',0):,}")

else:
    st.info("Click Run Optimization to begin.")
"""


# ===========================================================
# SCENARIO COMPARISON
# ===========================================================
PAGE2 = """
import streamlit as st
import pandas as pd

from src.inputs import load_sample_inputs
from src.scenario_engine import SCENARIOS
from src.mip_optimizer import run_mip_optimizer
from src.greedy_optimizer import greedy_assign
from src.monte_carlo_sim import run_monte_carlo

st.title("🔀 Scenario Comparison")

scenarios = ["base", "high_congestion", "low_rakes"]
jit = st.slider("Jitter (%)", 5, 30, 10)
iters = st.slider("Iterations", 100, 2000, 500)

def run(sc):
    base = load_sample_inputs()
    inp = SCENARIOS[sc](base)

    mip = run_mip_optimizer(inp.vessels, inp.ports, inp.demands, inp.rakes)
    if mip:
        res = mip
        sol = "MIP"
    else:
        res = greedy_assign(inp.vessels, inp.ports, inp.demands)
        sol = "Greedy"
    mc = run_monte_carlo(res, iters, jit)
    return sol, mc

if st.button("Compare"):
    rows = []
    for s in scenarios:
        sol, mc = run(s)
        rows.append({
            "Scenario": s,
            "Base": mc.get("base_cost", 0),
            "Mean": mc.get("mean_cost", 0),
            "P95": mc.get("p95_cost", 0),
            "Solver": sol
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True)
    st.bar_chart(df.set_index("Scenario")[["Base", "Mean", "P95"]])
else:
    st.info("Press Compare to run all scenarios.")
"""


# ===========================================================
# MONTE CARLO RISK PAGE
# ===========================================================
PAGE3 = """
import streamlit as st
import pandas as pd
import random

from src.inputs import load_sample_inputs
from src.scenario_engine import SCENARIOS
from src.mip_optimizer import run_mip_optimizer
from src.greedy_optimizer import greedy_assign

st.title("📉 Monte Carlo Risk")

scenario = st.selectbox("Scenario", ["base","high_congestion","low_rakes"])
jitter = st.slider("Jitter (%)", 5, 30, 10) / 100
runs = st.slider("Simulations", 200, 3000, 1000)

if st.button("Run Simulation"):
    base_inputs = load_sample_inputs()
    inputs = SCENARIOS[scenario](base_inputs)

    mip = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands, inputs.rakes)
    if mip:
        results = mip
    else:
        results = greedy_assign(inputs.vessels, inputs.ports, inputs.demands)

    base_cost = sum(r.approx_cost_inr for r in results)
    dist = [base_cost * random.uniform(1 - jitter, 1 + jitter) for _ in range(runs)]

    df = pd.DataFrame({"Cost": dist})
    st.bar_chart(df["Cost"])
    st.write(df.describe())
else:
    st.info("Click Run Simulation to start.")
"""


# ===========================================================
# PORT HEATMAP PAGE
# ===========================================================
PAGE4 = """
import streamlit as st
import pandas as pd

from src.inputs import load_sample_inputs
from src.scenario_engine import SCENARIOS
from src.mip_optimizer import run_mip_optimizer
from src.greedy_optimizer import greedy_assign

st.title("🗺 Port Load Heatmap")

scenario = st.selectbox("Scenario", ["base","high_congestion","low_rakes"])

if st.button("Compute"):
    base_inputs = load_sample_inputs()
    inputs = SCENARIOS[scenario](base_inputs)

    mip = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands, inputs.rakes)
    if mip:
        results = mip
    else:
        results = greedy_assign(inputs.vessels, inputs.ports, inputs.demands)

    loads = {}
    for r in results:
        mt = sum(r.dispatch_to_plants.values()) if r.dispatch_to_plants else 0
        loads[r.chosen_port] = loads.get(r.chosen_port, 0) + mt

    df = pd.DataFrame([{"Port": p, "Total MT": mt} for p, mt in loads.items()])
    st.dataframe(df, use_container_width=True)
    st.bar_chart(df.set_index("Port")["Total MT"])
else:
    st.info("Click Compute to view port heatmap.")
"""


# ===========================================================
# ALLOCATION VIEWER
# ===========================================================
PAGE5 = """
import streamlit as st
import pandas as pd
import io

from src.inputs import load_sample_inputs
from src.scenario_engine import SCENARIOS
from src.mip_optimizer import run_mip_optimizer
from src.greedy_optimizer import greedy_assign

st.title("📄 Allocation Viewer")

scenario = st.selectbox("Scenario", ["base","high_congestion","low_rakes"])

if st.button("Load"):
    base_inputs = load_sample_inputs()
    inputs = SCENARIOS[scenario](base_inputs)

    mip = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands, inputs.rakes)
    if mip:
        results = mip
    else:
        results = greedy_assign(inputs.vessels, inputs.ports, inputs.demands)

    rows = []
    for r in results:
        for p, mt in (r.dispatch_to_plants or {}).items():
            rows.append({
                "Vessel": r.vessel_name,
                "Port": r.chosen_port,
                "Plant": p,
                "MT": mt,
                "Cost": r.approx_cost_inr
            })
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True)

    buf = io.StringIO()
    df.to_csv(buf, index=False)

    st.download_button("Download CSV", buf.getvalue(),
                       file_name=f"allocations_{scenario}.csv",
                       mime="text/csv")
"""


# ===========================================================
# WRITE FILES
# ===========================================================
def main():
    write(os.path.join(BASE, "app.py"), APP_PY)
    write(os.path.join(PAGES, "1_Optimization.py"), PAGE1)
    write(os.path.join(PAGES, "2_Scenario_Comparison.py"), PAGE2)
    write(os.path.join(PAGES, "3_Monte_Carlo_Risk.py"), PAGE3)
    write(os.path.join(PAGES, "4_Port_Heatmap.py"), PAGE4)
    write(os.path.join(PAGES, "5_Allocation_View.py"), PAGE5)

    print("\n✅ Streamlit app files created successfully!")


if __name__ == "__main__":
    main()
