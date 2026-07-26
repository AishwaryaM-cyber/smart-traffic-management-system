import asyncio
import math
import random
from typing import Dict, List, Optional
from app.ai_engine import city_graph

class VehicleSimulatorEngine:
    """
    Real-Time Multi-Vehicle GPS Simulation Engine.
    Simulates 10-20+ active vehicles moving smoothly along city graph nodes.
    Sends live GPS updates to Socket.IO clients every tick.
    """
    def __init__(self):
        self.vehicles: Dict[str, dict] = {}
        self.is_running = False
        self.sio = None # Set by main.py socket server
        self.step_counter = 0

    def initialize_vehicles(self, count: int = 15):
        self.vehicles.clear()
        node_ids = list(city_graph.nodes_data.keys())
        if len(node_ids) < 2:
            return

        driver_names = [
            "Alex River", "Jordan Lee", "Taylor Smith", "Morgan Vance", "Casey Reed",
            "Sam Miller", "Riley Parker", "Avery Hayes", "Dakota Ross", "Skyler Cole",
            "Quinn Morgan", "Reese Carter", "Peyton Wright", "Emerson Brooks", "Finley Gray"
        ]

        for i in range(count):
            vid = f"V-{101 + i}"
            name = driver_names[i % len(driver_names)]
            origin = random.choice(node_ids)
            dest = random.choice([n for n in node_ids if n != origin])

            # Calculate initial AI route
            route_nodes, cost, _, _ = city_graph.calculate_optimal_stable_route(origin, dest)
            orig_node = city_graph.nodes_data[origin]

            # Register density on first edge
            current_edge_id = None
            if len(route_nodes) >= 2:
                u, v = route_nodes[0], route_nodes[1]
                if city_graph.graph.has_edge(u, v):
                    current_edge_id = city_graph.graph[u][v].get("id")
                    city_graph.update_edge_density(current_edge_id, 1)

            self.vehicles[vid] = {
                "id": vid,
                "driver_name": name,
                "vehicle_type": random.choice(["SEDAN", "SUV", "ELECTRIC", "DELIVERY"]),
                "origin_node_id": origin,
                "destination_node_id": dest,
                "route_nodes": route_nodes,
                "current_node_index": 0,
                "progress_along_edge": 0.0, # 0.0 to 1.0 between current_node and next_node
                "lat": orig_node["lat"],
                "lng": orig_node["lng"],
                "speed_kmh": random.uniform(35.0, 55.0),
                "heading": 90.0,
                "current_edge_id": current_edge_id,
                "status": "EN_ROUTE",
                "reroute_count": 0,
                "last_reroute_reason": None
            }

    def spawn_custom_vehicle(self, origin: str, destination: str) -> dict:
        vid = f"V-{101 + len(self.vehicles)}"
        route_nodes, cost, _, _ = city_graph.calculate_optimal_stable_route(origin, destination)
        orig_node = city_graph.nodes_data[origin]

        veh = {
            "id": vid,
            "driver_name": f"Driver {vid}",
            "vehicle_type": "EMERGENCY" if len(self.vehicles) % 5 == 0 else "SEDAN",
            "origin_node_id": origin,
            "destination_node_id": destination,
            "route_nodes": route_nodes,
            "current_node_index": 0,
            "progress_along_edge": 0.0,
            "lat": orig_node["lat"],
            "lng": orig_node["lng"],
            "speed_kmh": 60.0,
            "heading": 0.0,
            "current_edge_id": None,
            "status": "EN_ROUTE",
            "reroute_count": 0,
            "last_reroute_reason": None
        }
        self.vehicles[vid] = veh
        return veh

    def tick(self) -> Dict[str, dict]:
        """
        Advances all active vehicles by 1 simulation step.
        Calculates smooth linear interpolation of lat/lng along road edges.
        Triggers AI emergency reroute evaluations if incidents exist on path.
        """
        self.step_counter += 1
        node_ids = list(city_graph.nodes_data.keys())

        # Toggle signal timers every 10 ticks
        if self.step_counter % 10 == 0:
            for nid, node in city_graph.nodes_data.items():
                if node.get("has_signal"):
                    node["signal_status"] = "RED" if node["signal_status"] == "GREEN" else "GREEN"

        for vid, v in list(self.vehicles.items()):
            if v["status"] != "EN_ROUTE":
                continue

            r_nodes = v["route_nodes"]
            idx = v["current_node_index"]

            if idx >= len(r_nodes) - 1:
                # Arrived at destination -> pick a new destination
                v["status"] = "ARRIVED"
                # Reset old edge density
                if v["current_edge_id"]:
                    city_graph.update_edge_density(v["current_edge_id"], -1)

                new_dest = random.choice([n for n in node_ids if n != v["destination_node_id"]])
                v["origin_node_id"] = v["destination_node_id"]
                v["destination_node_id"] = new_dest
                v["route_nodes"], _, _, _ = city_graph.calculate_optimal_stable_route(v["origin_node_id"], new_dest)
                v["current_node_index"] = 0
                v["progress_along_edge"] = 0.0
                v["status"] = "EN_ROUTE"
                continue

            curr_n_id = r_nodes[idx]
            next_n_id = r_nodes[idx + 1]

            n1 = city_graph.nodes_data[curr_n_id]
            n2 = city_graph.nodes_data[next_n_id]

            # Check edge speed limit and congestion
            edge_id = None
            if city_graph.graph.has_edge(curr_n_id, next_n_id):
                edge_data = city_graph.graph[curr_n_id][next_n_id]
                edge_id = edge_data.get("id")
                v["speed_kmh"] = max(10.0, edge_data.get("avg_speed", 45.0) + random.uniform(-3, 3))

            # Update current edge tracking
            if v["current_edge_id"] != edge_id:
                if v["current_edge_id"]:
                    city_graph.update_edge_density(v["current_edge_id"], -1)
                v["current_edge_id"] = edge_id
                if edge_id:
                    city_graph.update_edge_density(edge_id, 1)

            # Advance progress along edge (approx 15% per tick)
            speed_factor = max(0.05, min(0.3, (v["speed_kmh"] / 100.0) * 0.25))
            v["progress_along_edge"] += speed_factor

            if v["progress_along_edge"] >= 1.0:
                # Reached next intersection node
                v["current_node_index"] += 1
                v["progress_along_edge"] = 0.0
                v["lat"] = n2["lat"]
                v["lng"] = n2["lng"]
            else:
                # Interpolate coordinate
                prog = v["progress_along_edge"]
                v["lat"] = n1["lat"] + (n2["lat"] - n1["lat"]) * prog
                v["lng"] = n1["lng"] + (n2["lng"] - n1["lng"]) * prog

            # Compute heading bearing angle
            d_lat = n2["lat"] - n1["lat"]
            d_lng = n2["lng"] - n1["lng"]
            v["heading"] = round(math.degrees(math.atan2(d_lng, d_lat)) % 360, 1)

            # AI Emergency Reroute Evaluation: Check if any incident blocks upcoming route
            new_route, new_cost, is_rerouted, reason = city_graph.calculate_optimal_stable_route(
                curr_n_id, v["destination_node_id"], existing_route_nodes=r_nodes[idx:]
            )

            if is_rerouted:
                v["route_nodes"] = r_nodes[:idx] + new_route
                v["reroute_count"] += 1
                v["last_reroute_reason"] = reason

        return self.vehicles

simulation_engine = VehicleSimulatorEngine()
