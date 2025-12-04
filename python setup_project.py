import os

BASE = "src"

FILES = {
    "inputs.py": """
from dataclasses import dataclass
from typing import Dict, List, Optional
from src.domain import Vessel, Port, PlantDemand
from src.data_loader import load_vessels, load_ports, load_plant_demands

@dataclass
class CoalType:
    name: str

@dataclass
class Plant:
    name: str
    allowed_qualities: List[str]
    min_blend_ratio: Optional[Dict[str, float]] = None
    max_blend_ratio: Optional[Dict[str, float]] = None

@dataclass
class RakeAvailability:
    port: str
    quality: str
    available_rakes: int
    rake_capacity_mt: float

@dataclass
class CostParameters:
    delay_cost_per_tonne_hour: float
    empty_rake_factor: float

@dataclass
class OptimizerInputs:
    vessels: List[Vessel]
    ports: Dict[str, Port]
    demands: List[PlantDemand]
    plants: List[Plant]
    rakes: List[RakeAvailability]
    cost_params: CostParameters

def load_sample_inputs() -> OptimizerInputs:
    vessels = load_vessels()
    ports = load_ports()
    demands = load_plant_demands()

    plants = []
    plant_names = sorted({d.plant for d in demands})
    for name in plant_names:
        qual = [d.quality for d in demands if d.plant == name]
        plants.append(Plant(name=name, allowed_qualities=list(set(qual))))

    rakes = [
        RakeAvailability(
            port=pname,
            quality="PremiumCoking",
            available_rakes=10,
            rake_capacity_mt=3500,
        )
        for pname in ports.keys()
    ]

    cost_params = CostParameters(
        delay_cost_per_tonne_hour=2.5,
        empty_rake_factor=1.1,
    )

    return OptimizerInputs(
        vessels=vessels,
        ports=ports,
        demands=demands,
        plants=plants,
        rakes=rakes,
        cost_params=cost_params,
    )
""",

    "ml_stub.py": """
from typing import Dict
from src.domain import Vessel, Port

def predict_eta_quantiles(vessel: Vessel, port: Port) -> Dict[str, float]:
    base = 72.0
    jitter = port.delay_factor * (vessel.parcel_mt / 70000.0)
    return {
        "q10": base - jitter,
        "q50": base,
        "q90": base + jitter,
    }

def predict_rake_quantiles(port: Port, quality: str):
    return {"q10": 5, "q50": 10, "q90": 15}
""",

    "tcl_builder.py": """
from typing import Dict
from src.cost_model import cost_per_mt
from src.domain import Vessel, Port

def compute_tlc(vessel: Vessel, port: Port) -> float:
    return cost_per_mt(vessel.quality, port)

def build_tlc_matrix(vessels, ports):
    matrix = {}
    for v in vessels:
        for pname, port in ports.items():
            matrix[(v.vessel_id, pname)] = compute_tlc(v, port)
    return matrix
""",

    "optimizer_core.py": """
"""
    ,

    "marginal_probes.py": """
def run_marginal_probe():
    print("Marginal probe placeholder")
""",

    "monte_carlo_sim.py": """
import random

def run_simulation(plan, iterations=1000):
    results = []
    for _ in range(iterations):
        results.append(random.uniform(0.9, 1.1))
    return results
""",

    "explain.py": """
def generate_explanation(result):
    return f"Assigned {result.vessel_name} to {result.chosen_port} due to lowest TLC."
""",

    "orchestrator.py": """
from src.inputs import load_sample_inputs
from src.mip_optimizer import run_mip_optimizer
from src.explain import generate_explanation

def run_full_pipeline():
    inputs = load_sample_inputs()
    results = run_mip_optimizer(inputs.vessels, inputs.ports, inputs.demands)

    for r in results:
        print(generate_explanation(r))

if __name__ == "__main__":
    run_full_pipeline()
"""
}

def main():
    # Create folders
    os.makedirs("src", exist_ok=True)
    os.makedirs("results", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    # Write files
    for filename, content in FILES.items():
        path = os.path.join(BASE, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.strip())
        print(f"Created: {path}")

    print("\nAll modules created successfully!")

if __name__ == "__main__":
    main()
