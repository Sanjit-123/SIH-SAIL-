from typing import Dict, List, Tuple
from ortools.sat.python import cp_model

from .domain import Vessel, Port, PlantDemand, AssignmentResult
from .cost_model import cost_per_mt


def run_mip_optimizer(
    vessels: List[Vessel],
    ports: Dict[str, Port],
    demands: List[PlantDemand],
) -> List[AssignmentResult]:
    """
    Core OR-Tools CP-SAT model.
    Decides:
        - which port each vessel goes to
        - how many MT from each vessel via that port goes to each plant
    Objective:
        minimize total landed cost.
    This is a simplified but structured model that you can extend later.
    """

    model = cp_model.CpModel()

    vessel_index = list(range(len(vessels)))
    port_names = list(ports.keys())
    plants = sorted({d.plant for d in demands})

    # aggregate demand per (plant, quality)
    demand_dict: Dict[Tuple[str, str], int] = {}
    for d in demands:
        key = (d.plant, d.quality)
        demand_dict[key] = demand_dict.get(key, 0) + int(d.required_mt)

    # ------------------------------------------------------------------
    # VARIABLES
    # ------------------------------------------------------------------

    # assign[i,p] = 1 if vessel i is assigned to port p
    assign = {}
    for i, v in enumerate(vessels):
        for p in v.possible_ports:
            assign[(i, p)] = model.NewBoolVar(f"assign_{i}_{p}")

    # dispatch[i,p,plant] = MT from vessel i via port p to plant
    dispatch = {}
    for i, v in enumerate(vessels):
        for p in v.possible_ports:
            for plant in plants:
                dispatch[(i, p, plant)] = model.NewIntVar(
                    0, int(v.parcel_mt), f"disp_{i}_{p}_{plant}"
                )

    # ------------------------------------------------------------------
    # CONSTRAINTS
    # ------------------------------------------------------------------

    # 1) Each vessel exactly one port
    for i, v in enumerate(vessels):
        model.Add(sum(assign[(i, p)] for p in v.possible_ports) == 1)

    # 2) Dispatch cannot exceed parcel * assign
    for i, v in enumerate(vessels):
        parcel = int(v.parcel_mt)
        for p in v.possible_ports:
            model.Add(
                sum(dispatch[(i, p, plant)] for plant in plants)
                <= parcel * assign[(i, p)]
            )

    # 3) Port capacity (softened by allowing a little slack, here 90%)
    for pname, port in ports.items():
        model.Add(
            sum(
                dispatch[(i, pname, plant)]
                for i, v in enumerate(vessels)
                for plant in plants
                if (i, pname, plant) in dispatch
            )
            <= int(port.max_stock_mt * 0.9)
        )

    # 4) Max vessel calls per port
    for pname, port in ports.items():
        model.Add(
            sum(assign[(i, pname)] for i, v in enumerate(vessels)
                if (i, pname) in assign)
            <= port.max_vessel_calls
        )

    # 5) Plant demand (relaxed coverage, e.g. at least 80% to avoid infeasibility)
    for (plant, quality), req_mt in demand_dict.items():
        relevant = []
        for i, v in enumerate(vessels):
            if v.quality != quality:
                continue
            for p in v.possible_ports:
                relevant.append(dispatch[(i, p, plant)])

        if relevant:
            model.Add(sum(relevant) >= int(0.8 * req_mt))

    # ------------------------------------------------------------------
    # OBJECTIVE: minimize total cost
    # ------------------------------------------------------------------
    objective_terms = []

    for i, v in enumerate(vessels):
        for p in v.possible_ports:
            port = ports[p]
            for plant in plants:
                cost_int = int(round(cost_per_mt(v.quality, port, plant)))
                objective_terms.append(cost_int * dispatch[(i, p, plant)])

    model.Minimize(sum(objective_terms))

    # ------------------------------------------------------------------
    # SOLVE
    # ------------------------------------------------------------------
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 20.0
    solver.parameters.num_search_workers = 8

    status = solver.Solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print("MIP: no feasible solution (status =", status, ")")
        return []

    # ------------------------------------------------------------------
    # Build result list
    # ------------------------------------------------------------------
    results: List[AssignmentResult] = []

    for i, v in enumerate(vessels):
        chosen_port = None
        for p in v.possible_ports:
            if solver.Value(assign[(i, p)]) == 1:
                chosen_port = p
                break

        if chosen_port is None:
            continue

        dispatch_map: Dict[str, float] = {}

        for plant in plants:
            mt = solver.Value(dispatch[(i, chosen_port, plant)])
            if mt > 0:
                dispatch_map[plant] = float(mt)

        per_mt_cost_example = 0.0
        total_mt = sum(dispatch_map.values())
        if total_mt > 0.0:
            # approximate average cost per MT across plants
            plant = list(dispatch_map.keys())[0]
            per_mt_cost_example = cost_per_mt(v.quality, ports[chosen_port], plant)

        total_cost = per_mt_cost_example * total_mt

        results.append(
            AssignmentResult(
                vessel_id=v.vessel_id,
                vessel_name=v.name,
                chosen_port=chosen_port,
                total_parcel_mt=v.parcel_mt,
                dispatch_to_plants=dispatch_map,
                approx_cost_inr=total_cost,
            )
        )

    return results
