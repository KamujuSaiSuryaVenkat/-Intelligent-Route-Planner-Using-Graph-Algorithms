import heapq
from typing import Dict, List, Tuple, Any, Set, Optional
from src.graph import Graph

def reconstruct_path(parent_map: Dict[str, Optional[str]], start: str, end: str) -> List[str]:
    """
    Backtracks from target (end) to source (start) using the parent map to rebuild the final route.
    """
    path = []
    current = end
    while current is not None:
        path.append(current)
        current = parent_map[current]
    path.reverse()
    
    # Verify we actually reached the start
    if path[0] == start:
        return path
    return []

def bfs(graph: Graph, start: str, end: str) -> Dict[str, Any]:
    """
    Breadth-First Search (BFS) finds the path with the minimum number of edges (unweighted shortest path).
    Returns path, cost (distance), visited order, and steps.
    """
    visited_order = []
    parent_map: Dict[str, Optional[str]] = {start: None}
    queue = [start]
    visited: Set[str] = {start}
    
    steps = [] # Track actions for visualization
    
    steps.append({
        "action": "initialize",
        "queue": list(queue),
        "visited": list(visited),
        "message": f"Initialized BFS queue with start node: {graph.nodes[start]['name']}"
    })
    
    found = False
    while queue:
        current = queue.pop(0)
        visited_order.append(current)
        
        steps.append({
            "action": "pop",
            "current": current,
            "queue": list(queue),
            "visited_order": list(visited_order),
            "message": f"Popped {graph.nodes[current]['name']} from queue."
        })
        
        if current == end:
            found = True
            steps.append({
                "action": "destination_reached",
                "current": current,
                "message": "Destination reached!"
            })
            break
            
        for neighbor, edge_data in graph.get_neighbors(current):
            if neighbor not in visited:
                visited.add(neighbor)
                parent_map[neighbor] = current
                queue.append(neighbor)
                
                steps.append({
                    "action": "visit_neighbor",
                    "current": current,
                    "neighbor": neighbor,
                    "queue": list(queue),
                    "visited": list(visited),
                    "message": f"Discovered neighbor {graph.nodes[neighbor]['name']} and added to queue."
                })
                
    path = reconstruct_path(parent_map, start, end) if found else []
    
    # Calculate path cost (by distance metric)
    total_cost = 0.0
    if path:
        for i in range(len(path) - 1):
            total_cost += graph.calculate_weight(path[i], path[i+1], "distance")
            
    return {
        "path": path,
        "cost": total_cost,
        "visited_order": visited_order,
        "steps": steps
    }

def dfs(graph: Graph, start: str, end: str) -> Dict[str, Any]:
    """
    Depth-First Search (DFS) searches deep along branch connections before backtracking.
    Returns path, cost (distance), visited order, and steps.
    """
    visited_order = []
    parent_map: Dict[str, Optional[str]] = {start: None}
    stack = [start]
    visited: Set[str] = set()
    
    steps = []
    
    steps.append({
        "action": "initialize",
        "stack": list(stack),
        "visited": list(visited),
        "message": f"Initialized DFS stack with start node: {graph.nodes[start]['name']}"
    })
    
    found = False
    while stack:
        current = stack.pop()
        
        if current in visited:
            continue
            
        visited.add(current)
        visited_order.append(current)
        
        steps.append({
            "action": "pop",
            "current": current,
            "stack": list(stack),
            "visited_order": list(visited_order),
            "message": f"Popped {graph.nodes[current]['name']} from stack and marked as visited."
        })
        
        if current == end:
            found = True
            steps.append({
                "action": "destination_reached",
                "current": current,
                "message": "Destination reached!"
            })
            break
            
        # Reverse neighbor order to explore left-to-right matching intuitive visual representations
        neighbors = graph.get_neighbors(current)
        for neighbor, _ in reversed(neighbors):
            if neighbor not in visited:
                parent_map[neighbor] = current
                stack.append(neighbor)
                
                steps.append({
                    "action": "push_neighbor",
                    "current": current,
                    "neighbor": neighbor,
                    "stack": list(stack),
                    "message": f"Pushed neighbor {graph.nodes[neighbor]['name']} to stack."
                })
                
    path = reconstruct_path(parent_map, start, end) if found else []
    
    total_cost = 0.0
    if path:
        for i in range(len(path) - 1):
            total_cost += graph.calculate_weight(path[i], path[i+1], "distance")
            
    return {
        "path": path,
        "cost": total_cost,
        "visited_order": visited_order,
        "steps": steps
    }

def dijkstra(graph: Graph, start: str, end: str, metric: str = "distance") -> Dict[str, Any]:
    """
    Dijkstra's Algorithm finds the shortest path on a weighted graph using a Min-Heap (Priority Queue).
    Dynamic weights: 'distance', 'time', or 'cost'.
    Returns path, cost (according to metric), visited order, and steps.
    """
    # Min-Heap stores elements of type: (cost, node_id)
    # The heap automatically maintains the minimum element at index 0.
    min_heap: List[Tuple[float, str]] = []
    heapq.heappush(min_heap, (0.0, start))
    
    distances: Dict[str, float] = {node: float('inf') for node in graph.nodes}
    distances[start] = 0.0
    
    parent_map: Dict[str, Optional[str]] = {node: None for node in graph.nodes}
    visited_order = []
    visited: Set[str] = set()
    
    steps = []
    
    steps.append({
        "action": "initialize",
        "distances": dict(distances),
        "heap": list(min_heap),
        "message": f"Initialized Dijkstra's algorithm. Cost to start node is 0."
    })
    
    found = False
    while min_heap:
        current_dist, current = heapq.heappop(min_heap)
        
        # If we already found a shorter way to process 'current', skip it.
        if current in visited:
            continue
            
        visited.add(current)
        visited_order.append(current)
        
        steps.append({
            "action": "pop",
            "current": current,
            "current_cost": current_dist,
            "heap": list(min_heap),
            "visited_order": list(visited_order),
            "message": f"Popped {graph.nodes[current]['name']} with current accumulated cost {current_dist:.2f}."
        })
        
        if current == end:
            found = True
            steps.append({
                "action": "destination_reached",
                "current": current,
                "message": f"Destination reached with optimal cost {current_dist:.2f}!"
            })
            break
            
        for neighbor, road in graph.get_neighbors(current):
            if neighbor in visited:
                continue
                
            weight = graph.calculate_weight(current, neighbor, metric)
            new_dist = current_dist + weight
            
            # Relaxation Step
            if new_dist < distances[neighbor]:
                old_dist = distances[neighbor]
                distances[neighbor] = new_dist
                parent_map[neighbor] = current
                heapq.heappush(min_heap, (new_dist, neighbor))
                
                steps.append({
                    "action": "relax",
                    "current": current,
                    "neighbor": neighbor,
                    "old_cost": old_dist,
                    "new_cost": new_dist,
                    "heap": list(min_heap),
                    "message": f"Relaxed road to {graph.nodes[neighbor]['name']}: cost reduced from {old_dist} to {new_dist:.2f}. Added to min-heap."
                })
                
    path = reconstruct_path(parent_map, start, end) if found else []
    final_cost = distances[end] if found else float('inf')
    
    return {
        "path": path,
        "cost": final_cost,
        "visited_order": visited_order,
        "steps": steps,
        "distances": distances
    }
