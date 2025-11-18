"""
Logistics Network Graph Model
Represents a weighted directed graph for supply chain route optimization.
"""

import random
import math
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class Node:
    """Represents a node in the logistics network."""
    id: int
    x: float  # x coordinate for Euclidean distance calculation
    y: float  # y coordinate for Euclidean distance calculation
    node_type: str  # 'distribution_center', 'supplier', or 'retailer'


class LogisticsGraph:
    """Weighted directed graph representing a logistics network."""
    
    def __init__(self, num_nodes: int = 50, seed: Optional[int] = None):
        """
        Initialize a logistics network graph.
        
        Args:
            num_nodes: Number of nodes in the network
            seed: Random seed for reproducibility
        """
        self.num_nodes = num_nodes
        self.nodes: Dict[int, Node] = {}
        self.edges: Dict[int, List[Tuple[int, float]]] = {}  # node_id -> [(neighbor_id, cost), ...]
        self.random = random.Random(seed)
        self._generate_network()
    
    def _generate_network(self):
        """Generate a random logistics network."""
        # Create nodes with random positions
        node_types = ['distribution_center', 'supplier', 'retailer']
        type_weights = [0.2, 0.3, 0.5]  # Distribution of node types
        
        for i in range(self.num_nodes):
            node_type = self.random.choices(node_types, weights=type_weights)[0]
            x = self.random.uniform(0, 100)
            y = self.random.uniform(0, 100)
            self.nodes[i] = Node(i, x, y, node_type)
            self.edges[i] = []
        
        # Create edges with variable costs
        # Each node connects to 20-40% of other nodes
        avg_connections = int(self.num_nodes * 0.3)
        
        for i in range(self.num_nodes):
            num_connections = self.random.randint(
                max(1, avg_connections - 5),
                min(self.num_nodes - 1, avg_connections + 5)
            )
            
            # Prefer connections to different node types
            possible_targets = [j for j in range(self.num_nodes) if j != i]
            self.random.shuffle(possible_targets)
            
            for j in possible_targets[:num_connections]:
                cost = self._calculate_edge_cost(i, j)
                self.edges[i].append((j, cost))
    
    def _calculate_edge_cost(self, from_node: int, to_node: int) -> float:
        """
        Calculate edge cost based on distance, congestion, and tariffs.
        
        Args:
            from_node: Source node ID
            to_node: Target node ID
            
        Returns:
            Total cost for the edge
        """
        # Base distance cost (Euclidean distance)
        n1 = self.nodes[from_node]
        n2 = self.nodes[to_node]
        distance = math.sqrt((n1.x - n2.x)**2 + (n1.y - n2.y)**2)
        
        # Congestion factor (0.8 to 1.5 multiplier)
        congestion = self.random.uniform(0.8, 1.5)
        
        # Tariff factor based on node types (crossing boundaries costs more)
        tariff = 1.0
        if n1.node_type != n2.node_type:
            tariff = self.random.uniform(1.1, 1.8)
        
        # Total cost
        cost = distance * congestion * tariff
        
        return round(cost, 2)
    
    def get_neighbors(self, node_id: int) -> List[Tuple[int, float]]:
        """Get all neighbors and their edge costs for a given node."""
        return self.edges.get(node_id, [])
    
    def get_node(self, node_id: int) -> Optional[Node]:
        """Get node by ID."""
        return self.nodes.get(node_id)
    
    def euclidean_distance(self, node1_id: int, node2_id: int) -> float:
        """Calculate Euclidean distance between two nodes."""
        n1 = self.nodes[node1_id]
        n2 = self.nodes[node2_id]
        return math.sqrt((n1.x - n2.x)**2 + (n1.y - n2.y)**2)
    
    def update_edge_cost(self, from_node: int, to_node: int, new_cost: float):
        """Update edge cost (for simulating dynamic costs)."""
        if from_node in self.edges:
            for i, (neighbor, _) in enumerate(self.edges[from_node]):
                if neighbor == to_node:
                    self.edges[from_node][i] = (neighbor, new_cost)
                    break
    
    def get_all_nodes(self) -> List[int]:
        """Get list of all node IDs."""
        return list(self.nodes.keys())
    
    def has_edge(self, from_node: int, to_node: int) -> bool:
        """Check if an edge exists."""
        return any(neighbor == to_node for neighbor, _ in self.edges.get(from_node, []))

