import os
from src.graph import Graph
from src.algorithms import bfs, dfs, dijkstra

def run_tests():
    print("=== Intelligent Route Planner Test Runner ===")
    
    # 1. Load Graph
    json_path = os.path.join("data", "city_map.json")
    if not os.path.exists(json_path):
        json_path = "data/city_map.json"
        
    print(f"Loading graph from: {json_path}")
    graph = Graph()
    graph.load_from_json(json_path)
    
    print(f"Graph loaded successfully.")
    print(f"Total nodes: {len(graph.nodes)}")
    print(f"Total connections: {sum(len(neighbors) for neighbors in graph.adjacency_list.values()) // 2}")
    
    # 2. Test BFS
    print("\nTesting BFS (Central Station 'A' -> Airport 'E'):")
    res_bfs = bfs(graph, "A", "E")
    print(f"BFS Path: {res_bfs['path']}")
    print(f"BFS Cost (distance): {res_bfs['cost']} km")
    print(f"BFS Steps: {len(res_bfs['steps'])}")
    assert len(res_bfs['path']) > 0, "BFS failed to find a path"
    
    # 3. Test DFS
    print("\nTesting DFS (Central Station 'A' -> Airport 'E'):")
    res_dfs = dfs(graph, "A", "E")
    print(f"DFS Path: {res_dfs['path']}")
    print(f"DFS Cost (distance): {res_dfs['cost']} km")
    print(f"DFS Steps: {len(res_dfs['steps'])}")
    assert len(res_dfs['path']) > 0, "DFS failed to find a path"
    
    # 4. Test Dijkstra
    print("\nTesting Dijkstra - Distance (Central Station 'A' -> Airport 'E'):")
    res_dijkstra_dist = dijkstra(graph, "A", "E", "distance")
    print(f"Dijkstra (Dist) Path: {res_dijkstra_dist['path']}")
    print(f"Dijkstra (Dist) Cost: {res_dijkstra_dist['cost']} km")
    print(f"Dijkstra (Dist) Steps: {len(res_dijkstra_dist['steps'])}")
    assert len(res_dijkstra_dist['path']) > 0, "Dijkstra (Distance) failed to find a path"
    
    print("\nTesting Dijkstra - Time (Central Station 'A' -> Airport 'E'):")
    res_dijkstra_time = dijkstra(graph, "A", "E", "time")
    print(f"Dijkstra (Time) Path: {res_dijkstra_time['path']}")
    print(f"Dijkstra (Time) Travel Time: {res_dijkstra_time['cost']*60:.1f} mins")
    assert len(res_dijkstra_time['path']) > 0, "Dijkstra (Time) failed to find a path"
    
    print("\nTesting Dijkstra - Cost (Central Station 'A' -> Airport 'E'):")
    res_dijkstra_cost = dijkstra(graph, "A", "E", "cost")
    print(f"Dijkstra (Cost) Path: {res_dijkstra_cost['path']}")
    print(f"Dijkstra (Cost) Blended Cost: {res_dijkstra_cost['cost']:.2f}")
    assert len(res_dijkstra_cost['path']) > 0, "Dijkstra (Cost) failed to find a path"
    
    print("\n=== All Tests Passed Successfully ===")

if __name__ == "__main__":
    run_tests()
