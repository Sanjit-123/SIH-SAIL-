# backend/api/schemas.py
from __future__ import annotations

from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field


# ---------- REQUEST MODELS ----------


class OptimizeRequest(BaseModel):
    """
    Request body for running an optimization.
    """

    scenario: Literal["base", "high_congestion", "low_rakes"] = Field(
        "base",
        description="Scenario to run: base / high_congestion / low_rakes",
    )
    jitter_pct: int = Field(
        10,
        ge=0,
        le=50,
        description="Monte Carlo jitter around base cost in percent.",
    )
    iterations: int = Field(
        500,
        ge=1,
        le=10000,
        description="Number of Monte Carlo simulations.",
    )


# ---------- RESPONSE MODELS ----------


class VesselAllocation(BaseModel):
    vessel_id: str
    vessel_name: str
    chosen_port: str
    total_parcel_mt: float
    dispatch_to_plants: Dict[str, float]
    approx_cost_inr: float


class MonteCarloSummary(BaseModel):
    base_cost: float = 0.0
    mean_cost: float = 0.0
    p95_cost: float = 0.0
    min_cost: float = 0.0
    max_cost: float = 0.0


class OptimizeResponse(BaseModel):
    scenario: str
    solver: Literal["MIP", "Greedy"]
    jitter_pct: int
    iterations: int
    allocations: List[VesselAllocation]
    mc_summary: MonteCarloSummary
    explanation: str
