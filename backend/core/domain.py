from typing import Dict, List, Optional
from pydantic import BaseModel


# We define 7 coal grades as simple strings
GRADES: List[str] = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]


class Port(BaseModel):
    name: str
    code: str
    state: str
    handling_cost_per_ton: float
    rail_cost_to_plant: Dict[str, float]  # plant_code -> cost per ton
    max_daily_throughput_tons: float


class Plant(BaseModel):
    name: str
    code: str
    state: str
    demand_by_grade: Dict[str, float]  # grade -> demand in tons


class Vessel(BaseModel):
    id: str
    name: str
    grade: str
    parcel_tons: float
    eta_day: int = 0
    allowed_ports: List[str]


class OptimizationRequest(BaseModel):
    vessels: List[Vessel]
    ports: List[Port]
    plants: List[Plant]
    rake_capacity_tons: float = 4000.0


class VesselAssignment(BaseModel):
    vessel_id: str
    vessel_name: str
    chosen_port: str
    grade: str
    parcel_tons: float
    plant_dispatch_tons: Dict[str, float]
    approx_cost_inr: float


class PlanResult(BaseModel):
    plan_id: str
    total_cost_inr: float
    rake_capacity_tons: float
    assignments: List[VesselAssignment]
    note: Optional[str] = None
