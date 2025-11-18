"""
Main script for Supply Chain Route Optimization Benchmarking
Compares A*, IDA*, and Genetic Algorithm across different network sizes.
"""

import argparse
from graph_model import LogisticsGraph
from benchmark import BenchmarkSuite


def main():
    parser = argparse.ArgumentParser(description='Supply Chain Route Optimization Benchmarking')
    parser.add_argument('--sizes', nargs='+', type=int, 
                       default=[25, 50, 75, 100],
                       help='Network sizes to test (default: 25 50 75 100)')
    parser.add_argument('--tests', type=int, default=3,
                       help='Number of tests per network size (default: 3)')
    parser.add_argument('--runs', type=int, default=3,
                       help='Number of runs per algorithm per test (default: 3)')
    parser.add_argument('--output', type=str, default='results.json',
                       help='Output file for results (default: results.json)')
    
    args = parser.parse_args()
    
    print("="*80)
    print("SUPPLY CHAIN ROUTE OPTIMIZATION BENCHMARKING")
    print("="*80)
    print(f"\nNetwork sizes: {args.sizes}")
    print(f"Tests per size: {args.tests}")
    print(f"Runs per test: {args.runs}")
    print(f"Output file: {args.output}")
    
    # Initialize benchmark suite
    suite = BenchmarkSuite()
    
    # Run scalability tests
    scalability_results = suite.run_scalability_test(
        node_sizes=args.sizes,
        num_tests_per_size=args.tests
    )
    
    # Print summary for each size
    print("\n" + "="*80)
    print("SCALABILITY RESULTS SUMMARY")
    print("="*80)
    
    for size, results in scalability_results.items():
        print(f"\n{'='*60}")
        print(f"Network Size: {size} nodes")
        print(f"{'='*60}")
        suite.print_results(results)
    
    # Save results
    suite.save_results(scalability_results, args.output)
    
    # Print comparison table
    print_comparison_table(scalability_results)


def print_comparison_table(results: dict):
    """Print a comparison table across all network sizes."""
    print("\n" + "="*80)
    print("COMPARISON TABLE")
    print("="*80)
    
    sizes = sorted(results.keys())
    algorithms = ['A*', 'IDA*', 'GA']
    
    # Runtime comparison
    print("\nAverage Runtime (seconds):")
    print(f"{'Size':<10}", end="")
    for algo in algorithms:
        print(f"{algo:>15}", end="")
    print()
    print("-" * 55)
    
    for size in sizes:
        print(f"{size:<10}", end="")
        for algo in algorithms:
            if algo in results[size]:
                runtime = results[size][algo].get('avg_runtime', 0)
                print(f"{runtime:>15.4f}", end="")
            else:
                print(f"{'N/A':>15}", end="")
        print()
    
    # Memory comparison
    print("\nAverage Memory Usage (MB):")
    print(f"{'Size':<10}", end="")
    for algo in algorithms:
        print(f"{algo:>15}", end="")
    print()
    print("-" * 55)
    
    for size in sizes:
        print(f"{size:<10}", end="")
        for algo in algorithms:
            if algo in results[size]:
                memory = results[size][algo].get('avg_memory_mb', 0)
                print(f"{memory:>15.4f}", end="")
            else:
                print(f"{'N/A':>15}", end="")
        print()
    
    # Path cost comparison
    print("\nBest Path Cost:")
    print(f"{'Size':<10}", end="")
    for algo in algorithms:
        print(f"{algo:>15}", end="")
    print()
    print("-" * 55)
    
    for size in sizes:
        print(f"{size:<10}", end="")
        for algo in algorithms:
            if algo in results[size]:
                cost = results[size][algo].get('best_path_cost', float('inf'))
                if cost == float('inf'):
                    print(f"{'N/A':>15}", end="")
                else:
                    print(f"{cost:>15.2f}", end="")
            else:
                print(f"{'N/A':>15}", end="")
        print()
    
    # Nodes explored comparison
    print("\nAverage Nodes Explored:")
    print(f"{'Size':<10}", end="")
    for algo in algorithms:
        print(f"{algo:>15}", end="")
    print()
    print("-" * 55)
    
    for size in sizes:
        print(f"{size:<10}", end="")
        for algo in algorithms:
            if algo in results[size]:
                nodes = results[size][algo].get('avg_nodes_explored', 0)
                print(f"{nodes:>15.0f}", end="")
            else:
                print(f"{'N/A':>15}", end="")
        print()


if __name__ == '__main__':
    main()

