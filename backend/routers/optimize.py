from fastapi import APIRouter
from typing import Optional

from backend.core.domain import OptimizationRequest, PlanResult
from backend.core.sample_data import get_sample_request
from backend.core.solver import solve_optimization
from backend.core.tracking import save_plan


router = APIRouter(prefix="/optimize", tags=["optimize"])


@router.get("/sample", response_model=OptimizationRequest)
def get_sample() -> OptimizationRequest:
    """Return a sample optimization request payload for the frontend."""
    return get_sample_request()


@router.post("/plan", response_model=PlanResult)
def run_plan(req: Optional[OptimizationRequest] = None) -> PlanResult:
    """Run optimization for the provided request.

    If no body is sent, uses a sample scenario.
    """
    if req is None:
        req = get_sample_request()

    plan = solve_optimization(req)
    save_plan(plan)
    return plan
