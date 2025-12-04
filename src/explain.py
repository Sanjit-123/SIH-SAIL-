from typing import Dict, List

from .domain import AssignmentResult


def generate_plan_explanation(
    results: List[AssignmentResult],
    mc_summary: Dict[str, float],
) -> str:
    """
    Build a simple human-readable explanation string.
    """

    lines: List[str] = []
    base_cost = mc_summary.get("base_cost", 0.0)
    mean_cost = mc_summary.get("mean_cost", 0.0)
    p95_cost = mc_summary.get("p95_cost", 0.0)

    lines.append("=== PLAN SUMMARY ===")
    lines.append(f"Base plan cost:      INR {base_cost:,.0f}")
    lines.append(f"Mean simulated cost: INR {mean_cost:,.0f}")
    lines.append(f"95th percentile:     INR {p95_cost:,.0f}")
    lines.append("")
    lines.append("=== PER-VESSEL DECISIONS ===")

    for r in results:
        if not r.dispatch_to_plants:
            lines.append(
                f"- {r.vessel_name} not used effectively (no dispatch)."
            )
            continue

        dispatch_parts = []
        for plant, mt in r.dispatch_to_plants.items():
            dispatch_parts.append(f"{plant} ({mt:.0f} MT)")
        dispatch_str = ", ".join(dispatch_parts)
        lines.append(
            f"- {r.vessel_name} assigned to {r.chosen_port} with parcel {r.total_parcel_mt:.0f} MT, "
            f"dispatched to: {dispatch_str}. Approximate cost: INR {r.approx_cost_inr:,.0f}."
        )

    return "\n".join(lines)
