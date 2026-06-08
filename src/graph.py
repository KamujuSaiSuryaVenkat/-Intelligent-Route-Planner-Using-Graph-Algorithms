import json
from typing import Dict, List, Tuple, Any, Optional

class Graph:
    """
    Represents a weighted, undirected graph representing a city road network.
    Uses an Adjacency List for space efficiency and fast neighbor queries.
    """
    def __init__(self) -> None:
        # Map of node_id -> node_metadata (dictionary of name, coordinates x/y, description)
        self.nodes: Dict[str, Dict[str, Any]] = {}
        
        # Adjacency List: Map of node_id -> List of Tuples (neighbor_id, weight_dict)
        # where weight_dict contains keys like 'distance', 'speed_limit', 'traffic_factor', 'name'
        self.adjacency_list: Dict[str, List[Tuple[str, Dict[str, Any]]]] = {}

    def add_node(self, node_id: str, name: str, x: float, y: float, description: str = "") -> None:
        """
        Adds a vertex (landmark/location) to the graph.
        """
        if node_id not in self.nodes:
            self.nodes[node_id] = {
                "name": name,
                "x": x,
                "y": y,
                "description": description
            }
            self.adjacency_list[node_id] = []

    def add_edge(self, source: str, target: str, distance: float, speed_limit: float, traffic_factor: float, road_name: str) -> None:
        """
        Adds an undirected, weighted edge (road) between source and target locations.
        """
        # Ensure both nodes exist
        if source not in self.nodes or target not in self.nodes:
            raise ValueError(f"Both nodes {source} and {target} must exist in the graph before adding an edge.")
        
        edge_data = {
            "distance": distance,
            "speed_limit": speed_limit,
            "traffic_factor": traffic_factor,
            "road_name": road_name
        }
        
        # Check if the edge already exists to prevent duplicate paths
        # If it does, we can update or ignore; we'll append for this multi-graph/standard graph.
        # Since this is an undirected graph, we add connection in both directions (source -> target and target -> source)
        if not self._edge_exists(source, target):
            self.adjacency_list[source].append((target, edge_data))
            self.adjacency_list[target].append((source, edge_data))

    def _edge_exists(self, u: str, v: str) -> bool:
        """
        Helper method to check if an edge exists between u and v.
        """
        for neighbor, _ in self.adjacency_list.get(u, []):
            if neighbor == v:
                return True
        return False

    def get_neighbors(self, node_id: str) -> List[Tuple[str, Dict[str, Any]]]:
        """
        Returns the list of neighbors for a given node, along with the road properties.
        """
        return self.adjacency_list.get(node_id, [])

    def get_node_details(self, node_id: str) -> Optional[Dict[str, Any]]:
        """
        Returns the metadata dictionary of a specific location.
        """
        return self.nodes.get(node_id)

    def get_road_details(self, u: str, v: str) -> Optional[Dict[str, Any]]:
        """
        Returns details of the road connecting u and v, if it exists.
        """
        for neighbor, edge_data in self.adjacency_list.get(u, []):
            if neighbor == v:
                return edge_data
        return None

    def load_from_json(self, json_path: str) -> None:
        """
        Loads the graph structure directly from a standardized JSON file format.
        """
        with open(json_path, 'r') as file:
            data = json.load(file)
            
        for node in data.get("nodes", []):
            self.add_node(
                node_id=node["id"],
                name=node["name"],
                x=node["x"],
                y=node["y"],
                description=node.get("description", "")
            )
            
        for edge in data.get("edges", []):
            self.add_edge(
                source=edge["source"],
                target=edge["target"],
                distance=edge["distance"],
                speed_limit=edge["speed_limit"],
                traffic_factor=edge["traffic_factor"],
                road_name=edge["name"]
            )

    def calculate_weight(self, source: str, target: str, metric: str = "distance") -> float:
        """
        Calculates edge weight dynamically based on selected routing strategy:
        - 'distance': Returns the physical road length (km).
        - 'time': Calculates travel time in hours: distance / (speed_limit / traffic_factor).
        - 'cost': A blended function of distance and traffic delay.
        """
        road = self.get_road_details(source, target)
        if not road:
            return float('inf')
        
        dist = road["distance"]
        speed = road["speed_limit"]
        traffic = road["traffic_factor"]
        
        if metric == "distance":
            return dist
        elif metric == "time":
            # Travel Time (hours) = Distance (km) / Effective Speed (km/h)
            # Effective Speed = Max Speed / Traffic Factor
            # e.g., speed of 60 km/h with traffic_factor 2.0 drops effective speed to 30 km/h.
            effective_speed = speed / traffic
            return dist / effective_speed
        elif metric == "cost":
            # Blended Cost = Distance + 2.0 * Traffic Delay factor
            return dist * (1.0 + (traffic - 1.0) * 1.5)
        else:
            return dist
