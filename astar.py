"""
A* Search Algorithm for Supply Chain Route Optimization
"""

import heapq
from typing import List, Tuple, Optional, Dict
from graph_model import LogisticsGraph


class AStar:
    """A* search algorithm implementation."""
    
    def __init__(self, graph: LogisticsGraph):
        """
        Initialize A* search.
        
        Args:
            graph: The logistics network graph
        """
        self.graph = graph
    
    def search(self, start: int, goal: int) -> Tuple[Optional[List[int]], float, int]:
        """
        Perform A* search to find optimal path from start to goal.
        
        Args:
            start: Starting node ID
            goal: Goal node ID
            
        Returns:
            Tuple of (path, total_cost, nodes_explored)
            path: List of node IDs from start to goal, or None if no path exists
            total_cost: Total cost of the path
            nodes_explored: Number of nodes explored during search
        """
        # Priority queue: (f_score, g_score, node, path)
        open_set = [(0, 0, start, [start])]
        heapq.heapify(open_set)
        
        # Track best g_score for each node
        g_scores: Dict[int, float] = {start: 0}
        
        # Track visited nodes
        closed_set = set()
        
        nodes_explored = 0
        
        while open_set:
            f_score, g_score, current, path = heapq.heappop(open_set)
            
            # Skip if we've found a better path to this node
            if current in closed_set:
                continue
            
            nodes_explored += 1
            closed_set.add(current)
            
            # Check if we've reached the goal
            if current == goal:
                return path, g_score, nodes_explored
            
            # Explore neighbors
            for neighbor, edge_cost in self.graph.get_neighbors(current):
                if neighbor in closed_set:
                    continue
                
                tentative_g = g_score + edge_cost
                
                # If we found a better path to this neighbor
                if neighbor not in g_scores or tentative_g < g_scores[neighbor]:
                    g_scores[neighbor] = tentative_g
                    h_score = self.heuristic(neighbor, goal)
                    f_score = tentative_g + h_score
                    
                    new_path = path + [neighbor]
                    heapq.heappush(open_set, (f_score, tentative_g, neighbor, new_path))
        
        # No path found
        return None, float('inf'), nodes_explored
    
    def heuristic(self, node: int, goal: int) -> float:
        """
        Admissible heuristic: Euclidean distance.
        
        Args:
            node: Current node ID
            goal: Goal node ID
            
        Returns:
            Estimated cost from node to goal
        """
        return self.graph.euclidean_distance(node, goal)
    
    def get_path_cost(self, path: List[int]) -> float:
        """Calculate total cost of a path."""
        if len(path) < 2:
            return 0.0
        
        total_cost = 0.0
        for i in range(len(path) - 1):
            from_node = path[i]
            to_node = path[i + 1]
            
            # Find edge cost
            for neighbor, cost in self.graph.get_neighbors(from_node):
                if neighbor == to_node:
                    total_cost += cost
                    break
        
        return total_cost

