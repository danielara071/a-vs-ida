"""
Genetic Algorithm for Supply Chain Route Optimization
Bioinspired baseline algorithm for comparison.
"""

import random
from typing import List, Tuple, Optional, Dict
from graph_model import LogisticsGraph


class GeneticAlgorithm:
    """Genetic Algorithm implementation for route optimization."""
    
    def __init__(self, graph: LogisticsGraph, population_size: int = 50, 
                 max_generations: int = 100, mutation_rate: float = 0.1,
                 crossover_rate: float = 0.8, seed: Optional[int] = None):
        """
        Initialize Genetic Algorithm.
        
        Args:
            graph: The logistics network graph
            population_size: Size of the population
            max_generations: Maximum number of generations
            mutation_rate: Probability of mutation
            crossover_rate: Probability of crossover
            seed: Random seed for reproducibility
        """
        self.graph = graph
        self.population_size = population_size
        self.max_generations = max_generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.random = random.Random(seed)
        self.nodes_explored = 0
    
    def search(self, start: int, goal: int) -> Tuple[Optional[List[int]], float, int]:
        """
        Perform genetic algorithm search to find path from start to goal.
        
        Args:
            start: Starting node ID
            goal: Goal node ID
            
        Returns:
            Tuple of (path, total_cost, nodes_explored)
        """
        self.nodes_explored = 0
        
        # Initialize population with random paths
        population = self._initialize_population(start, goal)
        
        best_path = None
        best_cost = float('inf')
        
        for generation in range(self.max_generations):
            # Evaluate fitness
            fitness_scores = [self._fitness(path, goal) for path in population]
            
            # Track best solution
            for i, (path, cost) in enumerate(fitness_scores):
                if cost < best_cost and path[-1] == goal:
                    best_cost = cost
                    best_path = path.copy()
            
            # Selection, crossover, and mutation
            new_population = []
            
            # Elitism: keep best solution
            if best_path:
                new_population.append(best_path.copy())
            
            # Generate new population
            while len(new_population) < self.population_size:
                # Selection (tournament selection)
                parent1 = self._tournament_selection(population, fitness_scores)
                parent2 = self._tournament_selection(population, fitness_scores)
                
                # Crossover
                if self.random.random() < self.crossover_rate:
                    child1, child2 = self._crossover(parent1, parent2, start, goal)
                else:
                    child1, child2 = parent1.copy(), parent2.copy()
                
                # Mutation
                if self.random.random() < self.mutation_rate:
                    child1 = self._mutate(child1, start, goal)
                if self.random.random() < self.mutation_rate:
                    child2 = self._mutate(child2, start, goal)
                
                new_population.extend([child1, child2])
            
            # Trim to population size
            population = new_population[:self.population_size]
            self.nodes_explored += len(population)
        
        if best_path:
            return best_path, best_cost, self.nodes_explored
        else:
            return None, float('inf'), self.nodes_explored
    
    def _initialize_population(self, start: int, goal: int) -> List[List[int]]:
        """Initialize population with random valid paths."""
        population = []
        max_path_length = min(20, self.graph.num_nodes)  # Limit path length
        
        for _ in range(self.population_size):
            path = self._generate_random_path(start, goal, max_path_length)
            population.append(path)
        
        return population
    
    def _generate_random_path(self, start: int, goal: int, max_length: int) -> List[int]:
        """Generate a random path from start towards goal."""
        path = [start]
        current = start
        visited = {start}
        
        for _ in range(max_length - 1):
            if current == goal:
                break
            
            neighbors = self.graph.get_neighbors(current)
            if not neighbors:
                break
            
            # Prefer neighbors closer to goal
            valid_neighbors = [(n, c) for n, c in neighbors if n not in visited]
            
            if not valid_neighbors:
                # If stuck, allow revisiting (but prefer new nodes)
                valid_neighbors = neighbors
            
            # Weight selection towards goal
            if valid_neighbors:
                weights = []
                for neighbor, _ in valid_neighbors:
                    dist_to_goal = self.graph.euclidean_distance(neighbor, goal)
                    weight = 1.0 / (1.0 + dist_to_goal)
                    weights.append(weight)
                
                # Normalize weights
                total_weight = sum(weights)
                if total_weight > 0:
                    weights = [w / total_weight for w in weights]
                    current, _ = self.random.choices(valid_neighbors, weights=weights)[0]
                else:
                    current, _ = self.random.choice(valid_neighbors)
                
                path.append(current)
                visited.add(current)
        
        return path
    
    def _fitness(self, path: List[int], goal: int) -> Tuple[List[int], float]:
        """
        Calculate fitness (cost) of a path.
        Lower cost is better.
        """
        if len(path) < 2:
            return path, float('inf')
        
        total_cost = 0.0
        for i in range(len(path) - 1):
            from_node = path[i]
            to_node = path[i + 1]
            
            # Find edge cost
            found = False
            for neighbor, cost in self.graph.get_neighbors(from_node):
                if neighbor == to_node:
                    total_cost += cost
                    found = True
                    break
            
            if not found:
                # Invalid edge, penalize heavily
                return path, float('inf')
        
        # Penalty if path doesn't reach goal
        if path[-1] != goal:
            dist_to_goal = self.graph.euclidean_distance(path[-1], goal)
            total_cost += dist_to_goal * 10  # Heavy penalty
        
        return path, total_cost
    
    def _tournament_selection(self, population: List[List[int]], 
                             fitness_scores: List[Tuple[List[int], float]], 
                             tournament_size: int = 3) -> List[int]:
        """Tournament selection."""
        tournament = self.random.sample(list(range(len(population))), 
                                       min(tournament_size, len(population)))
        tournament_fitness = [(i, fitness_scores[i][1]) for i in tournament]
        winner_idx = min(tournament_fitness, key=lambda x: x[1])[0]
        return population[winner_idx]
    
    def _crossover(self, parent1: List[int], parent2: List[int], 
                   start: int, goal: int) -> Tuple[List[int], List[int]]:
        """Order crossover (OX) for paths."""
        if len(parent1) < 2 or len(parent2) < 2:
            return parent1.copy(), parent2.copy()
        
        # Find common nodes (excluding start and goal)
        common_nodes = set(parent1[1:-1]) & set(parent2[1:-1])
        
        if not common_nodes:
            return parent1.copy(), parent2.copy()
        
        # Select crossover point
        crossover_node = self.random.choice(list(common_nodes))
        
        # Create child1: part from parent1 up to crossover, then from parent2
        idx1 = parent1.index(crossover_node)
        idx2 = parent2.index(crossover_node)
        
        child1 = parent1[:idx1 + 1] + [n for n in parent2[idx2 + 1:] if n not in parent1[:idx1 + 1]]
        child2 = parent2[:idx2 + 1] + [n for n in parent1[idx1 + 1:] if n not in parent2[:idx2 + 1]]
        
        # Ensure start and goal
        if child1[0] != start:
            child1.insert(0, start)
        if child1[-1] != goal and len(child1) > 1:
            # Try to reach goal
            last_node = child1[-1]
            neighbors = self.graph.get_neighbors(last_node)
            if neighbors:
                # Add shortest path to goal if possible
                closest = min(neighbors, key=lambda x: self.graph.euclidean_distance(x[0], goal))
                child1.append(closest[0])
        
        if child2[0] != start:
            child2.insert(0, start)
        if child2[-1] != goal and len(child2) > 1:
            last_node = child2[-1]
            neighbors = self.graph.get_neighbors(last_node)
            if neighbors:
                closest = min(neighbors, key=lambda x: self.graph.euclidean_distance(x[0], goal))
                child2.append(closest[0])
        
        return child1, child2
    
    def _mutate(self, path: List[int], start: int, goal: int) -> List[int]:
        """Mutate path by randomly changing a segment."""
        if len(path) < 3:
            return path.copy()
        
        mutated = path.copy()
        
        # Random mutation: replace a segment with a random walk
        if self.random.random() < 0.5:
            # Insert random node
            if len(mutated) > 1:
                insert_pos = self.random.randint(1, len(mutated) - 1)
                prev_node = mutated[insert_pos - 1]
                neighbors = self.graph.get_neighbors(prev_node)
                if neighbors:
                    new_node = self.random.choice(neighbors)[0]
                    if new_node not in mutated[:insert_pos]:
                        mutated.insert(insert_pos, new_node)
        else:
            # Remove a random node (if not start/goal)
            if len(mutated) > 2:
                remove_pos = self.random.randint(1, len(mutated) - 2)
                mutated.pop(remove_pos)
        
        # Ensure path is valid
        return self._repair_path(mutated, start, goal)
    
    def _repair_path(self, path: List[int], start: int, goal: int) -> List[int]:
        """Repair path to ensure it's valid."""
        if not path or path[0] != start:
            path = [start]
        
        # Ensure consecutive nodes are connected
        repaired = [path[0]]
        for i in range(1, len(path)):
            prev = repaired[-1]
            current = path[i]
            
            # Check if edge exists
            if any(neighbor == current for neighbor, _ in self.graph.get_neighbors(prev)):
                repaired.append(current)
            else:
                # Find shortest path from prev to current
                # Simple: just skip or find intermediate node
                neighbors = self.graph.get_neighbors(prev)
                if neighbors:
                    # Add closest neighbor to current
                    closest = min(neighbors, 
                                key=lambda x: self.graph.euclidean_distance(x[0], current))
                    if closest[0] not in repaired:
                        repaired.append(closest[0])
        
        return repaired

