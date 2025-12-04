
from typing import Dict, List
from pydantic import BaseModel, Field


class OptimizeRequest(BaseModel):
    scenario: str = "base"
    iterations: int = Field(500, ge=10, le=5000)
    jitter_pct: float = Field(0.10, ge=0.0, le=0.5)


class AllocationResult(BaseModel):
    vessel_id: str
    vessel_name: str
    chosen_port: str
    total_parcel_mt: float
    dispatch_to_plants: Dict[str, float]
    approx_cost_inr: float


class TimelineEvent(BaseModel):
    entity_type: str
    entity_id: str
    stage: str
    order: int
    ts_offset_hours: float
    progress_pct: int


class StatusSummary(BaseModel):
    vessel_status: str
    port_status: str
    rake_status: str
    plant_status: str


class OptimizeResponse(BaseModel):
    scenario: str
    base_cost: float
    mean_cost: float
    p95_cost: float
    min_cost: float
    max_cost: float
    allocations: List[AllocationResult]
    status_summary: StatusSummary
    timeline: List[TimelineEvent]
