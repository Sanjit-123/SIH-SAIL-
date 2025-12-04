from typing import Dict
from .domain import Vessel, Port, PlantDemand, InputData


def load_sample_inputs() -> InputData:
    """Return a small, hard-coded sample dataset for demo and testing."""

    # Four steel plants
    plants = ["Bokaro", "Rourkela", "Durgapur", "Burnpur"]

    # Ports with simple capacity and cost to each plant
    ports: Dict[str, Port] = {
        "Haldia": Port(
            name="Haldia",
            max_stock_mt=150000.0,
            max_vessel_calls=3,
            rail_cost_per_mt_to_plant={
                "Bokaro": 950.0,
                "Rourkela": 1050.0,
                "Durgapur": 900.0,
                "Burnpur": 980.0,
            },
        ),
        "Vizag": Port(
            name="Vizag",
            max_stock_mt=180000.0,
            max_vessel_calls=3,
            rail_cost_per_mt_to_plant={
                "Bokaro": 1100.0,
                "Rourkela": 970.0,
                "Durgapur": 1200.0,
                "Burnpur": 1180.0,
            },
        ),
        "Dhamra": Port(
            name="Dhamra",
            max_stock_mt=120000.0,
            max_vessel_calls=2,
            rail_cost_per_mt_to_plant={
                "Bokaro": 980.0,
                "Rourkela": 1020.0,
                "Durgapur": 1080.0,
                "Burnpur": 940.0,
            },
        ),
    }

    # Three qualities of coal for demonstration
    # (you can extend this later)
    vessels = [
        Vessel(
            vessel_id="V1",
            name="MV Ganga Glory",
            quality="Coking",
            parcel_mt=70000.0,
            possible_ports=["Haldia", "Vizag"],
        ),
        Vessel(
            vessel_id="V2",
            name="MV Bharat Star",
            quality="Coking",
            parcel_mt=55000.0,
            possible_ports=["Vizag", "Dhamra"],
        ),
        Vessel(
            vessel_id="V3",
            name="MV Odisha Queen",
            quality="Limestone",
            parcel_mt=75000.0,
            possible_ports=["Haldia", "Vizag"],
        ),
        Vessel(
            vessel_id="V4",
            name="MV Steel Infinity",
            quality="Coking",
            parcel_mt=65000.0,
            possible_ports=["Dhamra", "Haldia"],
        ),
    ]

    # Plant demand per quality (simple demo numbers)
    demands = [
        PlantDemand(plant="Bokaro", quality="Coking", required_mt=70000.0),
        PlantDemand(plant="Rourkela", quality="Coking", required_mt=55000.0),
        PlantDemand(plant="Durgapur", quality="Limestone", required_mt=75000.0),
        PlantDemand(plant="Burnpur", quality="Coking", required_mt=65000.0),
    ]

    return InputData(vessels=vessels, ports=ports, demands=demands)
