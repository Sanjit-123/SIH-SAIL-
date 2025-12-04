from .domain import Port


def base_ocean_cost_per_mt(quality: str) -> float:
    """Very simple ocean cost approximation per MT, by quality."""
    if quality.lower() == "coking":
        return 1500.0
    if quality.lower() == "limestone":
        return 900.0
    return 1200.0


def cost_per_mt(quality: str, port: Port, plant: str) -> float:
    """
    Total landed cost per MT from vessel (quality) via port to plant.

    For now:
    - base ocean cost depends on coal quality.
    - rail cost is taken from the port's rail_cost_per_mt_to_plant.
    - no demurrage or risk term yet (can be added later).
    """
    ocean = base_ocean_cost_per_mt(quality)
    rail = port.rail_cost_per_mt_to_plant.get(plant, 1200.0)
    return ocean + rail
