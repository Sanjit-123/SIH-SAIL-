import os
from textwrap import dedent


BASE_BACKEND = "backend"


def write(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(dedent(content).lstrip())
    print(f"Created: {path}")


def main() -> None:
    # ------------------------------------------------------------------
    # 1) backend/__init__.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "__init__.py"),
        """
        # Backend package marker
        """
    )

    # ------------------------------------------------------------------
    # 2) backend/core/__init__.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "core", "__init__.py"),
        """
        # Core backend logic (domain models, solver, sample data, tracking)
        """
    )

    # ------------------------------------------------------------------
    # 3) backend/routers/__init__.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "routers", "__init__.py"),
        """
        # API routers (optimize, status)
        """
    )

    # ------------------------------------------------------------------
    # 4) backend/core/domain.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "core", "domain.py"),
        """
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
        """
    )

    # ------------------------------------------------------------------
    # 5) backend/core/sample_data.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "core", "sample_data.py"),
        """
        from typing import List
        from .domain import Port, Plant, Vessel, OptimizationRequest, GRADES


        def get_sample_ports() -> List[Port]:
            # Simple mock numbers. You can tune these later to reflect reality.
            return [
                Port(
                    name="Haldia Port",
                    code="HALDIA",
                    state="West Bengal",
                    handling_cost_per_ton=180.0,
                    rail_cost_to_plant={
                        "BSP": 900.0,    # Bokaro
                        "RSP": 950.0,    # Rourkela
                        "DSP": 800.0,    # Durgapur
                        "ISP": 850.0,    # Burnpur
                    },
                    max_daily_throughput_tons=120_000.0,
                ),
                Port(
                    name="Syama Prasad Mookerjee Port",
                    code="SMPK",
                    state="West Bengal",
                    handling_cost_per_ton=170.0,
                    rail_cost_to_plant={
                        "BSP": 920.0,
                        "RSP": 970.0,
                        "DSP": 780.0,
                        "ISP": 820.0,
                    },
                    max_daily_throughput_tons=110_000.0,
                ),
                Port(
                    name="Paradip Port",
                    code="PARADIP",
                    state="Odisha",
                    handling_cost_per_ton=160.0,
                    rail_cost_to_plant={
                        "BSP": 880.0,
                        "RSP": 890.0,
                        "DSP": 950.0,
                        "ISP": 960.0,
                    },
                    max_daily_throughput_tons=130_000.0,
                ),
                Port(
                    name="Visakhapatnam Port",
                    code="VIZAG",
                    state="Andhra Pradesh",
                    handling_cost_per_ton=165.0,
                    rail_cost_to_plant={
                        "BSP": 950.0,
                        "RSP": 870.0,
                        "DSP": 990.0,
                        "ISP": 1000.0,
                    },
                    max_daily_throughput_tons=125_000.0,
                ),
            ]


        def get_sample_plants() -> List[Plant]:
            # 4 typical plants with demand split across 7 grades.
            # Values are just for demo and can be changed later.
            return [
                Plant(
                    name="Bokaro Steel Plant",
                    code="BSP",
                    state="Jharkhand",
                    demand_by_grade={
                        "G1": 40_000,
                        "G2": 30_000,
                        "G3": 20_000,
                        "G4": 15_000,
                        "G5": 10_000,
                        "G6": 8_000,
                        "G7": 5_000,
                    },
                ),
                Plant(
                    name="Rourkela Steel Plant",
                    code="RSP",
                    state="Odisha",
                    demand_by_grade={
                        "G1": 35_000,
                        "G2": 25_000,
                        "G3": 18_000,
                        "G4": 12_000,
                        "G5": 9_000,
                        "G6": 6_000,
                        "G7": 4_000,
                    },
                ),
                Plant(
                    name="Durgapur Steel Plant",
                    code="DSP",
                    state="West Bengal",
                    demand_by_grade={
                        "G1": 25_000,
                        "G2": 22_000,
                        "G3": 15_000,
                        "G4": 10_000,
                        "G5": 7_000,
                        "G6": 5_000,
                        "G7": 3_000,
                    },
                ),
                Plant(
                    name="IISCO Steel Plant, Burnpur",
                    code="ISP",
                    state="West Bengal",
                    demand_by_grade={
                        "G1": 20_000,
                        "G2": 18_000,
                        "G3": 13_000,
                        "G4": 9_000,
                        "G5": 6_000,
                        "G6": 4_000,
                        "G7": 2_000,
                    },
                ),
            ]


        def get_sample_vessels() -> list[Vessel]:
            # Each vessel carries only one coal grade as you specified.
            # Parcel sizes are for demo.
            return [
                Vessel(
                    id="V001",
                    name="MV Ganga Glory",
                    grade="G1",
                    parcel_tons=70_000,
                    eta_day=1,
                    allowed_ports=["HALDIA", "SMPK", "PARADIP", "VIZAG"],
                ),
                Vessel(
                    id="V002",
                    name="MV Bharat Star",
                    grade="G2",
                    parcel_tons=55_000,
                    eta_day=2,
                    allowed_ports=["HALDIA", "SMPK", "PARADIP", "VIZAG"],
                ),
                Vessel(
                    id="V003",
                    name="MV Odisha Queen",
                    grade="G3",
                    parcel_tons=75_000,
                    eta_day=3,
                    allowed_ports=["HALDIA", "SMPK", "PARADIP", "VIZAG"],
                ),
                Vessel(
                    id="V004",
                    name="MV Steel Infinity",
                    grade="G4",
                    parcel_tons=65_000,
                    eta_day=4,
                    allowed_ports=["HALDIA", "SMPK", "PARADIP", "VIZAG"],
                ),
            ]


        def get_sample_request() -> OptimizationRequest:
            ports = get_sample_ports()
            plants = get_sample_plants()
            vessels = get_sample_vessels()
            return OptimizationRequest(
                vessels=vessels,
                ports=ports,
                plants=plants,
                rake_capacity_tons=4000.0,
            )
        """
    )

    # ------------------------------------------------------------------
    # 6) backend/core/solver.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "core", "solver.py"),
        """
        from typing import Dict, Tuple
        import uuid

        from ortools.sat.python import cp_model

        from .domain import (
            OptimizationRequest,
            PlanResult,
            VesselAssignment,
        )


        def _unit_cost_inr(port, plant_code: str) -> float:
            \"\"\"Simple total landed cost per ton: handling + rail cost.\"\"\"
            rail = port.rail_cost_to_plant.get(plant_code, 999999.0)
            return float(port.handling_cost_per_ton + rail)


        def solve_optimization(req: OptimizationRequest) -> PlanResult:
            vessels = req.vessels
            ports = req.ports
            plants = req.plants
            rake_capacity = req.rake_capacity_tons

            model = cp_model.CpModel()

            # Index helpers
            port_by_code: Dict[str, int] = {p.code: idx for idx, p in enumerate(ports)}
            plant_by_code: Dict[str, int] = {pl.code: idx for idx, pl in enumerate(plants)}

            # Decision variables
            assign = {}
            dispatch = {}

            # Create assignment & dispatch variables
            for v_idx, v in enumerate(vessels):
                for p_code in v.allowed_ports:
                    if p_code not in port_by_code:
                        continue
                    p_idx = port_by_code[p_code]
                    key_assign = (v_idx, p_idx)
                    assign[key_assign] = model.NewBoolVar(f"assign_v{v_idx}_p{p_code}")

                    for plant_code, pl_idx in plant_by_code.items():
                        plant = plants[pl_idx]
                        demand_for_grade = float(plant.demand_by_grade.get(v.grade, 0.0))
                        if demand_for_grade <= 0:
                            continue
                        key_disp = (v_idx, p_idx, pl_idx)
                        dispatch[key_disp] = model.NewIntVar(
                            0,
                            int(v.parcel_tons),
                            f"disp_v{v_idx}_p{p_code}_pl{plant_code}",
                        )

            # 1) Each vessel assigned to exactly one port
            for v_idx, v in enumerate(vessels):
                vars_for_vessel = []
                for p_code in v.allowed_ports:
                    if p_code not in port_by_code:
                        continue
                    p_idx = port_by_code[p_code]
                    key_assign = (v_idx, p_idx)
                    if key_assign in assign:
                        vars_for_vessel.append(assign[key_assign])
                if vars_for_vessel:
                    model.Add(sum(vars_for_vessel) == 1)
                else:
                    # If no valid port, we skip constraints; vessel will effectively be ignored
                    pass

            # 2) Dispatch from vessel cannot exceed its parcel
            for v_idx, v in enumerate(vessels):
                relevant_dispatch = []
                for (vv, p_idx, pl_idx), var in dispatch.items():
                    if vv == v_idx:
                        relevant_dispatch.append(var)
                if relevant_dispatch:
                    model.Add(sum(relevant_dispatch) <= int(v.parcel_tons))

            # 3) Port throughput constraint (soft upper bound)
            for p_code, p_idx in port_by_code.items():
                port = ports[p_idx]
                relevant_dispatch = [
                    var
                    for (v_idx, pp_idx, pl_idx), var in dispatch.items()
                    if pp_idx == p_idx
                ]
                if relevant_dispatch:
                    model.Add(sum(relevant_dispatch) <= int(port.max_daily_throughput_tons * 0.9))

            # 4) Plant demand upper bound per grade (do not exceed requested demand)
            for pl_idx, plant in enumerate(plants):
                for grade, demand in plant.demand_by_grade.items():
                    if demand <= 0:
                        continue

                    rel_vars = []
                    for (v_idx, p_idx, pp_idx), var in dispatch.items():
                        v = vessels[v_idx]
                        if pp_idx == pl_idx and v.grade == grade:
                            rel_vars.append(var)
                    if rel_vars:
                        model.Add(sum(rel_vars) <= int(demand))

            # Objective: minimize total cost = sum(dispatch * unit_cost)
            objective_terms = []
            for (v_idx, p_idx, pl_idx), var in dispatch.items():
                v = vessels[v_idx]
                port = ports[p_idx]
                plant = plants[pl_idx]
                cost_per_ton = _unit_cost_inr(port, plant.code)
                objective_terms.append(int(cost_per_ton) * var)

            if objective_terms:
                model.Minimize(sum(objective_terms))

            solver = cp_model.CpSolver()
            solver.parameters.max_time_in_seconds = 15.0
            solver.parameters.num_search_workers = 8

            status = solver.Solve(model)

            if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                # No feasible solution; return empty plan
                return PlanResult(
                    plan_id=str(uuid.uuid4()),
                    total_cost_inr=0.0,
                    rake_capacity_tons=rake_capacity,
                    assignments=[],
                    note="No feasible solution found by CP-SAT.",
                )

            # Build output
            assignments = []
            total_cost = 0.0

            for v_idx, v in enumerate(vessels):
                # Find chosen port (if any)
                chosen_port_code = None
                for p_code, p_idx in port_by_code.items():
                    key_assign = (v_idx, p_idx)
                    if key_assign in assign and solver.Value(assign[key_assign]) == 1:
                        chosen_port_code = p_code
                        break

                if chosen_port_code is None:
                    # Vessel not actively assigned; skip
                    continue

                chosen_port = ports[port_by_code[chosen_port_code]]
                plant_dispatch_tons: Dict[str, float] = {}

                for (vv, p_idx, pl_idx), var in dispatch.items():
                    if vv != v_idx:
                        continue
                    if p_idx != port_by_code[chosen_port_code]:
                        continue
                    mt = solver.Value(var)
                    if mt <= 0:
                        continue
                    plant = plants[pl_idx]
                    plant_dispatch_tons[plant.code] = plant_dispatch_tons.get(plant.code, 0.0) + mt

                # Compute cost for this vessel
                vessel_cost = 0.0
                for plant_code, mt in plant_dispatch_tons.items():
                    c = _unit_cost_inr(chosen_port, plant_code)
                    vessel_cost += c * mt

                total_cost += vessel_cost

                assignments.append(
                    VesselAssignment(
                        vessel_id=v.id,
                        vessel_name=v.name,
                        chosen_port=chosen_port_code,
                        grade=v.grade,
                        parcel_tons=v.parcel_tons,
                        plant_dispatch_tons=plant_dispatch_tons,
                        approx_cost_inr=vessel_cost,
                    )
                )

            return PlanResult(
                plan_id=str(uuid.uuid4()),
                total_cost_inr=float(total_cost),
                rake_capacity_tons=rake_capacity,
                assignments=assignments,
                note="CP-SAT solution (ports: Haldia, SMPK, Paradip, Visakhapatnam; 7 grades; 4000 tons/rake).",
            )
        """
    )

    # ------------------------------------------------------------------
    # 7) backend/core/tracking.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "core", "tracking.py"),
        """
        from typing import Dict
        from .domain import PlanResult


        # Simple in-memory store for plans. In production you would use a DB.
        PLAN_STORE: Dict[str, PlanResult] = {}


        def save_plan(plan: PlanResult) -> None:
            PLAN_STORE[plan.plan_id] = plan


        def get_plan(plan_id: str) -> PlanResult | None:
            return PLAN_STORE.get(plan_id)
        """
    )

    # ------------------------------------------------------------------
    # 8) backend/routers/optimize.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "routers", "optimize.py"),
        """
        from fastapi import APIRouter
        from typing import Optional

        from backend.core.domain import OptimizationRequest, PlanResult
        from backend.core.sample_data import get_sample_request
        from backend.core.solver import solve_optimization
        from backend.core.tracking import save_plan


        router = APIRouter(prefix="/optimize", tags=["optimize"])


        @router.get("/sample", response_model=OptimizationRequest)
        def get_sample() -> OptimizationRequest:
            \"\"\"Return a sample optimization request payload for the frontend.\"\"\"
            return get_sample_request()


        @router.post("/plan", response_model=PlanResult)
        def run_plan(req: Optional[OptimizationRequest] = None) -> PlanResult:
            \"\"\"Run optimization for the provided request.
            
            If no body is sent, uses a sample scenario.
            \"\"\"
            if req is None:
                req = get_sample_request()

            plan = solve_optimization(req)
            save_plan(plan)
            return plan
        """
    )

    # ------------------------------------------------------------------
    # 9) backend/routers/status.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "routers", "status.py"),
        """
        from fastapi import APIRouter, HTTPException

        from backend.core.domain import PlanResult
        from backend.core.tracking import get_plan


        router = APIRouter(prefix="/status", tags=["status"])


        @router.get("/{plan_id}", response_model=PlanResult)
        def get_status(plan_id: str) -> PlanResult:
            \"\"\"Return stored plan result by ID (simulates delivery status tracking).\"\"\"
            plan = get_plan(plan_id)
            if plan is None:
                raise HTTPException(status_code=404, detail="Plan not found")
            return plan
        """
    )

    # ------------------------------------------------------------------
    # 10) backend/main.py
    # ------------------------------------------------------------------
    write(
        os.path.join(BASE_BACKEND, "main.py"),
        """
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
        """
    )

    print("\nBackend created successfully under 'backend/' (no emojis, safe for Windows console).")


if __name__ == "__main__":
    main()
