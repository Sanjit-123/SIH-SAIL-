from dataclasses import dataclass
from typing import Dict, List


@dataclass
class Vessel:
    vessel_id: str
    name: str
    quality: str
    parcel_mt: float
    possible_ports: List[str]


@dataclass
class Port:
    name: str
    max_stock_mt: float
    max_vessel_calls: int
    rail_cost_per_mt_to_plant: Dict[str, float]


@dataclass
class PlantDemand:
    plant: str
    quality: str
    required_mt: float


@dataclass
class InputData:
    vessels: List[Vessel]
    ports: Dict[str, Port]
    demands: List[PlantDemand]


@dataclass
class AssignmentResult:
    vessel_id: str
    vessel_name: str
    chosen_port: str
    total_parcel_mt: float
    dispatch_to_plants: Dict[str, float]
    approx_cost_inr: float
