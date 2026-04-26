#!/usr/bin/env python3
"""
Dinic's Algorithm Implementation
Maximum Flow using Level Graph + Blocking Flow
"""

import sys
import time
from collections import deque

# Try to import psutil for memory monitoring (optional)
try:
    import psutil
    import os
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class Dinic:
    """Dinic's algorithm for maximum flow (adjacency-list implementation)."""

    class Edge:
        __slots__ = ("to", "cap", "rev")
        def __init__(self, to: int, cap: int, rev: int):
            self.to = to      # destination node
            self.cap = cap    # residual capacity
            self.rev = rev    # index of reverse edge in graph[to]

    def __init__(self, n: int):
        self.n = n
        self.graph = [[] for _ in range(n)]  # type: list[list[Dinic.Edge]]
        self.level = [0] * n
        self.it = [0] * n  # current arc for DFS

    def add_edge(self, u: int, v: int, capacity: int):
        """Add directed edge u -> v with given capacity (and residual back edge)."""
        fwd = Dinic.Edge(v, capacity, len(self.graph[v]))
        bwd = Dinic.Edge(u, 0,        len(self.graph[u]))
        self.graph[u].append(fwd)
        self.graph[v].append(bwd)

    def bfs(self, source: int, sink: int) -> bool:
        """Build level graph; return True if sink is reachable."""
        self.level = [-1] * self.n
        queue = deque([source])
        self.level[source] = 0

        while queue:
            u = queue.popleft()
            for e in self.graph[u]:
                if e.cap > 0 and self.level[e.to] < 0:
                    self.level[e.to] = self.level[u] + 1
                    queue.append(e.to)

        return self.level[sink] >= 0

    def dfs(self, u: int, sink: int, f: int) -> int:
        """Send blocking flow via DFS on level graph."""
        if u == sink:
            return f
        for i in range(self.it[u], len(self.graph[u])):
            self.it[u] = i
            e = self.graph[u][i]
            if e.cap > 0 and self.level[e.to] == self.level[u] + 1:
                pushed = self.dfs(e.to, sink, min(f, e.cap))
                if pushed > 0:
                    e.cap -= pushed
                    self.graph[e.to][e.rev].cap += pushed
                    return pushed
        return 0

    def max_flow(self, source: int, sink: int) -> int:
        """Compute maximum flow from source to sink."""
        flow = 0
        INF = 10**18
        while self.bfs(source, sink):
            self.it = [0] * self.n
            while True:
                pushed = self.dfs(source, sink, INF)
                if pushed == 0:
                    break
                flow += pushed
        return flow


def main():
    # Read input from stdin
    lines = sys.stdin.read().strip().split('\n')
    
    if not lines or lines[0].strip() == "":
        return

    # First line: number of nodes and edges
    n, m = map(int, lines[0].split())
    
    # Default: source = 0, sink = n-1
    source = 0
    sink = n - 1
    
    # Create graph
    dinic = Dinic(n)
    
    # Read edges
    for i in range(1, m + 1):
        if not lines[i].strip():
            continue
        u, v, cap = map(int, lines[i].split())
        dinic.add_edge(u, v, cap)
    
    # Measure runtime
    start_time = time.time()
    max_flow_value = dinic.max_flow(source, sink)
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
    sys.stderr.write(f"Algorithm: Dinic\n")
    sys.stderr.write(f"Nodes: {n}, Edges: {m}\n")
    sys.stderr.write(f"Execution Time: {runtime_ms:.2f} ms\n")
    if memory_mb > 0:
        sys.stderr.write(f"Memory Usage: {memory_mb:.2f} MB\n")


if __name__ == "__main__":
    main()
