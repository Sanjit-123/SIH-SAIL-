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