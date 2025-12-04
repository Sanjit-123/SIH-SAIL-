from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routers import optimize, status


app = FastAPI(
    title="SIH Logistics Optimizer API",
    description=(
        "Backend for vessel-port-plant optimization. "
        "Ports: Haldia, SMPK, Paradip, Visakhapatnam. "
        "Each vessel carries one grade, 4000 tons per rake."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(optimize.router)
app.include_router(status.router)


@app.get("/")
def root():
    return {
        "message": "SIH Logistics Optimizer API is running.",
        "endpoints": [
            "/optimize/sample",
            "/optimize/plan",
            "/status/{plan_id}",
        ],
    }
