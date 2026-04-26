#!/usr/bin/env python3
"""
Network Routing using Dinic's Algorithm
Finds maximum throughput in a network from server to clients.
"""

import csv
import time
import os
from collections import defaultdict, deque
from typing import Dict, List, Tuple

# Try to import psutil for memory monitoring (optional)
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class Dinic:
    """Dinic's algorithm for maximum flow using adjacency lists."""

    class Edge:
        __slots__ = ("to", "cap", "rev")
        def __init__(self, to: int, cap: float, rev: int):
            self.to = to        # destination node
            self.cap = cap      # residual capacity
            self.rev = rev      # index of reverse edge in graph[to]

    def __init__(self, n: int):
        self.n = n
        self.graph: List[List[Dinic.Edge]] = [[] for _ in range(n)]
        self.level: List[int] = [0] * n
        self.it: List[int] = [0] * n

    def add_edge(self, u: int, v: int, capacity: float):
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

    def dfs(self, u: int, sink: int, f: float) -> float:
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
        return 0.0

    def max_flow(self, source: int, sink: int) -> float:
        """Compute maximum flow from source to sink."""
        flow = 0.0
        INF = float("inf")
        phases = 0

        while self.bfs(source, sink):
            phases += 1
            self.it = [0] * self.n
            while True:
                pushed = self.dfs(source, sink, INF)
                if pushed == 0:
                    break
                flow += pushed

        # Optional: print how many level graphs were built
        print(f"Dinic phases (level graphs built): {phases}")
        return flow


def read_nodes(csv_path: str) -> Tuple[Dict[str, int], Dict[int, str], str, List[str]]:
    """Read nodes from CSV and create ID mappings"""
    node_to_id: Dict[str, int] = {}
    id_to_node: Dict[int, str] = {}
    source_node: str | None = None
    sink_nodes: List[str] = []
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        node_id = 0
        for row in reader:
            node_name = row['node_id']
            node_to_id[node_name] = node_id
            id_to_node[node_id] = node_name
            
            if row['node_type'] == 'SERVER':
                source_node = node_name
            elif row['node_type'] == 'CLIENT':
                sink_nodes.append(node_name)
            
            node_id += 1
    
    if source_node is None:
        raise ValueError("No SERVER node found in Network_Nodes.csv")
    
    return node_to_id, id_to_node, source_node, sink_nodes


def read_edges(csv_path: str, node_to_id: Dict[str, int]) -> List[Tuple[int, int, int]]:
    """Read edges from CSV"""
    edges: List[Tuple[int, int, int]] = []
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            source = node_to_id[row['source']]
            target = node_to_id[row['target']]
            capacity = int(row['capacity_mbps'])
            edges.append((source, target, capacity))
    
    return edges


def main():
    # Load data
    data_dir = '../data'
    node_to_id, id_to_node, source_node, sink_nodes = read_nodes(
        os.path.join(data_dir, 'Network_Nodes.csv'))
    edges = read_edges(os.path.join(data_dir, 'Network_Edges.csv'), node_to_id)
    
    # Create super sink to connect all clients
    num_nodes = len(node_to_id)
    super_sink = num_nodes
    source_id = node_to_id[source_node]
    
    # Build graph
    dinic = Dinic(num_nodes + 1)
    
    for src, dst, cap in edges:
        dinic.add_edge(src, dst, cap)
    
    # Connect all clients to super sink with effectively infinite capacity
    INF_CAP = float('inf')  # or use a very large int if you prefer
    for client in sink_nodes:
        client_id = node_to_id[client]
        dinic.add_edge(client_id, super_sink, INF_CAP)
    
    # Run Dinic
    start_time = time.time()
    max_throughput = dinic.max_flow(source_id, super_sink)
    end_time = time.time()
    duration_ms = (end_time - start_time) * 1000
    
    # Save outputs
    save_output_file(node_to_id, id_to_node, source_node, sink_nodes, 
                     edges, max_throughput, duration_ms)
    save_metrics_file(duration_ms)
    
    print(f"Maximum Throughput: {max_throughput} Mbps")
    print(f"Execution Time: {duration_ms:.2f} ms")
    print(f"\nOutput saved to: output.txt")
    print(f"Metrics saved to: metrics.txt")


