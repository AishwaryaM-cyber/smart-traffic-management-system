from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.ai_engine import city_graph

router = APIRouter(prefix="/routes", tags=["AI Routing Engine"])

class RouteRequest(BaseModel):
    origin_node_id: str
    destination_node_id: str
    vehicle_id: Optional[str] = None
    existing_route: Optional[List[str]] = None

class RouteResponse(BaseModel):
    origin: str
    destination: str
    route_nodes: List[str]
    route_coordinates: List[dict]
    estimated_cost: float
    is_rerouted: bool
    reroute_reason: str
    traffic_density_distribution: dict

@router.post("/calculate", response_model=RouteResponse)
async def calculate_route(req: RouteRequest):
    if req.origin_node_id not in city_graph.nodes_data:
        raise HTTPException(status_code=400, detail=f"Origin node {req.origin_node_id} not found in city graph")
    if req.destination_node_id not in city_graph.nodes_data:
        raise HTTPException(status_code=400, detail=f"Destination node {req.destination_node_id} not found in city graph")

    route_nodes, cost, is_rerouted, reason = city_graph.calculate_optimal_stable_route(
        req.origin_node_id,
        req.destination_node_id,
        existing_route_nodes=req.existing_route
    )

    # Resolve lat/lng coordinates for path
    coords = []
    for nid in route_nodes:
        if nid in city_graph.nodes_data:
            n = city_graph.nodes_data[nid]
            coords.append({"id": nid, "lat": n["lat"], "lng": n["lng"]})

    # Density distribution breakdown across path
    densities = {}
    for i in range(len(route_nodes) - 1):
        u, v = route_nodes[i], route_nodes[i+1]
        if city_graph.graph.has_edge(u, v):
            edge = city_graph.graph[u][v]
            densities[edge.get("id")] = {
                "road": edge.get("road_name"),
                "density": edge.get("density", 0),
                "congestion": edge.get("congestion", "FREE_FLOW")
            }

    return {
        "origin": req.origin_node_id,
        "destination": req.destination_node_id,
        "route_nodes": route_nodes,
        "route_coordinates": coords,
        "estimated_cost": round(cost, 2),
        "is_rerouted": is_rerouted,
        "reroute_reason": reason,
        "traffic_density_distribution": densities
    }

@router.get("/network-graph")
async def get_city_network_graph():
    """
    Returns full node and edge structure of the city road graph
    """
    return {
        "nodes": list(city_graph.nodes_data.values()),
        "edges": list(city_graph.edges_data.values()),
        "incidents": list(city_graph.incidents.values())
    }
