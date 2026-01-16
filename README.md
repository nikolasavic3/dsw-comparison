# DSW Algorithm Performance Comparison

Performance comparison of the Day-Stout-Warren (DSW) algorithm working over reference-based and array-based binary search trees.

## Overview

This project implements and compares two BST implementations:

1. **Reference-based BST**: Traditional implementation using node objects with left/right pointers
2. **Array-based BST**: Implementation using array index semantics (sparse dictionary storage)

The DSW algorithm is implemented for both to balance unbalanced trees in O(n) time.

## Project Structure

```
dsw-comparison/
├── src/
│   ├── reference_tree.py   # Reference-based BST implementation
│   ├── array_tree.py       # Array-based BST implementation
│   ├── run_benchmark.py    # Benchmarking script with profiling
│   ├── generate_plots.py   # Performance graph generation
│   └── generate_viz.py     # DSW step-by-step visualizations
├── results/
│   ├── benchmark_results.json  # Raw benchmark data
│   ├── plots/                  # Performance graphs
│   └── visualizations/         # DSW algorithm steps
├── datasets/                   # Generated test datasets
├── requirements.txt
└── README.md
```

## Setup Instructions

### Using Virtual Environment (Required)

```bash
# Navigate to project
cd dsw-comparison

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate      # Linux/macOS
# venv\Scripts\activate       # Windows

# Install dependencies
pip install -r requirements.txt

# Install Graphviz system library (for visualizations)
sudo apt-get install graphviz  # Ubuntu/Debian
# brew install graphviz        # macOS
```

### Verify Installation

```bash
cd src
python -c "from reference_tree import ReferenceBST; print('OK')"
```

## Running Experiments

### Run All Benchmarks

```bash
cd src
python run_benchmark.py
```

Or with custom sizes:

```bash
python run_benchmark.py "100,500,1000,5000,10000,20000"
```

### Generate Performance Plots

```bash
python generate_plots.py
```

### Generate DSW Visualizations

```bash
python generate_viz.py
```

## Experiment Results

### Benchmark Configuration

- Dataset sizes: 100, 500, 1000, 2000, 5000, 10000
- Operations: Insert, Search, Delete, DSW Balance
- Runs per test: 3 (averaged)
- Random seed: 42 (reproducible)

### Time Performance Results

| Size | Insert (Ref) | Insert (Arr) | Search (Ref) | Search (Arr) | DSW (Ref) | DSW (Arr) |
|------|-------------|--------------|--------------|--------------|-----------|-----------|
| 100  | 0.0002s     | 0.0001s      | 0.00003s     | 0.0001s      | 0.00003s  | 0.0002s   |
| 1000 | 0.0019s     | 0.0054s      | 0.0003s      | 0.0007s      | 0.0007s   | 0.0050s   |
| 10000| 0.0227s     | 0.0809s      | 0.0002s      | 0.0008s      | 0.0098s   | 0.0624s   |

### Memory Usage Results

| Size  | Reference BST | Array BST |
|-------|--------------|-----------|
| 100   | 5.6 KB       | 5.2 KB    |
| 1000  | 54.8 KB      | 62.9 KB   |
| 10000 | 547.0 KB     | 593.0 KB  |

### Analysis of Results

#### Expected Results (Confirmed)

1. **Reference-based is faster for insertion**: The reference implementation shows 3-4x faster insertion times. This is expected because:
   - Direct pointer manipulation is O(1) per step
   - No dictionary hash computation overhead
   - Better memory locality during traversal

2. **Reference-based has faster DSW balancing**: The reference DSW uses O(1) auxiliary space with in-place rotations, while the array version requires O(n) space to collect values and rebuild.

3. **Similar memory usage**: Both implementations use approximately 50-60 bytes per element, which is expected given Python's object overhead.

4. **Search times are comparable**: Both achieve similar search performance as expected, since the algorithmic complexity is the same (O(log n) for balanced trees).

#### Unexpected Observations

1. **Array insertion slower than expected**: The dictionary-based sparse storage adds hash computation overhead that makes array insertion slower despite avoiding Python object creation overhead.

2. **Memory difference is small**: Expected the array-based version to be more memory efficient, but Python dictionary overhead (~50 bytes per entry) negates the benefit of not creating TreeNode objects.

### Theoretical Complexity

| Operation | Reference | Array |
|-----------|-----------|-------|
| Insert    | O(h)      | O(h)  |
| Search    | O(h)      | O(h)  |
| Delete    | O(h)      | O(h)  |
| DSW Balance | O(n), O(1) space | O(n), O(n) space |

Where h = tree height (log n for balanced, up to n for degenerate).

### Key Implementation Differences

| Aspect | Reference-based | Array-based |
|--------|-----------------|-------------|
| Storage | TreeNode objects | Dictionary (sparse) |
| Memory layout | Scattered (heap) | Hash table |
| DSW approach | In-place rotations | Collect and rebuild |
| DSW space | O(1) auxiliary | O(n) auxiliary |
| Cache efficiency | Poor | Poor (dict) |

### Why These Results Matter

1. **Reference wins for general BST operations**: When you need a general-purpose BST with frequent modifications, the reference-based implementation is superior.

2. **Array layout only helps with true contiguous arrays**: The theoretical cache benefits of array-based trees only materialize with actual contiguous memory (like C arrays or NumPy), not Python dictionaries.

3. **DSW is efficient in both cases**: The O(n) time complexity of DSW makes it practical for balancing even large trees.

## Visualizations

The `results/visualizations/` folder contains step-by-step images showing:

1. Initial unbalanced tree (worst-case: right-leaning vine from sorted insertions)
2. Tree-to-vine phase (right rotations create backbone)
3. Vine-to-tree phase (left rotations create balanced structure)
4. Final balanced tree

## Reproducibility

All experiments are reproducible:

- Random seed is fixed: `np.random.seed(42)`
- Datasets are deterministic
- Results are saved to JSON for verification
- Multiple runs are averaged to reduce variance

## Extending the Project

### Adding New Operations

1. Add method to `ReferenceBST` class
2. Add corresponding method to `ArrayBST` class
3. Add benchmark function in `run_benchmark.py`
4. Add plot generation in `generate_plots.py`

### Using True Contiguous Arrays

For better array performance, consider:

1. Pre-balance the tree before storing in array
2. Use NumPy arrays with fixed maximum size
3. Implement with typed arrays (Cython/Numba)

## References

- Day, A.C. (1976). "Balancing a Binary Tree"
- Stout, Q.F., Warren, B.L. (1986). "Tree Rebalancing in Optimal Time and Space"
- Python profiling: https://docs.python.org/3/library/profile.html

## License

MIT License
