#!/usr/bin/env python3
"""
Network Routing using Ford-Fulkerson Algorithm (DFS-based)
Finds maximum throughput in a network from server to clients.
"""

import csv
import time
import os
import sys
from collections import defaultdict, deque
from typing import Dict, List, Tuple

# Try to import psutil for memory monitoring (optional)
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

# Increase recursion limit for deep networks
sys.setrecursionlimit(10000)

class FordFulkerson:
    """Ford-Fulkerson algorithm for maximum flow (DFS-based)"""
    
    def __init__(self, n: int):
        self.n = n
        self.graph = defaultdict(lambda: defaultdict(int))
        self.visited = set()
    
    def add_edge(self, u: int, v: int, capacity: int):
        """Add an edge with given capacity"""
        self.graph[u][v] += capacity
    
    def dfs(self, u: int, sink: int, flow: int, parent: Dict[int, int]) -> int:
        """Find augmenting path using DFS"""
        if u == sink:
            return flow
        
        self.visited.add(u)
        
        for v in self.graph[u]:
            if v not in self.visited and self.graph[u][v] > 0:
                parent[v] = u
                new_flow = min(flow, self.graph[u][v])
                pushed = self.dfs(v, sink, new_flow, parent)
                if pushed > 0:
                    return pushed
        
        return 0
    
    def max_flow(self, source: int, sink: int) -> int:
        """Compute maximum flow from source to sink"""
        max_flow_value = 0
        parent = {}
        
        while True:
            self.visited = set()
            parent = {}
            pushed = self.dfs(source, sink, float('inf'), parent)
            
            if pushed == 0:
                break
                
            max_flow_value += pushed
            
            # Update residual capacities
            curr = sink
            while curr != source:
                prev = parent[curr]
                self.graph[prev][curr] -= pushed
                self.graph[curr][prev] += pushed
                curr = prev
                
        return max_flow_value


def read_nodes(csv_path: str) -> Tuple[Dict[str, int], Dict[int, str], str, List[str]]:
    """Read nodes from CSV and create ID mappings"""
    node_to_id = {}
    id_to_node = {}
    source_node = None
    sink_nodes = []
    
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
    
    return node_to_id, id_to_node, source_node, sink_nodes


def read_edges(csv_path: str, node_to_id: Dict[str, int]) -> List[Tuple[int, int, int]]:
    """Read edges from CSV"""
    edges = []
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            source = node_to_id[row['source']]
            target = node_to_id[row['target']]
            capacity = int(row['capacity_mbps'])
            edges.append((source, target, capacity))
    
    return edges


def save_output_file(node_to_id, id_to_node, source_node, sink_nodes, 
                     edges, max_throughput, duration_ms):
    """Save network topology and results"""
    with open('output.txt', 'w') as f:
        f.write("="*80 + "\n")
        f.write("NETWORK ROUTING - FORD-FULKERSON ALGORITHM\n")
        f.write("="*80 + "\n\n")
        
        f.write("NETWORK TOPOLOGY\n")
        f.write("-" * 80 + "\n")
        f.write(f"Total Nodes: {len(node_to_id)}\n")
        f.write(f"Total Edges: {len(edges)}\n")
        f.write(f"Source Node: {source_node}\n")
        f.write(f"Sink Nodes (Clients): {len(sink_nodes)}\n\n")
        
        # Count nodes by type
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
        f.write(f"  Total Link Capacity: {total_capacity:,} Mbps ({total_capacity/1000:.2f} Gbps)\n")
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
        f.write("Algorithm: Ford-Fulkerson (Max Flow)\n")
        f.write("="*60 + "\n")


def main():
    # Load data
    # Adjust paths to point to data directory
    data_dir = '../data'
    if not os.path.exists(data_dir):
        # Fallback if running from a different location
        data_dir = 'case_studies/network_routing/data'
        
    node_to_id, id_to_node, source_node, sink_nodes = read_nodes(
        os.path.join(data_dir, 'Network_Nodes.csv'))
    edges = read_edges(os.path.join(data_dir, 'Network_Edges.csv'), node_to_id)
    
    # Create super sink to connect all clients
    num_nodes = len(node_to_id)
    super_sink = num_nodes
    source_id = node_to_id[source_node]
    
    # Build graph
    ff = FordFulkerson(num_nodes + 1)
    
    for src, dst, cap in edges:
        ff.add_edge(src, dst, cap)
    
    # Connect all clients to super sink with infinite capacity
    for client in sink_nodes:
        client_id = node_to_id[client]
        ff.add_edge(client_id, super_sink, float('inf'))
    
    # Run Ford-Fulkerson
    print("RUNNING FORD-FULKERSON ALGORITHM...")
    start_time = time.time()
    max_throughput = ff.max_flow(source_id, super_sink)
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


if __name__ == "__main__":
    main()
