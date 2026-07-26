import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.ai_engine import city_graph
from app.simulation import simulation_engine

router = APIRouter(prefix="/incidents", tags=["Incidents & Traffic Management"])

class IncidentCreate(BaseModel):
    road_segment_id: str
    type: str # ACCIDENT, ROAD_CLOSURE, SEVERE_JAM
    description: Optional[str] = "Reported traffic incident"
    severity: Optional[str] = "HIGH"

class SignalUpdate(BaseModel):
    node_id: str
    signal_status: str # GREEN, YELLOW, RED

@router.get("")
async def list_active_incidents():
    return list(city_graph.incidents.values())

@router.post("")
async def report_incident(inc: IncidentCreate):
    if inc.road_segment_id not in city_graph.edges_data:
        raise HTTPException(status_code=400, detail=f"Road segment {inc.road_segment_id} does not exist")

    inc_id = f"INC-{str(uuid.uuid4())[:6].upper()}"
    city_graph.add_incident(inc_id, inc.road_segment_id, inc.type, inc.severity)

    # Broadcast event if socket io attached
    if simulation_engine.sio:
        await simulation_engine.sio.emit("incident_reported", {
            "incident_id": inc_id,
            "road_segment_id": inc.road_segment_id,
            "type": inc.type,
            "severity": inc.severity
        })

    return {
        "message": "Incident reported successfully. AI Route Engine alerted.",
        "incident": city_graph.incidents[inc.road_segment_id]
    }

@router.delete("/{road_segment_id}")
async def clear_incident(road_segment_id: str):
    if road_segment_id not in city_graph.incidents:
        raise HTTPException(status_code=404, detail="No active incident on this road segment")

    city_graph.clear_incident(road_segment_id)

    if simulation_engine.sio:
        await simulation_engine.sio.emit("incident_cleared", {"road_segment_id": road_segment_id})

    return {"message": f"Incident cleared on road segment {road_segment_id}"}

@router.put("/signal")
async def update_traffic_signal(signal: SignalUpdate):
    if signal.node_id not in city_graph.nodes_data:
        raise HTTPException(status_code=400, detail="Intersection node not found")

    city_graph.nodes_data[signal.node_id]["signal_status"] = signal.signal_status
    return {"message": f"Signal status updated to {signal.signal_status} for {signal.node_id}"}
