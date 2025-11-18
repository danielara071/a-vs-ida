"""
Benchmarking infrastructure for comparing A*, IDA*, and GA algorithms.
"""

import time
import tracemalloc
import statistics
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import json

from graph_model import LogisticsGraph
from astar import AStar
from idastar import IDAStar
from genetic_algorithm import GeneticAlgorithm


@dataclass
class BenchmarkResult:
    """Results from a single algorithm run."""
    algorithm: str
    path_found: bool
    path_length: int
    path_cost: float
    nodes_explored: int
    runtime_seconds: float
    memory_peak_mb: float
    path: Optional[List[int]] = None


class BenchmarkSuite:
    """Benchmark suite for comparing algorithms."""
    
    def __init__(self):
        self.results: List[BenchmarkResult] = []
    
    def run_benchmark(self, graph: LogisticsGraph, start: int, goal: int, 
                     num_runs: int = 5) -> Dict[str, Dict]:
        """
        Run benchmarks for all algorithms.
        
        Args:
            graph: The logistics network graph
            start: Starting node ID
            goal: Goal node ID
            num_runs: Number of runs per algorithm for averaging
            
        Returns:
            Dictionary with aggregated results
        """
        algorithms = {
            'A*': AStar(graph),
            'IDA*': IDAStar(graph),
            'GA': GeneticAlgorithm(graph, population_size=50, max_generations=100)
        }
        
        all_results = {name: [] for name in algorithms.keys()}
        
        for algo_name, algorithm in algorithms.items():
            print(f"\nRunning {algo_name}...")
            
            for run in range(num_runs):
                result = self._run_single_algorithm(algorithm, algo_name, graph, start, goal)
                all_results[algo_name].append(result)
                self.results.append(result)
        
        # Aggregate results
        aggregated = {}
        for algo_name, results in all_results.items():
            aggregated[algo_name] = self._aggregate_results(results)
        
        return aggregated
    
    def _run_single_algorithm(self, algorithm, algo_name: str, 
                              graph: LogisticsGraph, start: int, goal: int) -> BenchmarkResult:
        """Run a single algorithm and measure performance."""
        # Start memory tracking
        tracemalloc.start()
        
        # Measure runtime
        start_time = time.perf_counter()
        
        # Run algorithm
        path, cost, nodes_explored = algorithm.search(start, goal)
        
        end_time = time.perf_counter()
        runtime = end_time - start_time
        
        # Get memory usage
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        memory_mb = peak / (1024 * 1024)
        
        path_found = path is not None and len(path) > 0
        path_length = len(path) if path else 0
        
        return BenchmarkResult(
            algorithm=algo_name,
            path_found=path_found,
            path_length=path_length,
            path_cost=cost if path_found else float('inf'),
            nodes_explored=nodes_explored,
            runtime_seconds=runtime,
            memory_peak_mb=memory_mb,
            path=path
        )
    
    def _aggregate_results(self, results: List[BenchmarkResult]) -> Dict:
        """Aggregate multiple runs into statistics."""
        if not results:
            return {}
        
        successful_runs = [r for r in results if r.path_found]
        
        return {
            'success_rate': len(successful_runs) / len(results),
            'avg_runtime': statistics.mean([r.runtime_seconds for r in results]),
            'std_runtime': statistics.stdev([r.runtime_seconds for r in results]) if len(results) > 1 else 0,
            'avg_memory_mb': statistics.mean([r.memory_peak_mb for r in results]),
            'std_memory_mb': statistics.stdev([r.memory_peak_mb for r in results]) if len(results) > 1 else 0,
            'avg_nodes_explored': statistics.mean([r.nodes_explored for r in results]),
            'avg_path_cost': statistics.mean([r.path_cost for r in successful_runs]) if successful_runs else float('inf'),
            'avg_path_length': statistics.mean([r.path_length for r in successful_runs]) if successful_runs else 0,
            'best_path_cost': min([r.path_cost for r in successful_runs]) if successful_runs else float('inf'),
            'worst_path_cost': max([r.path_cost for r in successful_runs]) if successful_runs else float('inf'),
        }
    
    def run_scalability_test(self, node_sizes: List[int], num_tests_per_size: int = 3) -> Dict:
        """
        Run scalability tests across different network sizes.
        
        Args:
            node_sizes: List of network sizes to test
            num_tests_per_size: Number of test runs per network size
            
        Returns:
            Dictionary with scalability results
        """
        scalability_results = {}
        
        for size in node_sizes:
            print(f"\n{'='*60}")
            print(f"Testing network size: {size} nodes")
            print(f"{'='*60}")
            
            size_results = []
            
            for test_num in range(num_tests_per_size):
                print(f"\nTest {test_num + 1}/{num_tests_per_size}")
                
                # Create graph
                graph = LogisticsGraph(num_nodes=size, seed=test_num)
                
                # Select start and goal (prefer different node types)
                nodes = graph.get_all_nodes()
                start = nodes[0]
                goal = nodes[-1]
                
                # Run benchmarks
                aggregated = self.run_benchmark(graph, start, goal, num_runs=3)
                size_results.append(aggregated)
            
            # Average across tests for this size
            scalability_results[size] = self._average_across_tests(size_results)
        
        return scalability_results
    
    def _average_across_tests(self, test_results: List[Dict]) -> Dict:
        """Average results across multiple test runs."""
        if not test_results:
            return {}
        
        algo_names = set()
        for result in test_results:
            algo_names.update(result.keys())
        
        averaged = {}
        for algo_name in algo_names:
            metrics = {}
            for metric in ['avg_runtime', 'avg_memory_mb', 'avg_nodes_explored', 
                          'avg_path_cost', 'success_rate', 'best_path_cost']:
                values = [r[algo_name].get(metric, 0) for r in test_results 
                         if algo_name in r and metric in r[algo_name]]
                if values:
                    metrics[metric] = statistics.mean(values)
            
            averaged[algo_name] = metrics
        
        return averaged
    
    def print_results(self, results: Dict):
        """Print benchmark results in a readable format."""
        print("\n" + "="*80)
        print("BENCHMARK RESULTS")
        print("="*80)
        
        for algo_name, metrics in results.items():
            print(f"\n{algo_name}:")
            print(f"  Success Rate: {metrics.get('success_rate', 0):.2%}")
            print(f"  Avg Runtime: {metrics.get('avg_runtime', 0):.4f} seconds")
            print(f"  Std Runtime: {metrics.get('std_runtime', 0):.4f} seconds")
            print(f"  Avg Memory: {metrics.get('avg_memory_mb', 0):.4f} MB")
            print(f"  Avg Nodes Explored: {metrics.get('avg_nodes_explored', 0):.0f}")
            print(f"  Avg Path Cost: {metrics.get('avg_path_cost', float('inf')):.2f}")
            print(f"  Best Path Cost: {metrics.get('best_path_cost', float('inf')):.2f}")
            print(f"  Avg Path Length: {metrics.get('avg_path_length', 0):.1f}")
    
    def save_results(self, results: Dict, filename: str):
        """Save results to JSON file."""
        # Convert to JSON-serializable format
        json_results = {}
        for algo_name, metrics in results.items():
            json_results[algo_name] = {
                k: (float('inf') if v == float('inf') else v) 
                for k, v in metrics.items()
            }
        
        with open(filename, 'w') as f:
            json.dump(json_results, f, indent=2)
        
        print(f"\nResults saved to {filename}")

