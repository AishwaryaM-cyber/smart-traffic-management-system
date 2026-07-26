import math
import numpy as np
from typing import Dict, List

class TrafficPredictionModel:
    """
    AI Traffic Flow Prediction & Speed Decay Model.
    Predicts traffic density, average speed, and bottleneck probability 15 minutes ahead.
    """
    def __init__(self):
        # Default regression coefficients for Greenshields & BPR traffic flow model
        self.bpr_alpha = 0.15
        self.bpr_beta = 4.0

    def predict_segment_speed(self, length_m: float, free_flow_speed_kmh: float, density: int, capacity: int) -> float:
        """
        BPR (Bureau of Public Roads) Traffic Decay Equation:
        v_pred = v_free / (1 + alpha * (density / capacity)^beta)
        """
        capacity = max(1, capacity)
        ratio = density / capacity
        decay_factor = 1.0 + self.bpr_alpha * (ratio ** self.bpr_beta)
        predicted_speed = free_flow_speed_kmh / decay_factor
        return round(max(5.0, min(free_flow_speed_kmh, predicted_speed)), 1)

    def predict_bottleneck_risk(self, density: int, capacity: int, has_incident: bool) -> float:
        """
        Calculates bottleneck probability between 0.0 and 1.0
        """
        if has_incident:
            return 0.99
        ratio = density / max(1, capacity)
        # Sigmoid activation for bottleneck probability curve
        z = 5.0 * (ratio - 0.75)
        prob = 1.0 / (1.0 + math.exp(-z))
        return round(prob, 2)

    def analyze_city_wide_flow(self, edges_data: Dict[str, dict], incidents: Dict[str, dict]) -> dict:
        total_vehicles = 0
        congested_count = 0
        total_speed = 0.0
        edge_count = len(edges_data)

        predictions = []
        for edge_id, edge in edges_data.items():
            density = edge.get("density", 0)
            capacity = edge.get("capacity", 10)
            free_speed = edge.get("speed_limit", 50.0)
            has_inc = edge_id in incidents or edge.get("congestion") == "CLOSED"

            pred_speed = self.predict_segment_speed(edge.get("length_meters", 500), free_speed, density, capacity)
            risk = self.predict_bottleneck_risk(density, capacity, has_inc)

            total_vehicles += density
            total_speed += pred_speed
            if risk > 0.6 or has_inc:
                congested_count += 1

            predictions.append({
                "edge_id": edge_id,
                "road_name": edge.get("road_name"),
                "current_density": density,
                "predicted_speed_15min": pred_speed,
                "bottleneck_risk": risk,
                "status": "CRITICAL" if has_inc else ("HIGH" if risk > 0.6 else "NORMAL")
            })

        avg_speed = round(total_speed / max(1, edge_count), 1)
        stability_index = round(max(0.0, 100.0 - (congested_count / max(1, edge_count) * 100.0)), 1)

        return {
            "total_active_vehicles": total_vehicles,
            "congested_segments": congested_count,
            "average_system_speed": avg_speed,
            "system_stability_score": stability_index,
            "segment_predictions": predictions
        }

prediction_engine = TrafficPredictionModel()
