#!/usr/bin/env python3
"""
Edmonds-Karp Algorithm Implementation
Maximum Flow using BFS-based Ford-Fulkerson
"""

import sys
import time
from collections import defaultdict, deque

# Try to import psutil for memory monitoring (optional)
try:
    import psutil
    import os
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class EdmondsKarp:
    """Edmonds-Karp algorithm for maximum flow"""
    
    def __init__(self, n):
        self.n = n
        self.graph = defaultdict(lambda: defaultdict(int))
    
    def add_edge(self, u, v, capacity):
        """Add directed edge with capacity"""
        self.graph[u][v] += capacity
    
    def bfs(self, source, sink, parent):
        """Find augmenting path using BFS"""
        visited = set([source])
        queue = deque([source])
        
        while queue:
            u = queue.popleft()
            
            for v in self.graph[u]:
                if v not in visited and self.graph[u][v] > 0:
                    visited.add(v)
                    queue.append(v)
                    parent[v] = u
                    if v == sink:
                        return True
        return False
    
    def max_flow(self, source, sink):
        """Compute maximum flow from source to sink"""
        parent = {}
        max_flow_value = 0
        
        while self.bfs(source, sink, parent):
            # Find minimum residual capacity along the path
            path_flow = float('inf')
            s = sink
            while s != source:
                path_flow = min(path_flow, self.graph[parent[s]][s])
                s = parent[s]
            
            # Update residual capacities
            v = sink
            while v != source:
                u = parent[v]
                self.graph[u][v] -= path_flow
                self.graph[v][u] += path_flow
                v = parent[v]
            
            max_flow_value += path_flow
            parent = {}
        
        return max_flow_value


def main():
    # Read input from stdin
    lines = sys.stdin.read().strip().split('\n')
    
    # First line: number of nodes and edges
    n, m = map(int, lines[0].split())
    
    # Default: source = 0, sink = n-1
    source = 0
    sink = n - 1
    
    # Create graph
    ek = EdmondsKarp(n)
    
    # Read edges
    for i in range(1, m + 1):
        u, v, cap = map(int, lines[i].split())
        ek.add_edge(u, v, cap)
    
    # Measure runtime
    start_time = time.time()
    max_flow_value = ek.max_flow(source, sink)
    end_time = time.time()
    
    runtime_ms = (end_time - start_time) * 1000
    
    # Get memory usage
    memory_mb = 0
    if PSUTIL_AVAILABLE:
        try:
            process = psutil.Process(os.getpid())
            memory_mb = process.memory_info().rss / 1024 / 1024
        except Exception:
            pass
    
    # Output results to stdout
    print(f"Maximum Flow: {max_flow_value}")
    
    # Output metrics to stderr for easy parsing
    sys.stderr.write(f"Algorithm: Edmonds-Karp\n")
    sys.stderr.write(f"Nodes: {n}, Edges: {m}\n")
    sys.stderr.write(f"Execution Time: {runtime_ms:.2f} ms\n")
    if memory_mb > 0:
        sys.stderr.write(f"Memory Usage: {memory_mb:.2f} MB\n")


if __name__ == "__main__":
    main()
