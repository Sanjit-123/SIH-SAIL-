"""
Streamlit dashboard for SIH Port→Plant Optimizer.

Run with:
    streamlit run app.py
from the project root (D:\\SIH).
"""

import pandas as pd
import streamlit as st

from src.inputs import load_sample_inputs
from src.scenario_engine import SCENARIOS
from src.mip_optimizer import run_mip_optimizer
from src.greedy_optimizer import greedy_assign
from src.monte_carlo_sim import run_monte_carlo
from src.explain import generate_plan_explanation
from src.orchestrator import save_allocations_csv, save_summary_csv
from src.domain import AssignmentResult


def build_allocations_df(results: list[AssignmentResult]) -> pd.DataFrame:
    rows = []
    for r in results:
        if r.dispatch_to_plants:
            for plant, mt in r.dispatch_to_plants.items():
                rows.append(
                    {
                        "Vessel ID": r.vessel_id,
                        "Vessel Name": r.vessel_name,
                        "Port": r.chosen_port,
                        "Plant": plant,
                        "MT Dispatched": mt,
                        "Approx Cost (INR)": r.approx_cost_inr,
                    }
                )
        else:
            rows.append(
                {
                    "Vessel ID": r.vessel_id,
                    "Vessel Name": r.vessel_name,
                    "Port": r.chosen_port,
                    "Plant": "",
                    "MT Dispatched": 0,
                    "Approx Cost (INR)": r.approx_cost_inr,
                }
            )
    if not rows:
        return pd.DataFrame(
            columns=[
                "Vessel ID",
                "Vessel Name",
                "Port",
                "Plant",
                "MT Dispatched",
                "Approx Cost (INR)",
            ]
        )
    return pd.DataFrame(rows)


def run_backend(scenario_name: str):
    """Run one scenario end-to-end and return (results, mc_summary)."""
    base_inputs = load_sample_inputs()
    scenario_fn = SCENARIOS.get(scenario_name, SCENARIOS["base"])
    inputs = scenario_fn(base_inputs)

    mip_results = run_mip_optimizer(
        inputs.vessels,
        inputs.ports,
        inputs.demands,
        inputs.rakes,
    )

    if mip_results:
        results = mip_results
        mip_used = True
    else:
        results = greedy_assign(inputs.vessels, inputs.ports, inputs.demands)
        mip_used = False

    mc_summary = run_monte_carlo(results)

    # Save CSVs (optional but useful)
    alloc_path = save_allocations_csv(results, scenario_name)
    summary_path = save_summary_csv(mc_summary, scenario_name)

    return results, mc_summary, mip_used, alloc_path, summary_path


def main():
    st.set_page_config(
        page_title="SIH Logistics Optimizer",
        layout="wide",
    )

    st.title("🚢 SIH Port → Plant Logistics Optimizer")
    st.caption("MIP + Scenario Engine + Risk Analysis")

    # Sidebar controls
    st.sidebar.header("Scenario Controls")

    scenario = st.sidebar.selectbox(
        "Select Scenario",
        options=["base", "high_congestion", "low_rakes"],
        index=0,
        format_func=lambda x: {
            "base": "Base Case",
            "high_congestion": "High Congestion",
            "low_rakes": "Low Rakes",
        }.get(x, x),
    )

    jitter_pct = st.sidebar.slider(
        "Monte Carlo jitter (%)",
        min_value=5,
        max_value=30,
        value=10,
        step=5,
    )

    iterations = st.sidebar.slider(
        "Monte Carlo iterations",
        min_value=100,
        max_value=2000,
        value=500,
        step=100,
    )

    st.sidebar.markdown("---")
    run_button = st.sidebar.button("Run Optimization")

    if not run_button:
        st.info("👈 Select a scenario and click **Run Optimization** to start.")
        return

    # Run backend
    with st.spinner(f"Running optimizer for scenario: {scenario} ..."):
        results, mc_summary, mip_used, alloc_path, summary_path = run_backend(scenario)
        # Re-run Monte Carlo with UI parameters
        mc_summary = run_monte_carlo(results, iterations=iterations, jitter_pct=jitter_pct)

    # Layout
    col1, col2, col3 = st.columns(3)

    base_cost = mc_summary.get("base_cost", 0.0)
    mean_cost = mc_summary.get("mean_cost", 0.0)
    p95_cost = mc_summary.get("p95_cost", 0.0)

    col1.metric("Base Plan Cost (INR)", f"{base_cost:,.0f}")
    col2.metric("Mean Simulated Cost (INR)", f"{mean_cost:,.0f}")
    col3.metric("95th Percentile Cost (INR)", f"{p95_cost:,.0f}")

    st.markdown("---")

    if mip_used:
        st.success("MIP solver used ✅ (soft constraints with slack penalties).")
    else:
        st.warning("Greedy fallback used ⚠️ (MIP did not return a solution).")

    st.subheader("Allocation Plan (Vessel → Port → Plant)")

    df_alloc = build_allocations_df(results)
    st.dataframe(df_alloc, use_container_width=True)

    st.markdown(
        f"📁 CSV saved: `{alloc_path}`  \n"
        f"📁 Summary CSV: `{summary_path}`"
    )

    st.markdown("---")
    st.subheader("Plan Explanation")

    explanation_text = generate_plan_explanation(results, mc_summary)
    st.text(explanation_text)


if __name__ == "__main__":
    main()
