from typing import Dict, List, Tuple

from .domain import Vessel, Port, PlantDemand, AssignmentResult
from .cost_model import cost_per_mt


def greedy_assign(
    vessels: List[Vessel],
    ports: Dict[str, Port],
    demands: List[PlantDemand],
) -> List[AssignmentResult]:
    """
    Simple deterministic fallback:
    - sorts (plant, quality) demands
    - for each demand, picks cheapest (vessel, port) combination
      that still has remaining capacity.
    This ensures we always have some plan if the MIP fails.
    """

    # Remaining parcel per vessel
    remaining = {v.vessel_id: v.parcel_mt for v in vessels}
    # Remaining capacity per port
    port_remaining = {name: p.max_stock_mt for name, p in ports.items()}

    # build demand list by descending required_mt
    demand_list: List[Tuple[str, str, float]] = [
        (d.plant, d.quality, d.required_mt) for d in demands
    ]
    demand_list.sort(key=lambda x: x[2], reverse=True)

    # result structure
    assign_port_for_vessel: Dict[str, str] = {}
    dispatch_map: Dict[str, Dict[str, float]] = {v.vessel_id: {} for v in vessels}

    # anchor: map vessel_id -> Vessel
    vessel_by_id = {v.vessel_id: v for v in vessels}

    for plant, quality, req in demand_list:
        remaining_req = req

        # for each demand, loop until fulfilled or nothing more
        while remaining_req > 1e-6:
            best_choice = None
            best_cost = None

            for v in vessels:
                if v.quality != quality:
                    continue

                if remaining[v.vessel_id] <= 0:
                    continue

                for p in v.possible_ports:
                    if port_remaining[p] <= 0:
                        continue

                    port = ports[p]
                    c = cost_per_mt(quality, port, plant)
                    if best_cost is None or c < best_cost:
                        best_cost = c
                        best_choice = (v.vessel_id, p)

            if best_choice is None:
                # cannot satisfy more of this demand
                break

            vid, pname = best_choice
            v = vessel_by_id[vid]

            # how much can we ship
            max_ship = min(remaining_req, remaining[vid], port_remaining[pname])
            if max_ship <= 0:
                break

            # fix vessel port if not set yet
            if vid not in assign_port_for_vessel:
                assign_port_for_vessel[vid] = pname
            else:
                # if already linked to a different port, we skip
                if assign_port_for_vessel[vid] != pname:
                    # try next candidate in outer loops
                    remaining_req -= 0  # no change
                    break

            dispatch_map[vid][plant] = dispatch_map[vid].get(plant, 0.0) + max_ship
            remaining[vid] -= max_ship
            port_remaining[pname] -= max_ship
            remaining_req -= max_ship

    # build AssignmentResult list
    results: List[AssignmentResult] = []
    for v in vessels:
        chosen_port = assign_port_for_vessel.get(v.vessel_id, None)
        if chosen_port is None:
            # not used in greedy
            results.append(
                AssignmentResult(
                    vessel_id=v.vessel_id,
                    vessel_name=v.name,
                    chosen_port="",
                    total_parcel_mt=v.parcel_mt,
                    dispatch_to_plants={},
                    approx_cost_inr=0.0,
                )
            )
            continue

        dmap = dispatch_map[v.vessel_id]
        total_mt = sum(dmap.values())
        avg_cost = 0.0
        if total_mt > 0.0:
            # approximate cost with first plant
            first_plant = list(dmap.keys())[0]
            avg_cost = cost_per_mt(v.quality, ports[chosen_port], first_plant)

        results.append(
            AssignmentResult(
                vessel_id=v.vessel_id,
                vessel_name=v.name,
                chosen_port=chosen_port,
                total_parcel_mt=v.parcel_mt,
                dispatch_to_plants=dmap,
                approx_cost_inr=avg_cost * total_mt,
            )
        )

    return results
