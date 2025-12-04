
from dataclasses import dataclass
from typing import Dict

@dataclass
class InternalAssignment:
    vessel_id: str
    vessel_name: str
    chosen_port: str
    total_parcel_mt: float
    dispatch_to_plants: Dict[str, float]
    approx_cost_inr: float
