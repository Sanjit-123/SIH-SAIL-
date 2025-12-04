import os
import pandas as pd
from typing import List, Dict
from .domain import Vessel, Port, PlantDemand

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

def load_vessels():
    df = pd.read_csv(os.path.join(DATA_DIR, "vessels.csv"))
    vessels = []
    for _, row in df.iterrows():
        ports = [p.strip() for p in row["possible_ports"].split(";")]
        vessels.append(
            Vessel(
                vessel_id=row["vessel_id"],
                name=row["vessel_name"],
                quality=row["quality"],
                parcel_mt=row["parcel_mt"],
                eta_india=row["eta_india"],
                possible_ports=ports,
            )
        )
    return vessels

def load_ports():
    df = pd.read_csv(os.path.join(DATA_DIR, "ports.csv"))
    ports = {}
    for _, row in df.iterrows():
        ports[row["port"]] = Port(
            name=row["port"],
            max_stock_mt=row["max_stock_mt"],
            daily_handling_rate_mt=row["daily_handling_rate_mt"],
            handling_cost_inr_per_mt=row["handling_cost_inr_per_mt"],
            storage_cost_inr_per_mt_day=row["storage_cost_inr_per_mt_day"],
            max_vessel_calls=row["max_vessel_calls"],
            delay_factor=row["delay_factor"],
            sequential_rule=row["sequential_rule"] if isinstance(row["sequential_rule"], str) else None
        )
    return ports

def load_plant_demands():
    df = pd.read_csv(os.path.join(DATA_DIR, "plants.csv"))
    demands = []
    for _, row in df.iterrows():
        demands.append(
            PlantDemand(
                plant=row["plant"],
                quality=row["quality"],
                required_mt=row["required_mt"],
                month=row["month"]
            )
        )
    return demands
