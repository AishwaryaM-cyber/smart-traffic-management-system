import math
import networkx as nx
from typing import Dict, List, Tuple, Optional

class CityRoadGraph:
    """
    Graph representation of the smart city road network.
    Uses NetworkX DiGraph for bidirectional multi-weighted routing.
    """
    def __init__(self):
        self.graph = nx.DiGraph()
        self.nodes_data: Dict[str, dict] = {}
        self.edges_data: Dict[str, dict] = {}
        self.incidents: Dict[str, dict] = {} # edge_id -> incident details
        self.initialize_default_city_grid()

    def initialize_default_city_grid(self):
        """
        Builds a realistic 4x4 urban grid (16 Intersections, 24 Road Segments)
        with main avenues, ring roads, and secondary bypass paths.
        """
        # Node coordinates centered around NYC Manhattan style grid
        base_lat = 40.7128
        base_lng = -74.0060
        step_lat = 0.005 # ~550m grid
        step_lng = 0.007 # ~580m grid

        # 16 Intersections (N1..N16)
        nodes = []
        for r in range(4):
            for c in range(4):
                node_id = f"N{r*4 + c + 1}"
                lat = base_lat + (r - 1.5) * step_lat
                lng = base_lng + (c - 1.5) * step_lng
                name = f"Intersection {chr(65+r)}{c+1}"
                nodes.append({
                    "id": node_id,
                    "name": name,
                    "lat": lat,
                    "lng": lng,
                    "has_signal": True,
                    "signal_status": "GREEN" if (r+c)%2 == 0 else "RED",
                    "signal_timer_sec": 30
                })

        for n in nodes:
            self.nodes_data[n["id"]] = n
            self.graph.add_node(n["id"], **n)

        # Connect horizontal and vertical road segments (bidirectional)
        edges = []
        road_names_h = ["Grand Avenue", "Broadway", "Market Street", "Parkway Blvd"]
        road_names_v = ["1st Avenue", "2nd Avenue", "3rd Avenue", "4th Avenue"]

        for r in range(4):
            for c in range(4):
                curr_id = f"N{r*4 + c + 1}"
                # Right neighbor
                if c < 3:
                    right_id = f"N{r*4 + (c+1) + 1}"
                    edge_id_1 = f"E_{curr_id}_{right_id}"
                    edge_id_2 = f"E_{right_id}_{curr_id}"
                    dist = self._calc_distance_meters(
                        self.nodes_data[curr_id]["lat"], self.nodes_data[curr_id]["lng"],
                        self.nodes_data[right_id]["lat"], self.nodes_data[right_id]["lng"]
                    )
                    edges.append({
                        "id": edge_id_1, "source": curr_id, "target": right_id,
                        "road_name": road_names_h[r], "length_meters": dist,
                        "speed_limit": 50.0, "capacity": 10, "density": 0, "avg_speed": 50.0,
                        "congestion": "FREE_FLOW"
                    })
                    edges.append({
                        "id": edge_id_2, "source": right_id, "target": curr_id,
                        "road_name": road_names_h[r] + " (West)", "length_meters": dist,
                        "speed_limit": 50.0, "capacity": 10, "density": 0, "avg_speed": 50.0,
                        "congestion": "FREE_FLOW"
                    })

                # Down neighbor
                if r < 3:
                    down_id = f"N{(r+1)*4 + c + 1}"
                    edge_id_1 = f"E_{curr_id}_{down_id}"
                    edge_id_2 = f"E_{down_id}_{curr_id}"
                    dist = self._calc_distance_meters(
                        self.nodes_data[curr_id]["lat"], self.nodes_data[curr_id]["lng"],
                        self.nodes_data[down_id]["lat"], self.nodes_data[down_id]["lng"]
                    )
                    edges.append({
                        "id": edge_id_1, "source": curr_id, "target": down_id,
                        "road_name": road_names_v[c], "length_meters": dist,
                        "speed_limit": 60.0, "capacity": 12, "density": 0, "avg_speed": 60.0,
                        "congestion": "FREE_FLOW"
                    })
                    edges.append({
                        "id": edge_id_2, "source": down_id, "target": curr_id,
                        "road_name": road_names_v[c] + " (North)", "length_meters": dist,
                        "speed_limit": 60.0, "capacity": 12, "density": 0, "avg_speed": 60.0,
                        "congestion": "FREE_FLOW"
                    })

        for e in edges:
            self.edges_data[e["id"]] = e
            self.graph.add_edge(e["source"], e["target"], weight=e["length_meters"], **e)

    def _calc_distance_meters(self, lat1, lng1, lat2, lng2) -> float:
        R = 6371000 # Earth radius meters
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlng/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return R * c

    def update_edge_density(self, edge_id: str, delta: int):
        if edge_id in self.edges_data:
            e = self.edges_data[edge_id]
            e["density"] = max(0, e["density"] + delta)
            cap = max(1, e["capacity"])
            ratio = e["density"] / cap

            if ratio < 0.5:
                e["congestion"] = "FREE_FLOW"
                e["avg_speed"] = e["speed_limit"]
            elif ratio < 0.9:
                e["congestion"] = "MODERATE"
                e["avg_speed"] = e["speed_limit"] * 0.6
            else:
                e["congestion"] = "CONGESTED"
                e["avg_speed"] = e["speed_limit"] * 0.25

            # Update NetworkX edge attribute
            if self.graph.has_edge(e["source"], e["target"]):
                self.graph[e["source"]][e["target"]]["density"] = e["density"]
                self.graph[e["source"]][e["target"]]["congestion"] = e["congestion"]

    def add_incident(self, incident_id: str, road_segment_id: str, inc_type: str, severity: str = "HIGH"):
        self.incidents[road_segment_id] = {
            "id": incident_id,
            "road_segment_id": road_segment_id,
            "type": inc_type,
            "severity": severity
        }
        if road_segment_id in self.edges_data:
            e = self.edges_data[road_segment_id]
            e["congestion"] = "CLOSED" if inc_type in ["ROAD_CLOSURE", "ACCIDENT"] else "CONGESTED"
            if self.graph.has_edge(e["source"], e["target"]):
                self.graph[e["source"]][e["target"]]["congestion"] = e["congestion"]

    def clear_incident(self, road_segment_id: str):
        if road_segment_id in self.incidents:
            del self.incidents[road_segment_id]
        if road_segment_id in self.edges_data:
            self.update_edge_density(road_segment_id, 0)

    def calculate_edge_cost(self, u: str, v: str, edge_attr: dict, alpha: float = 1.8, incident_penalty: float = 50000.0) -> float:
        """
        Multi-objective cost function:
        Distance * (1 + alpha * (Density / Capacity)^2) + Incident Penalty + Signal Delay
        """
        edge_id = edge_attr.get("id", "")
        base_len = edge_attr.get("length_meters", 500.0)
        density = edge_attr.get("density", 0)
        capacity = max(1, edge_attr.get("capacity", 10))

        # Check for incident block
        if edge_id in self.incidents or edge_attr.get("congestion") == "CLOSED":
            return base_len + incident_penalty

        # Non-linear congestion penalty (Social Load Balancing)
        load_ratio = density / capacity
        congestion_multiplier = 1.0 + alpha * (load_ratio ** 2)

        # Signal status penalty
        target_node = self.nodes_data.get(v, {})
        signal_delay = 0.0
        if target_node.get("has_signal") and target_node.get("signal_status") == "RED":
            signal_delay = 150.0 # 150m equivalent cost delay

        return (base_len * congestion_multiplier) + signal_delay

    def calculate_optimal_stable_route(
        self,
        origin: str,
        destination: str,
        existing_route_nodes: Optional[List[str]] = None,
        stability_threshold: float = 2.2
    ) -> Tuple[List[str], float, bool, str]:
        """
        Calculates the best route using dynamic AI load balancing.
        If existing_route_nodes is provided, evaluates stability threshold:
        Re-routes ONLY if the new route cost is significantly lower or if an emergency blocks current path.
        Returns: (route_nodes, total_cost, is_rerouted, reroute_reason)
        """
        if origin not in self.graph or destination not in self.graph:
            return ([origin], 0.0, False, "Invalid origin or destination")

        if origin == destination:
            return ([origin], 0.0, False, "Origin is destination")

        # Custom Dijkstra weight function using calculate_edge_cost
        def weight_fn(u, v, d):
            return self.calculate_edge_cost(u, v, d)

        try:
            new_path = nx.dijkstra_path(self.graph, origin, destination, weight=weight_fn)
            new_cost = nx.dijkstra_path_length(self.graph, origin, destination, weight=weight_fn)
        except nx.NetworkXNoPath:
            return ([origin], 999999.0, False, "No available route path")

        # If vehicle already has a locked route, test stability lock
        if existing_route_nodes and len(existing_route_nodes) >= 2:
            # Check if existing route has an emergency block (Accident or Road Closure)
            has_emergency = False
            emergency_reason = ""
            current_cost = 0.0

            for i in range(len(existing_route_nodes) - 1):
                u = existing_route_nodes[i]
                v = existing_route_nodes[i+1]
                if self.graph.has_edge(u, v):
                    edge_data = self.graph[u][v]
                    cost = weight_fn(u, v, edge_data)
                    current_cost += cost
                    if cost >= 40000.0: # Emergency incident penalty trigger
                        has_emergency = True
                        edge_id = edge_data.get("id")
                        inc = self.incidents.get(edge_id, {})
                        emergency_reason = f"Emergency: {inc.get('type', 'ACCIDENT')} on {edge_data.get('road_name', 'road')}"
                        break
                else:
                    has_emergency = True
                    emergency_reason = "Road segment severed"
                    break

            if has_emergency:
                # Force emergency reroute
                return (new_path, new_cost, True, emergency_reason)

            # Route Stability Lock Check: Avoid minor jitter rerouting
            cost_improvement_ratio = current_cost / max(1.0, new_cost)
            if cost_improvement_ratio > stability_threshold:
                return (new_path, new_cost, True, f"Significant congestion shift (Cost Delta {cost_improvement_ratio:.1f}x)")
            else:
                # Maintain locked route for driver stability
                return (existing_route_nodes, current_cost, False, "Route locked for driver stability")

        return (new_path, new_cost, False, "Initial route assigned")

# Global singleton city graph instance
city_graph = CityRoadGraph()
