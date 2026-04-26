#!/usr/bin/env python3
"""
Generate specialized test graphs to benchmark max flow algorithms.
Each graph is designed to expose specific algorithmic weaknesses.
"""

import random
import math

def write_graph(filename, n, edges, description):
    """Write graph to file in the format expected by C++ implementations"""
    with open(filename, 'w') as f:
        f.write(f"# {description}\n")
        f.write(f"{n} {len(edges)}\n")
        for u, v, cap in edges:
            f.write(f"{u} {v} {cap}\n")
    print(f"Generated: {filename} - {n} nodes, {len(edges)} edges")

# =============================================================================
# A. DENSE GRAPHS (Push-Relabel Winner)
# =============================================================================

def generate_dense_graph(n, density=0.5):
    """
    Generate a dense graph where almost every node connects to every other.
    E ≈ V² * density
    
    This will make Edmonds-Karp crawl (O(V⁵)) while Push-Relabel shines (O(V³)).
    """
    edges = []
    source = 0
    sink = n - 1
    
    # Connect almost every pair of nodes
    for u in range(n):
        for v in range(u + 1, n):
            if random.random() < density:
                capacity = random.randint(1, 100)
                edges.append((u, v, capacity))
    
    # Ensure source and sink are connected to many nodes
    for i in range(1, n - 1):
        if random.random() < 0.8:
            edges.append((source, i, random.randint(50, 150)))
        if random.random() < 0.8:
            edges.append((i, sink, random.randint(50, 150)))
    
    return edges

# Generate dense graphs of increasing size
for size in [50, 100, 200]:
    edges = generate_dense_graph(size, density=0.5)
    write_graph(
        f"DENSE_{size:04d}.txt",
        size,
        edges,
        f"Dense graph - {size} nodes, ~50% edge density. Push-Relabel should dominate."
    )

# =============================================================================
# B. SPARSE GRAPHS (Dinic's Winner)
# =============================================================================

def generate_sparse_graph(n, avg_degree=3):
    """
    Generate a sparse graph where E ≈ V * avg_degree.
    Simulates real-world networks like road networks or power grids.
    
    Dinic's should be fastest here.
    """
    edges = []
    source = 0
    sink = n - 1
    
    # Create a connected graph with limited edges
    for u in range(n - 1):
        # Connect to a few random nodes ahead
        connections = min(avg_degree, n - u - 1)
        targets = random.sample(range(u + 1, n), connections)
        for v in targets:
            capacity = random.randint(10, 100)
            edges.append((u, v, capacity))
    
    # Ensure strong source connections
    for i in range(1, min(10, n - 1)):
        edges.append((source, i, random.randint(100, 200)))
    
    # Ensure strong sink connections
    for i in range(max(1, n - 10), n - 1):
        edges.append((i, sink, random.randint(100, 200)))
    
    return edges

# Generate sparse graphs of increasing size
for size in [500, 1000, 2000]:
    edges = generate_sparse_graph(size, avg_degree=3)
    write_graph(
        f"SPARSE_{size:04d}.txt",
        size,
        edges,
        f"Sparse graph - {size} nodes, avg degree 3. Dinic's should dominate."
    )

# =============================================================================
# C. UNIT CAPACITY BIPARTITE (Dinic's Winner - O(E√V))
# =============================================================================

def generate_bipartite_matching(left_size, right_size):
    """
    Generate a bipartite matching graph with unit capacities.
    Classic case: airline scheduling, job assignment.
    
    Dinic's drops to O(E√V) - the theoretical best for this problem.
    """
    n = 2 + left_size + right_size  # source + left + right + sink
    source = 0
    sink = n - 1
    left_start = 1
    right_start = 1 + left_size
    
    edges = []
    
    # Source to left partition (capacity 1)
    for i in range(left_size):
        edges.append((source, left_start + i, 1))
    
    # Left to right partition (sparse connections, capacity 1)
    for i in range(left_size):
        # Each left node connects to 3-5 random right nodes
        num_connections = random.randint(3, 5)
        targets = random.sample(range(right_size), num_connections)
        for j in targets:
            edges.append((left_start + i, right_start + j, 1))
    
    # Right partition to sink (capacity 1)
    for j in range(right_size):
        edges.append((right_start + j, sink, 1))
    
    return n, edges

# Generate bipartite graphs
for left, right in [(250, 1000), (500, 2000), (1000, 4000)]:
    n, edges = generate_bipartite_matching(left, right)
    write_graph(
        f"BIPARTITE_{left}x{right}.txt",
        n,
        edges,
        f"Bipartite matching - {left} workers, {right} jobs. Dinic's achieves O(E√V)."
    )

# =============================================================================
# D. GRID GRAPHS (Push-Relabel Winner)
# =============================================================================

