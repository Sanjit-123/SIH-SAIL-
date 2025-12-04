from fastapi import APIRouter, HTTPException

from backend.core.domain import PlanResult
from backend.core.tracking import get_plan


router = APIRouter(prefix="/status", tags=["status"])


@router.get("/{plan_id}", response_model=PlanResult)
def get_status(plan_id: str) -> PlanResult:
    """Return stored plan result by ID (simulates delivery status tracking)."""
    plan = get_plan(plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan
