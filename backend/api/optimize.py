# backend/api/optimize.py
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.api.schemas import OptimizeRequest, OptimizeResponse, MonteCarloSummary, VesselAllocation

# Import your existing optimization pipeline pieces from src/
from src.inputs import load_sample_inputs
from src.scenario_engine import SCENARIOS
from src.mip_optimizer import run_mip_optimizer
from src.greedy_optimizer import greedy_assign
from src.monte_carlo_sim import run_monte_carlo
from src.explain import generate_plan_explanation

router = APIRouter()


@router.post("/optimize", response_model=OptimizeResponse)
def optimize(request: OptimizeRequest) -> OptimizeResponse:
    """
    Run the optimization for a given scenario and Monte Carlo settings.

    This is the main endpoint your frontend / other services will call.
    """

    # ---------- 1. Load and transform inputs via scenario engine ----------
    try:
        base_inputs = load_sample_inputs()
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=f"Failed to load inputs: {exc}") from exc

    scenario_fn = SCENARIOS.get(request.scenario, SCENARIOS["base"])
    inputs = scenario_fn(base_inputs)

    # ---------- 2. Try MIP optimizer, fallback to greedy ----------
    try:
        mip_results = run_mip_optimizer(
            inputs.vessels,
            inputs.ports,
            inputs.demands,
            inputs.rakes,  # if your function only takes 3 args, remove this
        )
    except TypeError:
        # In case your current run_mip_optimizer signature is (vessels, ports, demands)
        mip_results = run_mip_optimizer(
            inputs.vessels,
            inputs.ports,
            inputs.demands,
        )

    if mip_results:
        results = mip_results
        solver_name = "MIP"
    else:
        # Greedy fallback always returns something
        try:
            results = greedy_assign(inputs.vessels, inputs.ports, inputs.demands)
        except TypeError:
            # If greedy_assign has a different signature, build args dynamically
            args = (inputs.vessels, inputs.ports, inputs.demands)
            if hasattr(inputs, "rakes"):
                args = args + (inputs.rakes,)
            results = greedy_assign(*args)
        solver_name = "Greedy"

    if not results:
        raise HTTPException(status_code=500, detail="Optimizer returned no allocations.")

    # ---------- 3. Monte Carlo risk simulation ----------
    mc_raw = run_monte_carlo(
        results,
        iterations=request.iterations,
        jitter_pct=request.jitter_pct,
    )

    mc_summary = MonteCarloSummary(
        base_cost=float(mc_raw.get("base_cost", 0.0)),
        mean_cost=float(mc_raw.get("mean_cost", 0.0)),
        p95_cost=float(mc_raw.get("p95_cost", 0.0)),
        min_cost=float(mc_raw.get("min_cost", 0.0)),
        max_cost=float(mc_raw.get("max_cost", 0.0)),
    )

    # ---------- 4. Format allocations ----------
    allocs: list[VesselAllocation] = []
    for r in results:
        allocs.append(
            VesselAllocation(
                vessel_id=str(r.vessel_id),
                vessel_name=r.vessel_name,
                chosen_port=r.chosen_port,
                total_parcel_mt=float(r.total_parcel_mt),
                dispatch_to_plants={k: float(v) for k, v in (r.dispatch_to_plants or {}).items()},
                approx_cost_inr=float(r.approx_cost_inr),
            )
        )

    # ---------- 5. Human-readable explanation ----------
    explanation = generate_plan_explanation(results, mc_raw)

    # ---------- 6. Build response ----------
    response = OptimizeResponse(
        scenario=request.scenario,
        solver=solver_name,
        jitter_pct=request.jitter_pct,
        iterations=request.iterations,
        allocations=allocs,
        mc_summary=mc_summary,
        explanation=explanation,
    )
    return response
