import os
import sys
import streamlit as st

# ---------- FIX IMPORT PATH ----------
BASE = os.path.dirname(__file__)
ROOT = os.path.abspath(os.path.join(BASE, ".."))
SRC = os.path.join(ROOT, "src")

for p in [BASE, ROOT, SRC]:
    if p not in sys.path:
        sys.path.insert(0, p)
# -------------------------------------

st.set_page_config(
    page_title="SIH Logistics Optimizer",
    layout="wide",
)

st.title("🚢 SIH Port → Plant Logistics Optimizer")

st.markdown("""
This is the multi-page analytics dashboard for your **AI + OR logistics optimizer**.

Use the left sidebar to navigate:
- **Optimization** → run scenarios and view allocations  
- **Scenario Comparison** → compare Base vs High Congestion vs Low Rakes  
- **Monte Carlo Risk** → cost distribution & uncertainty  
- **Port Heatmap** → visualize port loads  
- **Allocation View** → export tables to CSV
""")