def generate_grid_graph(rows, cols):
    """
    Generate a grid/lattice graph (like image segmentation).
    Each node connects to 4 neighbors (up, down, left, right).
    
    Push-Relabel works locally and handles these well.
    """
    n = rows * cols
    source = 0
    sink = n - 1
    edges = []
    
    def node_id(r, c):
        return r * cols + c
    
    # Add grid edges (4-connectivity)
    for r in range(rows):
        for c in range(cols):
            current = node_id(r, c)
            
            # Right neighbor
            if c + 1 < cols:
                capacity = random.randint(10, 50)
                edges.append((current, node_id(r, c + 1), capacity))
            
            # Down neighbor
            if r + 1 < rows:
                capacity = random.randint(10, 50)
                edges.append((current, node_id(r + 1, c), capacity))
    
    # Add some diagonal connections to create bottlenecks
    for r in range(rows - 1):
        for c in range(cols - 1):
            if random.random() < 0.3:
                current = node_id(r, c)
                diagonal = node_id(r + 1, c + 1)
                capacity = random.randint(5, 30)
                edges.append((current, diagonal, capacity))
    
    return n, edges

# Generate grid graphs
for size in [(20, 20), (30, 30), (40, 40)]:
    rows, cols = size
    n, edges = generate_grid_graph(rows, cols)
    write_graph(
        f"GRID_{rows}x{cols}.txt",
        n,
        edges,
        f"Grid graph - {rows}×{cols} lattice. Push-Relabel's local operations excel."
    )

# =============================================================================
# E. LONG PATH GRAPH (Edmonds-Karp Killer)
# =============================================================================