def save_output_file(node_to_id, id_to_node, source_node, sink_nodes, 
                     edges, max_throughput, duration_ms):
    """Save network topology and results"""
    from collections import defaultdict

    with open('output.txt', 'w') as f:
        f.write("="*80 + "\n")
        f.write("NETWORK ROUTING - DINIC'S ALGORITHM\n")
        f.write("="*80 + "\n\n")
        
        f.write("NETWORK TOPOLOGY\n")
        f.write("-" * 80 + "\n")
        f.write(f"Total Nodes: {len(node_to_id)}\n")
        f.write(f"Total Edges: {len(edges)}\n")
        f.write(f"Source Node: {source_node}\n")
        f.write(f"Sink Nodes (Clients): {len(sink_nodes)}\n\n")
        
        # Count nodes by type (using name patterns, as in your original code)
        node_types = defaultdict(int)
        for node_name, node_id in node_to_id.items():
            if 'SERVER' in node_name:
                node_types['Server'] += 1
            elif 'EDGE_R' in node_name:
                node_types['Edge Router'] += 1
            elif 'CORE_R' in node_name:
                node_types['Core Router'] += 1
            elif 'DIST_S' in node_name:
                node_types['Distribution Switch'] += 1
            elif 'ACC_S' in node_name:
                node_types['Access Switch'] += 1
            elif 'CLIENT' in node_name:
                node_types['Client'] += 1
        
        f.write("Node Distribution:\n")
        for node_type, count in sorted(node_types.items()):
            f.write(f"  {node_type}: {count}\n")
        f.write("\n")
        
        # Network capacity statistics
        total_capacity = sum(cap for _, _, cap in edges)
        avg_capacity = total_capacity / len(edges) if edges else 0
        
        f.write("Network Capacity:\n")
        f.write(f"  Total Link Capacity: {total_capacity:,} Mbps "
                f"({total_capacity/1000:.2f} Gbps)\n")
        f.write(f"  Average Link Capacity: {avg_capacity:.2f} Mbps\n")
        f.write("\n")
        
        f.write("="*80 + "\n")
        f.write("MAXIMUM THROUGHPUT RESULT\n")
        f.write("="*80 + "\n\n")
        
        f.write(f"Maximum Throughput: {max_throughput:,} Mbps\n")
        f.write(f"Maximum Throughput: {max_throughput/1000:.2f} Gbps\n")
        f.write(f"Execution Time: {duration_ms:.2f} ms\n")
        f.write("\n")
        
        utilization = (max_throughput / total_capacity * 100) if total_capacity > 0 else 0
        f.write(f"Network Utilization: {utilization:.2f}%\n")
        f.write(f"Available Capacity: {total_capacity - max_throughput:,} Mbps\n")
        f.write("\n")
        
        f.write("="*80 + "\n")
        f.write("NETWORK TOPOLOGY STRUCTURE\n")
        f.write("="*80 + "\n\n")
        
        f.write("Hierarchical Network:\n")
        f.write("  Server (1 node)\n")
        f.write("    ↓\n")
        f.write(f"  Edge Routers ({node_types['Edge Router']} nodes)\n")
        f.write("    ↓\n")
        f.write(f"  Core Routers ({node_types['Core Router']} nodes)\n")
        f.write("    ↓\n")
        f.write(f"  Distribution Switches ({node_types['Distribution Switch']} nodes)\n")
        f.write("    ↓\n")
        f.write(f"  Access Switches ({node_types['Access Switch']} nodes)\n")
        f.write("    ↓\n")
        f.write(f"  Clients ({node_types['Client']} nodes)\n")
        f.write("\n")
        
        f.write("="*80 + "\n")
        f.write("END OF REPORT\n")
        f.write("="*80 + "\n")


def save_metrics_file(duration_ms):
    """Save performance metrics"""
    memory_mb = 0
    if PSUTIL_AVAILABLE:
        try:
            process = psutil.Process(os.getpid())
            memory_mb = process.memory_info().rss / 1024 / 1024
        except Exception:
            pass
    
    with open('metrics.txt', 'w') as f:
        f.write("="*60 + "\n")
        f.write("PERFORMANCE METRICS\n")
        f.write("="*60 + "\n\n")
        
        f.write("RUNTIME\n")
        f.write("-" * 60 + "\n")
        f.write(f"Execution Time: {duration_ms:.2f} ms\n")
        f.write("\n")
        
        f.write("MEMORY USAGE\n")
        f.write("-" * 60 + "\n")
        if memory_mb > 0:
            f.write(f"CPU Memory Usage: {memory_mb:.2f} MB\n")
        else:
            f.write("CPU Memory Usage: Not available (psutil not installed)\n")
        f.write("\n")
        
        f.write("="*60 + "\n")
        f.write("Algorithm: Dinic's Algorithm (Max Flow)\n")
        f.write("="*60 + "\n")


if __name__ == "__main__":
    main()
