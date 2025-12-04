from typing import List
from .domain import Port, Plant, Vessel, OptimizationRequest, GRADES


def get_sample_ports() -> List[Port]:
    # Simple mock numbers. You can tune these later to reflect reality.
    return [
        Port(
            name="Haldia Port",
            code="HALDIA",
            state="West Bengal",
            handling_cost_per_ton=180.0,
            rail_cost_to_plant={
                "BSP": 900.0,    # Bokaro
                "RSP": 950.0,    # Rourkela
                "DSP": 800.0,    # Durgapur
                "ISP": 850.0,    # Burnpur
            },
            max_daily_throughput_tons=120_000.0,
        ),
        Port(
            name="Syama Prasad Mookerjee Port",
            code="SMPK",
            state="West Bengal",
            handling_cost_per_ton=170.0,
            rail_cost_to_plant={
                "BSP": 920.0,
                "RSP": 970.0,
                "DSP": 780.0,
                "ISP": 820.0,
            },
            max_daily_throughput_tons=110_000.0,
        ),
        Port(
            name="Paradip Port",
            code="PARADIP",
            state="Odisha",
            handling_cost_per_ton=160.0,
            rail_cost_to_plant={
                "BSP": 880.0,
                "RSP": 890.0,
                "DSP": 950.0,
                "ISP": 960.0,
            },
            max_daily_throughput_tons=130_000.0,
        ),
        Port(
            name="Visakhapatnam Port",
            code="VIZAG",
            state="Andhra Pradesh",
            handling_cost_per_ton=165.0,
            rail_cost_to_plant={
                "BSP": 950.0,
                "RSP": 870.0,
                "DSP": 990.0,
                "ISP": 1000.0,
            },
            max_daily_throughput_tons=125_000.0,
        ),
    ]


def get_sample_plants() -> List[Plant]:
    # 4 typical plants with demand split across 7 grades.
    # Values are just for demo and can be changed later.
    return [
        Plant(
            name="Bokaro Steel Plant",
            code="BSP",
            state="Jharkhand",
            demand_by_grade={
                "G1": 40_000,
                "G2": 30_000,
                "G3": 20_000,
                "G4": 15_000,
                "G5": 10_000,
                "G6": 8_000,
                "G7": 5_000,
            },
        ),
        Plant(
            name="Rourkela Steel Plant",
            code="RSP",
            state="Odisha",
            demand_by_grade={
                "G1": 35_000,
                "G2": 25_000,
                "G3": 18_000,
                "G4": 12_000,
                "G5": 9_000,
                "G6": 6_000,
                "G7": 4_000,
            },
        ),
        Plant(
            name="Durgapur Steel Plant",
            code="DSP",
            state="West Bengal",
            demand_by_grade={
                "G1": 25_000,
                "G2": 22_000,
                "G3": 15_000,
                "G4": 10_000,
                "G5": 7_000,
                "G6": 5_000,
                "G7": 3_000,
            },
        ),
        Plant(
            name="IISCO Steel Plant, Burnpur",
            code="ISP",
            state="West Bengal",
            demand_by_grade={
                "G1": 20_000,
                "G2": 18_000,
                "G3": 13_000,
                "G4": 9_000,
                "G5": 6_000,
                "G6": 4_000,
                "G7": 2_000,
            },
        ),
    ]


def get_sample_vessels() -> list[Vessel]:
    # Each vessel carries only one coal grade as you specified.
    # Parcel sizes are for demo.
    return [
        Vessel(
            id="V001",
            name="MV Ganga Glory",
            grade="G1",
            parcel_tons=70_000,
            eta_day=1,
            allowed_ports=["HALDIA", "SMPK", "PARADIP", "VIZAG"],
        ),
        Vessel(
            id="V002",
            name="MV Bharat Star",
            grade="G2",
            parcel_tons=55_000,
            eta_day=2,
            allowed_ports=["HALDIA", "SMPK", "PARADIP", "VIZAG"],
        ),
        Vessel(
            id="V003",
            name="MV Odisha Queen",
            grade="G3",
            parcel_tons=75_000,
            eta_day=3,
            allowed_ports=["HALDIA", "SMPK", "PARADIP", "VIZAG"],
        ),
        Vessel(
            id="V004",
            name="MV Steel Infinity",
            grade="G4",
            parcel_tons=65_000,
            eta_day=4,
            allowed_ports=["HALDIA", "SMPK", "PARADIP", "VIZAG"],
        ),
    ]


def get_sample_request() -> OptimizationRequest:
    ports = get_sample_ports()
    plants = get_sample_plants()
    vessels = get_sample_vessels()
    return OptimizationRequest(
        vessels=vessels,
        ports=ports,
        plants=plants,
        rake_capacity_tons=4000.0,
    )
