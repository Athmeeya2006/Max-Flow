#!/usr/bin/env python3
"""
Network Routing using Push-Relabel Algorithm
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


class PushRelabel:
    """Push-Relabel algorithm for maximum flow using FIFO variant"""
    
    def __init__(self, n: int):
        self.n = n
        self.graph = defaultdict(lambda: defaultdict(int))  # adjacency matrix for capacities
        self.height = [0] * n
        self.excess = [0] * n
        self.active = [False] * n
        self.queue = deque()
        
        # Statistics
        self.push_count = 0
        self.relabel_count = 0
    
    def add_edge(self, u: int, v: int, capacity: int):
        """Add an edge with given capacity"""
        self.graph[u][v] += capacity
    
    def push(self, u: int, v: int):
        """Push flow from u to v"""
        flow = min(self.excess[u], self.graph[u][v])
        self.graph[u][v] -= flow
        self.graph[v][u] += flow
        self.excess[u] -= flow
        self.excess[v] += flow
        self.push_count += 1
        
        # If v becomes active and is not source/sink
        if not self.active[v] and self.excess[v] > 0 and v != self.source and v != self.sink:
            self.active[v] = True
            self.queue.append(v)
    
    def relabel(self, u: int):
        """Relabel node u to minimum height + 1"""
        min_height = float('inf')
        for v in self.graph[u]:
            if self.graph[u][v] > 0:
                min_height = min(min_height, self.height[v])
        
        if min_height != float('inf'):
            self.height[u] = min_height + 1
            self.relabel_count += 1
    
    def discharge(self, u: int):
        """Discharge excess flow from node u"""
        while self.excess[u] > 0:
            # Try to push to all neighbors
            pushed = False
            for v in list(self.graph[u].keys()):
                if self.graph[u][v] > 0 and self.height[u] == self.height[v] + 1:
                    self.push(u, v)
                    pushed = True
                    if self.excess[u] == 0:
                        break
            
            # If no push was possible, relabel
            if not pushed:
                self.relabel(u)
    
    def max_flow(self, source: int, sink: int) -> int:
        """Compute maximum flow from source to sink"""
        self.source = source
        self.sink = sink
        
        # Initialize heights: source = n, others = 0
        self.height[source] = self.n
        
        # Initialize preflow: saturate all edges from source
        for v in self.graph[source]:
            if self.graph[source][v] > 0:
                flow = self.graph[source][v]
                self.graph[source][v] = 0
                self.graph[v][source] += flow
                self.excess[v] = flow
                
                # Add to queue if not sink
                if v != sink:
                    self.active[v] = True
                    self.queue.append(v)
        
        # Main loop: process active nodes
        while self.queue:
            u = self.queue.popleft()
            self.active[u] = False
            
            old_height = self.height[u]
            self.discharge(u)
            
            # If height increased significantly, move to front of queue
            if self.height[u] > old_height:
                self.queue.appendleft(u)
                self.active[u] = True
        
        return self.excess[sink]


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
    
    if source_node is None:
        raise ValueError("No SERVER node found in Network_Nodes.csv")
    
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
    push_relabel = PushRelabel(num_nodes + 1)
    
    for src, dst, cap in edges:
        push_relabel.add_edge(src, dst, cap)
    
    # Connect all clients to super sink with effectively large capacity
    INF_CAP = 1000000  # Large capacity for super sink connections
    for client in sink_nodes:
        client_id = node_to_id[client]
        push_relabel.add_edge(client_id, super_sink, INF_CAP)
    
    # Run Push-Relabel
    start_time = time.time()
    max_throughput = push_relabel.max_flow(source_id, super_sink)
    end_time = time.time()
    duration_ms = (end_time - start_time) * 1000
    
    # Save outputs
    save_output_file(node_to_id, id_to_node, source_node, sink_nodes, 
                     edges, max_throughput, duration_ms, push_relabel)
    save_metrics_file(duration_ms, push_relabel)
    
    print(f"Maximum Throughput: {max_throughput} Mbps")
    print(f"Execution Time: {duration_ms:.2f} ms")
    print(f"Push Operations: {push_relabel.push_count:,}")
    print(f"Relabel Operations: {push_relabel.relabel_count:,}")
    print(f"\nOutput saved to: output.txt")
    print(f"Metrics saved to: metrics.txt")


def save_output_file(node_to_id, id_to_node, source_node, sink_nodes, 
                     edges, max_throughput, duration_ms, push_relabel):
    """Save network topology and results"""
    from collections import defaultdict

    with open('output.txt', 'w') as f:
        f.write("="*80 + "\n")
        f.write("NETWORK ROUTING - PUSH-RELABEL ALGORITHM\n")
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
        
        f.write("ALGORITHM STATISTICS\n")
        f.write("-" * 80 + "\n")
        f.write(f"Push Operations: {push_relabel.push_count:,}\n")
        f.write(f"Relabel Operations: {push_relabel.relabel_count:,}\n")
        if push_relabel.push_count > 0:
            ratio = push_relabel.relabel_count / push_relabel.push_count
            f.write(f"Relabel/Push Ratio: {ratio:.2f}\n")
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


def save_metrics_file(duration_ms, push_relabel):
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
        
        f.write("ALGORITHM OPERATIONS\n")
        f.write("-" * 60 + "\n")
        f.write(f"Push Operations: {push_relabel.push_count:,}\n")
        f.write(f"Relabel Operations: {push_relabel.relabel_count:,}\n")
        if push_relabel.push_count > 0:
            ratio = push_relabel.relabel_count / push_relabel.push_count
            f.write(f"Relabel/Push Ratio: {ratio:.2f}\n")
        f.write("\n")
        
        f.write("MEMORY USAGE\n")
        f.write("-" * 60 + "\n")
        if memory_mb > 0:
            f.write(f"CPU Memory Usage: {memory_mb:.2f} MB\n")
        else:
            f.write("CPU Memory Usage: Not available (psutil not installed)\n")
        f.write("\n")
        
        f.write("="*60 + "\n")
        f.write("Algorithm: Push-Relabel (FIFO variant)\n")
        f.write("="*60 + "\n")


if __name__ == "__main__":
    main()
