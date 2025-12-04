from fastapi import APIRouter
from backend.api.optimize import router as optimize_router

router = APIRouter()
router.include_router(optimize_router, prefix="/optimize")
