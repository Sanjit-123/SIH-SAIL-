from src.data_loader import load_vessels, load_ports, load_plant_demands
from src.greedy_optimizer import greedy_assign

def main():
    vessels = load_vessels()
    ports = load_ports()
    demands = load_plant_demands()

    results = greedy_assign(vessels, ports, demands)

    total_cost = 0
    print("\n=== OPTIMIZATION OUTPUT ===\n")
    for r in results:
        print(f"{r.vessel_name} -> {r.chosen_port}")
        print(f" Parcel: {r.total_parcel_mt} MT")
        print(" Dispatch:")
        for plant, mt in r.dispatch_to_plants.items():
            print(f"   {plant}: {mt} MT")
        print(f" Cost: INR {r.approx_cost_inr:,.0f}\n")
        total_cost += r.approx_cost_inr

    print(f"TOTAL COST: INR {total_cost:,.0f}")

if __name__ == "__main__":
    main()
