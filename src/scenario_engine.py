from copy import deepcopy
from typing import Callable, Dict

from .domain import InputData


def scenario_base(data: InputData) -> InputData:
    """Base case: no change."""
    return data


def scenario_high_congestion(data: InputData) -> InputData:
    """Reduce port capacities to simulate congestion."""
    clone = deepcopy(data)
    for p in clone.ports.values():
        p.max_stock_mt *= 0.7
        p.max_vessel_calls = max(1, int(p.max_vessel_calls * 0.7))
    return clone


def scenario_low_rakes(data: InputData) -> InputData:
    """
    For now we have no explicit rakes in the model, but we can approximate
    by reducing effective stock capacity per port.
    """
    clone = deepcopy(data)
    for p in clone.ports.values():
        p.max_stock_mt *= 0.5
    return clone


SCENARIOS: Dict[str, Callable[[InputData], InputData]] = {
    "base": scenario_base,
    "high_congestion": scenario_high_congestion,
    "low_rakes": scenario_low_rakes,
}
