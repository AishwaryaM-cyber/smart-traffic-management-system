from fastapi import APIRouter
from app.ai_engine import city_graph
from app.traffic_prediction import prediction_engine
from app.simulation import simulation_engine

router = APIRouter(prefix="/analytics", tags=["Traffic Analytics & AI Predictions"])

@router.get("/summary")
async def get_analytics_summary():
    """
    Returns city-wide traffic metrics, average speed, congestion counts,
    and 15-minute predictive bottleneck analysis.
    """
    analysis = prediction_engine.analyze_city_wide_flow(city_graph.edges_data, city_graph.incidents)
    active_vehicles = len(simulation_engine.vehicles)
    active_incidents = len(city_graph.incidents)

    # Route stability index calculation
    total_reroutes = sum(v.get("reroute_count", 0) for v in simulation_engine.vehicles.values())
    stability_ratio = round(max(0.0, 100.0 - (total_reroutes * 4.5)), 1)

    return {
        "active_vehicles_count": active_vehicles,
        "congested_roads_count": analysis["congested_segments"],
        "average_city_speed_kmh": analysis["average_system_speed"],
        "system_stability_score": stability_ratio,
        "active_incidents_count": active_incidents,
        "social_optimum_load_balance_score": round(92.4 - (analysis["congested_segments"] * 2.1), 1),
        "predictions_15min": analysis["segment_predictions"]
    }

@router.get("/road-densities")
async def get_road_densities():
    roads = []
    for eid, e in city_graph.edges_data.items():
        roads.append({
            "id": eid,
            "name": e.get("road_name"),
            "density": e.get("density", 0),
            "capacity": e.get("capacity", 10),
            "avg_speed": e.get("avg_speed", 50.0),
            "congestion": e.get("congestion", "FREE_FLOW"),
            "has_incident": eid in city_graph.incidents
        })
    return roads
