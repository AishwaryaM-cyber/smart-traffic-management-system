from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.simulation import simulation_engine

router = APIRouter(prefix="/vehicles", tags=["GPS Vehicle Tracking"])

class SpawnVehicleRequest(BaseModel):
    origin_node_id: str
    destination_node_id: str

@router.get("")
async def get_all_active_vehicles():
    """
    Returns live GPS locations and route info for all active vehicles
    """
    return list(simulation_engine.vehicles.values())

@router.get("/{vehicle_id}")
async def get_vehicle_by_id(vehicle_id: str):
    if vehicle_id not in simulation_engine.vehicles:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return simulation_engine.vehicles[vehicle_id]

@router.post("/spawn")
async def spawn_new_vehicle(req: SpawnVehicleRequest):
    veh = simulation_engine.spawn_custom_vehicle(req.origin_node_id, req.destination_node_id)
    return {"message": "Vehicle spawned", "vehicle": veh}
