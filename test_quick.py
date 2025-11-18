"""
Quick test script to verify all algorithms work correctly.
"""

from graph_model import LogisticsGraph
from astar import AStar
from idastar import IDAStar
from genetic_algorithm import GeneticAlgorithm

def test_algorithms():
    """Test all three algorithms on a small network."""
    print("Creating test network (25 nodes)...")
    graph = LogisticsGraph(num_nodes=25, seed=42)
    
    # Select start and goal
    nodes = graph.get_all_nodes()
    start = nodes[0]
    goal = nodes[-1]
    
    print(f"Start node: {start}, Goal node: {goal}")
    print(f"Euclidean distance: {graph.euclidean_distance(start, goal):.2f}\n")
    
    # Test A*
    print("Testing A*...")
    astar = AStar(graph)
    path_a, cost_a, explored_a = astar.search(start, goal)
    if path_a:
        print(f"  Path found: {len(path_a)} nodes, cost: {cost_a:.2f}, explored: {explored_a}")
    else:
        print("  No path found")
    
    # Test IDA*
    print("\nTesting IDA*...")
    idastar = IDAStar(graph)
    path_i, cost_i, explored_i = idastar.search(start, goal)
    if path_i:
        print(f"  Path found: {len(path_i)} nodes, cost: {cost_i:.2f}, explored: {explored_i}")
    else:
        print("  No path found")
    
    # Test GA
    print("\nTesting Genetic Algorithm...")
    ga = GeneticAlgorithm(graph, population_size=30, max_generations=50, seed=42)
    path_g, cost_g, explored_g = ga.search(start, goal)
    if path_g:
        print(f"  Path found: {len(path_g)} nodes, cost: {cost_g:.2f}, explored: {explored_g}")
    else:
        print("  No path found")
    
    print("\nAll algorithms executed successfully!")
    print("\nNote: Path costs may differ between algorithms.")
    print("A* and IDA* should find optimal paths (same cost).")
    print("GA may find suboptimal but valid paths.")

if __name__ == '__main__':
    test_algorithms()

