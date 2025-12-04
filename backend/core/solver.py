from typing import Dict, Tuple
import uuid

from ortools.sat.python import cp_model

from .domain import (
    OptimizationRequest,
    PlanResult,
    VesselAssignment,
)


def _unit_cost_inr(port, plant_code: str) -> float:
    """Simple total landed cost per ton: handling + rail cost."""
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
