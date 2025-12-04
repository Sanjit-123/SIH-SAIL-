import random
from typing import Dict, List

from .domain import AssignmentResult


def run_monte_carlo(
    results: List[AssignmentResult],
    iterations: int = 500,
    jitter_pct: float = 0.10,
) -> Dict[str, float]:
    """
    Very simple Monte Carlo:
        - base_cost = sum of approx_cost_inr
        - simulate random jitter in total cost
    """

    base_cost = sum(r.approx_cost_inr for r in results)
    if base_cost <= 0:
        return {
            "base_cost": 0.0,
            "mean_cost": 0.0,
            "p95_cost": 0.0,
            "min_cost": 0.0,
            "max_cost": 0.0,
        }

    costs = []
    for _ in range(iterations):
        factor = random.uniform(1.0 - jitter_pct, 1.0 + jitter_pct)
        costs.append(base_cost * factor)

    costs.sort()
    mean_cost = sum(costs) / len(costs)
    p95 = costs[int(0.95 * (len(costs) - 1))]
    return {
        "base_cost": base_cost,
        "mean_cost": mean_cost,
        "p95_cost": p95,
        "min_cost": costs[0],
        "max_cost": costs[-1],
    }
