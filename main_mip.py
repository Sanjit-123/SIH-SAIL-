"""
Run the OR-Tools MIP optimizer instead of the greedy heuristic.
"""

from src.data_loader import load_vessels, load_ports, load_plant_demands
from src.mip_optimizer import run_mip_optimizer


def main():
    vessels = load_vessels()
    ports = load_ports()
    demands = load_plant_demands()

    results = run_mip_optimizer(vessels, ports, demands)

    if not results:
        print("No feasible MIP solution found.")
        return

    total_cost = 0.0
    print("\n=== MIP OPTIMIZATION OUTPUT ===\n")

    for r in results:
        print(f"{r.vessel_name} -> {r.chosen_port}")
        print(f" Parcel: {r.total_parcel_mt:.0f} MT")
        print(" Dispatch:")
        if r.dispatch_to_plants:
            for plant, mt in r.dispatch_to_plants.items():
                print(f"   {plant}: {mt:.0f} MT")
        else:
            print("   (no dispatch)")
        print(f" Cost (approx): INR {r.approx_cost_inr:,.0f}\n")
        total_cost += r.approx_cost_inr

    print(f"TOTAL COST (approx): INR {total_cost:,.0f}")


if __name__ == "__main__":
    main()
