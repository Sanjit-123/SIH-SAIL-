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