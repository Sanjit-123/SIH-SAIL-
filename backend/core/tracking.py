from typing import Dict
from .domain import PlanResult


# Simple in-memory store for plans. In production you would use a DB.
PLAN_STORE: Dict[str, PlanResult] = {}


def save_plan(plan: PlanResult) -> None:
    PLAN_STORE[plan.plan_id] = plan


def get_plan(plan_id: str) -> PlanResult | None:
    return PLAN_STORE.get(plan_id)