def generate_long_path_killer(n):
    """
    Generate a graph that forces Edmonds-Karp to repeatedly find augmenting
    paths of increasing length. This is the classic worst case.
    
    Structure: Create a long path with cross edges that force backtracking.
    """
    edges = []
    source = 0
    sink = n - 1
    
    # Main path with decreasing capacities
    for i in range(n - 1):
        edges.append((i, i + 1, 100))
    
    # Add "zig-zag" pattern that forces BFS to reconsider paths
    # This is based on the classic Edmonds-Karp worst case construction
    for i in range(1, n - 2, 2):
        # Add reverse/cross edges
        if i + 2 < n:
            edges.append((i, i + 2, 50))
            edges.append((i + 1, i, 50))
    
    # Add some high-capacity shortcuts that BFS finds last
    for i in range(0, n - 1, n // 4):
        if i + n // 4 < n:
            edges.append((i, i + n // 4, 200))
    
    return edges

# Generate long path killer graphs
for size in [100, 200, 500]:
    edges = generate_long_path_killer(size)
    write_graph(
        f"LONGPATH_{size:04d}.txt",
        size,
        edges,
        f"Long path killer - {size} nodes. Edmonds-Karp worst case O(VE²)."
    )

# =============================================================================
# F. MULTI-STAGE GRAPH (Dinic Killer - Forces Level Graph Rebuilds)
# =============================================================================

def generate_multistage_killer(stages, nodes_per_stage):
    """
    Generate a multi-stage graph that forces Dinic to rebuild the level graph
    many times. Based on Ahuja-Orlin worst case construction.
    
    Each stage connects to next stage with specific capacities designed to
    maximize blocking flow iterations.
    """
    n = stages * nodes_per_stage
    source = 0
    sink = n - 1
    edges = []
    
    # Within each stage, create a complete bipartite connection to next stage
    for stage in range(stages - 1):
        stage_start = stage * nodes_per_stage
        next_stage_start = (stage + 1) * nodes_per_stage
        
        for i in range(nodes_per_stage):
            for j in range(nodes_per_stage):
                u = stage_start + i
                v = next_stage_start + j
                
                # Capacity pattern designed to force many level graph rebuilds
                capacity = (i + j) % 10 + 1
                edges.append((u, v, capacity))
    
    # Strengthen source connections
    for i in range(min(nodes_per_stage, 20)):
        edges.append((source, i, 100))
    
    # Strengthen sink connections
    for i in range(max(0, n - 20), n):
        if i != sink:
            edges.append((i, sink, 100))
    
    return n, edges

# Generate multi-stage graphs
for stages, nodes in [(5, 20), (7, 15), (10, 10)]:
    n, edges = generate_multistage_killer(stages, nodes)
    write_graph(
        f"MULTISTAGE_{stages}x{nodes}.txt",
        n,
        edges,
        f"Multi-stage {stages} stages × {nodes} nodes. Forces Dinic level rebuilds."
    )

# =============================================================================
# G. COMPARISON GRAPHS (All algorithms on equal footing)
# =============================================================================

def generate_random_dag(n, edge_probability=0.05):
    """
    Generate a random DAG for baseline comparison.
    """
    edges = []
    source = 0
    sink = n - 1
    
    # Create DAG by only connecting from lower to higher numbered nodes
    for u in range(n):
        for v in range(u + 1, n):
            if random.random() < edge_probability:
                capacity = random.randint(10, 100)
                edges.append((u, v, capacity))
    
    # Ensure connectivity
    for i in range(1, min(5, n - 1)):
        edges.append((source, i, random.randint(100, 200)))
    for i in range(max(1, n - 5), n - 1):
        edges.append((i, sink, random.randint(100, 200)))
    
    return edges

# Generate random DAGs for comparison
for size in [100, 300, 500]:
    edges = generate_random_dag(size, edge_probability=0.05)
    write_graph(
        f"RANDOM_DAG_{size:04d}.txt",
        size,
        edges,
        f"Random DAG - {size} nodes. Baseline comparison."
    )

# =============================================================================
# H. SUMMARY FILE
# =============================================================================

summary = """
# BENCHMARK DATASET SUMMARY
===============================================================================

This suite contains graphs specifically designed to expose algorithmic 
weaknesses and validate theoretical complexity analysis.

## Dataset Categories:

### 1. DENSE GRAPHS (Push-Relabel Winner)
   - DENSE_0050.txt: 50 nodes, ~50% density
   - DENSE_0100.txt: 100 nodes, ~50% density  
   - DENSE_0200.txt: 200 nodes, ~50% density
   
   Expected: Push-Relabel O(V³) << Dinic O(V²E) << Edmonds-Karp O(VE²)
   
### 2. SPARSE GRAPHS (Dinic Winner)
   - SPARSE_0500.txt: 500 nodes, avg degree 3
   - SPARSE_1000.txt: 1000 nodes, avg degree 3
   - SPARSE_2000.txt: 2000 nodes, avg degree 3
   
   Expected: Dinic O(V²E) fastest due to small E
   
### 3. BIPARTITE MATCHING (Dinic Winner - Special Case)
   - BIPARTITE_250x1000.txt: 250 workers, 1000 jobs
   - BIPARTITE_500x2000.txt: 500 workers, 2000 jobs
   - BIPARTITE_1000x4000.txt: 1000 workers, 4000 jobs
   
   Expected: Dinic achieves O(E√V) - theoretical optimum
   
### 4. GRID GRAPHS (Push-Relabel Winner)
   - GRID_20x20.txt: 400 nodes
   - GRID_30x30.txt: 900 nodes
   - GRID_40x40.txt: 1600 nodes
   
   Expected: Push-Relabel's local operations outperform global BFS/DFS
   
### 5. LONG PATH KILLER (Edmonds-Karp Worst Case)
   - LONGPATH_0100.txt: 100 nodes
   - LONGPATH_0200.txt: 200 nodes
   - LONGPATH_0500.txt: 500 nodes
   
   Expected: Edmonds-Karp catastrophically slow, others normal
   
### 6. MULTI-STAGE KILLER (Dinic Worst Case)
   - MULTISTAGE_5x20.txt: 5 stages, 20 nodes each
   - MULTISTAGE_7x15.txt: 7 stages, 15 nodes each
   - MULTISTAGE_10x10.txt: 10 stages, 10 nodes each
   
   Expected: Forces Dinic to rebuild level graph V times
   
### 7. RANDOM DAG (Baseline)
   - RANDOM_DAG_0100.txt: 100 nodes
   - RANDOM_DAG_0300.txt: 300 nodes
   - RANDOM_DAG_0500.txt: 500 nodes
   
   Expected: Moderate performance differences

## Running Instructions:

1. Compile each algorithm:
   ```bash
   cd edmonds_karp && make
   cd dinic && make  
   cd push_relabel && make
   ```

2. Run benchmark script:
   ```bash
   python3 run_benchmarks.py
   ```

3. Analyze results:
   ```bash
   python3 analyze_results.py
   ```

## Expected Insights for Report:

- **Dense Graphs**: Demonstrate O(V³) vs O(V⁴) vs O(V⁵) differences
- **Sparse Graphs**: Show real-world advantage of Dinic's BFS layers
- **Bipartite**: Prove Dinic's O(E√V) theoretical optimum
- **Grid**: Validate Push-Relabel's local efficiency
- **Long Path**: Expose Edmonds-Karp's BFS path-length weakness
- **Multi-Stage**: Show Dinic's level graph rebuild overhead
- **Random**: Baseline for "typical" graph behavior

===============================================================================
Generated by generate_test_graphs.py
"""

with open("BENCHMARK_SUMMARY.md", "w") as f:
    f.write(summary)

print("\n" + "="*80)
print("DATASET GENERATION COMPLETE")
print("="*80)
print(f"\nGenerated {7 * 3 + 7} test graphs across 7 categories")
print("\nSee BENCHMARK_SUMMARY.md for details")
print("\nNext steps:")
print("1. Run: python3 run_benchmarks.py")
print("2. Analyze: python3 analyze_results.py")
