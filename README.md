# Supply Chain Route Optimization: A* vs. IDA* vs. Genetic Algorithm

This project implements and compares three algorithms for optimizing routes in a logistics network: **A***, **IDA***, and **Genetic Algorithm (GA)**. The network is modeled as a weighted directed graph where edges represent routes with variable costs (distance, congestion, and tariffs).

## Project Structure

```
act5/
├── graph_model.py          # Logistics network graph model
├── astar.py                # A* search algorithm implementation
├── idastar.py              # IDA* search algorithm implementation
├── genetic_algorithm.py    # Genetic Algorithm baseline
├── benchmark.py            # Benchmarking infrastructure
├── main.py                 # Main script to run comparisons
├── requirements.txt        # Python dependencies (none required)
└── README.md              # This file
```

## Algorithms Overview

### 1. A* Search
- **Description**: Best-first search algorithm that uses both the actual cost from start (g-score) and an admissible heuristic estimate to goal (h-score)
- **Heuristic**: Euclidean distance (admissible and consistent)
- **Memory**: O(b^d) where b is branching factor, d is depth
- **Time Complexity**: O(b^d) in worst case
- **Optimality**: Guaranteed to find optimal path if heuristic is admissible

### 2. IDA* (Iterative Deepening A*)
- **Description**: Memory-efficient variant of A* that uses iterative deepening with f-score thresholds
- **Heuristic**: Euclidean distance (same as A*)
- **Memory**: O(d) where d is depth (linear in path length)
- **Time Complexity**: O(b^d) - may explore nodes multiple times
- **Optimality**: Guaranteed to find optimal path if heuristic is admissible

### 3. Genetic Algorithm (Baseline)
- **Description**: Bioinspired evolutionary algorithm using selection, crossover, and mutation
- **Population Size**: 50 individuals
- **Max Generations**: 100
- **Mutation Rate**: 0.1
- **Crossover Rate**: 0.8
- **Optimality**: Not guaranteed - finds good solutions but may not be optimal

## Network Model

The logistics network is modeled as a weighted directed graph where:
- **Nodes** represent distribution centers, suppliers, or retailers
- **Edges** represent routes with costs calculated as:
  - Base distance (Euclidean)
  - Congestion multiplier (0.8-1.5x)
  - Tariff multiplier (1.1-1.8x for cross-type routes)
- Each node connects to approximately 30% of other nodes
- Network sizes tested: 25, 50, 75, and 100 nodes

## Usage

### Basic Usage

Run the benchmark suite with default settings (tests networks of 25, 50, 75, 100 nodes):

```bash
python main.py
```

### Custom Configuration

```bash
python main.py --sizes 25 50 75 100 --tests 3 --runs 3 --output results.json
```

**Arguments:**
- `--sizes`: Network sizes to test (default: 25 50 75 100)
- `--tests`: Number of test runs per network size (default: 3)
- `--runs`: Number of algorithm runs per test (default: 3)
- `--output`: Output JSON file for results (default: results.json)

### Example Output

The script will:
1. Generate random logistics networks of specified sizes
2. Run each algorithm multiple times for statistical reliability
3. Measure runtime, memory usage, nodes explored, and path quality
4. Display comparison tables and save results to JSON

## Expected Results and Analysis

### Performance Characteristics

#### **A* Search**
- **Strengths**:
  - Finds optimal paths efficiently
  - Good balance between exploration and exploitation
  - Fast convergence for well-connected networks
- **Weaknesses**:
  - Higher memory usage (stores all explored nodes)
  - Memory can be limiting for large networks
- **Best For**: Networks where optimality is critical and memory is available

#### **IDA* Search**
- **Strengths**:
  - Very memory efficient (linear in path length)
  - Guarantees optimality like A*
  - Better for memory-constrained environments
- **Weaknesses**:
  - May be slower than A* (re-explores nodes)
  - Can have longer runtime for deep searches
- **Best For**: Large networks where memory is a constraint

#### **Genetic Algorithm**
- **Strengths**:
  - Can handle complex, non-linear cost functions
  - Good for exploring solution space
  - Adaptable to dynamic environments
- **Weaknesses**:
  - No optimality guarantee
  - Generally slower convergence
  - May require parameter tuning
- **Best For**: Problems with uncertain or dynamic costs, when approximate solutions are acceptable

### Scalability Analysis

**Small Networks (25-50 nodes):**
- A* typically fastest with good memory efficiency
- IDA* competitive but may be slower due to re-exploration
- GA finds good solutions but may not be optimal

**Medium Networks (75 nodes):**
- A* still efficient but memory usage increases
- IDA* becomes more attractive due to memory efficiency
- GA performance degrades more noticeably

**Large Networks (100+ nodes):**
- A* may face memory constraints
- IDA* shines with linear memory usage
- GA may struggle with convergence time

### Handling Dynamic/Uncertain Route Costs

#### **A* and IDA***
- **Static Costs**: Excellent - both guarantee optimality
- **Dynamic Costs**: Require re-computation when costs change
  - Can use incremental updates but need to re-run search
  - Fast re-computation if changes are localized
- **Uncertain Costs**: Can use expected values or worst-case scenarios
  - May need to run multiple times for different scenarios
  - Not inherently designed for uncertainty

#### **Genetic Algorithm**
- **Static Costs**: Good approximate solutions
- **Dynamic Costs**: More adaptable
  - Can incorporate cost changes during evolution
  - Population diversity helps explore new routes
- **Uncertain Costs**: Better suited for uncertainty
  - Can evolve solutions robust to cost variations
  - Can optimize for expected value or robustness
  - Natural fit for stochastic optimization

**Recommendation for Dynamic/Uncertain Costs:**
- **For frequent, small changes**: A* with incremental updates
- **For large-scale disruptions**: GA with adaptive population
- **For memory-constrained dynamic environments**: IDA* with cost caching

## Benchmark Metrics

The benchmark suite measures:

1. **Runtime**: Execution time in seconds
2. **Memory Usage**: Peak memory consumption in MB
3. **Nodes Explored**: Number of nodes visited during search
4. **Path Cost**: Total cost of found path
5. **Path Length**: Number of nodes in path
6. **Success Rate**: Percentage of runs that found a valid path

## Implementation Details

### Heuristic Function
Both A* and IDA* use **Euclidean distance** as the admissible heuristic:
- Always underestimates actual cost (admissible)
- Consistent (satisfies triangle inequality)
- Computationally efficient

### Graph Generation
- Nodes are randomly positioned in a 100x100 coordinate space
- Node types distributed: 20% distribution centers, 30% suppliers, 50% retailers
- Each node connects to ~30% of other nodes
- Edge costs include distance, congestion, and tariff factors

### Genetic Algorithm Operators
- **Selection**: Tournament selection (size 3)
- **Crossover**: Order crossover (OX) preserving path structure
- **Mutation**: Random node insertion/deletion with path repair
- **Elitism**: Best solution always preserved

## Future Enhancements

1. **Learned Heuristics**: Train neural networks to predict regional costs
2. **Incremental A***: Update paths when edge costs change
3. **Multi-objective Optimization**: Balance cost, time, and reliability
4. **Real-world Data**: Test on actual logistics network data
5. **Parallel Processing**: Parallelize GA population evaluation

## Conclusion

- **For optimal solutions with sufficient memory**: Use **A***
- **For optimal solutions with memory constraints**: Use **IDA***
- **For dynamic/uncertain environments**: Use **Genetic Algorithm**
- **For large-scale networks**: **IDA*** is often the best choice due to linear memory

The choice depends on your specific requirements: optimality guarantees, memory constraints, and the nature of cost uncertainty in your logistics network.

