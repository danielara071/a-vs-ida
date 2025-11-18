"""
IDA* (Iterative Deepening A*) Search Algorithm for Supply Chain Route Optimization
"""

from typing import List, Tuple, Optional
from graph_model import LogisticsGraph


class IDAStar:
    """IDA* search algorithm implementation."""
    
    def __init__(self, graph: LogisticsGraph):
        """
        Initialize IDA* search.
        
        Args:
            graph: The logistics network graph
        """
        self.graph = graph
        self.nodes_explored = 0
    
    def search(self, start: int, goal: int) -> Tuple[Optional[List[int]], float, int]:
        """
        Perform IDA* search to find optimal path from start to goal.
        
        Args:
            start: Starting node ID
            goal: Goal node ID
            
        Returns:
            Tuple of (path, total_cost, nodes_explored)
            path: List of node IDs from start to goal, or None if no path exists
            total_cost: Total cost of the path
            nodes_explored: Number of nodes explored during search
        """
        self.nodes_explored = 0
        
        # Initial threshold is the heuristic from start to goal
        threshold = self.heuristic(start, goal)
        
        # Iteratively increase threshold until path is found
        max_iterations = 1000  # Safety limit
        iteration = 0
        
        while iteration < max_iterations:
            result = self._depth_limited_search(start, goal, threshold, [start], 0)
            
            if result[0] is not None:  # Path found
                path, cost = result
                return path, cost, self.nodes_explored
            elif result[1] == float('inf'):  # No path exists
                return None, float('inf'), self.nodes_explored
            else:  # Update threshold and continue
                threshold = result[1]
            
            iteration += 1
        
        # Max iterations reached
        return None, float('inf'), self.nodes_explored
    
    def _depth_limited_search(self, current: int, goal: int, threshold: float, 
                              path: List[int], g_score: float) -> Tuple[Optional[List[int]], float]:
        """
        Depth-limited search with threshold.
        
        Args:
            current: Current node ID
            goal: Goal node ID
            threshold: Maximum f-score threshold
            path: Current path from start
            g_score: Current g-score (cost from start)
            
        Returns:
            Tuple of (path, next_threshold)
            If path found: (path, cost)
            If threshold exceeded: (None, min_f_score)
            If no path: (None, inf)
        """
        self.nodes_explored += 1
        
        h_score = self.heuristic(current, goal)
        f_score = g_score + h_score
        
        # If threshold exceeded, return minimum f-score found
        if f_score > threshold:
            return None, f_score
        
        # Check if we've reached the goal
        if current == goal:
            return path, g_score
        
        # Find minimum threshold from all neighbors
        min_threshold = float('inf')
        
        # Explore neighbors
        for neighbor, edge_cost in self.graph.get_neighbors(current):
            # Avoid cycles
            if neighbor in path:
                continue
            
            new_g = g_score + edge_cost
            new_path = path + [neighbor]
            
            result = self._depth_limited_search(neighbor, goal, threshold, new_path, new_g)
            
            if result[0] is not None:  # Path found
                return result
            elif result[1] < min_threshold:
                min_threshold = result[1]
        
        return None, min_threshold
    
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

