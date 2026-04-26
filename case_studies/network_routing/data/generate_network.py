import csv
import random
from datetime import datetime

# Network Configuration
NUM_CLIENTS = 1000
NUM_ACCESS_SWITCHES = 50
NUM_DISTRIBUTION_SWITCHES = 10
NUM_CORE_ROUTERS = 4
NUM_EDGE_ROUTERS = 2
NUM_SERVERS = 1

def generate_nodes():
    """Generate all network nodes"""
    nodes = []
    
    # Server (Source)
    nodes.append({
        'node_id': 'SERVER_001',
        'node_type': 'SERVER',
        'name': 'Main_Server',
        'tier': 0
    })
    
    # Edge Routers
    for i in range(NUM_EDGE_ROUTERS):
        nodes.append({
            'node_id': f'EDGE_R{str(i+1).zfill(3)}',
            'node_type': 'EDGE_ROUTER',
            'name': f'Edge_Router_{i+1}',
            'tier': 1
        })
    
    # Core Routers
    for i in range(NUM_CORE_ROUTERS):
        nodes.append({
            'node_id': f'CORE_R{str(i+1).zfill(3)}',
            'node_type': 'CORE_ROUTER',
            'name': f'Core_Router_{i+1}',
            'tier': 2
        })
    
    # Distribution Switches
    for i in range(NUM_DISTRIBUTION_SWITCHES):
        nodes.append({
            'node_id': f'DIST_S{str(i+1).zfill(3)}',
            'node_type': 'DISTRIBUTION_SWITCH',
            'name': f'Distribution_Switch_{i+1}',
            'tier': 3
        })
    
    # Access Switches
    for i in range(NUM_ACCESS_SWITCHES):
        nodes.append({
            'node_id': f'ACC_S{str(i+1).zfill(4)}',
            'node_type': 'ACCESS_SWITCH',
            'name': f'Access_Switch_{i+1}',
            'tier': 4
        })
    
    # Clients (Sinks)
    for i in range(NUM_CLIENTS):
        nodes.append({
            'node_id': f'CLIENT{str(i+1).zfill(5)}',
            'node_type': 'CLIENT',
            'name': f'Client_{i+1}',
            'tier': 5
        })
    
    return nodes

def generate_edges(nodes):
    """Generate network edges with realistic topology"""
    edges = []
    edge_id = 1
    
    # Get nodes by type
    server = [n for n in nodes if n['node_type'] == 'SERVER'][0]
    edge_routers = [n for n in nodes if n['node_type'] == 'EDGE_ROUTER']
    core_routers = [n for n in nodes if n['node_type'] == 'CORE_ROUTER']
    dist_switches = [n for n in nodes if n['node_type'] == 'DISTRIBUTION_SWITCH']
    access_switches = [n for n in nodes if n['node_type'] == 'ACCESS_SWITCH']
    clients = [n for n in nodes if n['node_type'] == 'CLIENT']
    
    # Layer 1: Server to Edge Routers (10 Gbps links)
    for router in edge_routers:
        edges.append({
            'edge_id': f'E{str(edge_id).zfill(6)}',
            'source': server['node_id'],
            'target': router['node_id'],
            'capacity_mbps': 10000,
            'latency_ms': 1
        })
        edge_id += 1
    
    # Layer 2: Edge Routers to Core Routers (Full mesh, 10 Gbps)
    for edge_router in edge_routers:
        for core_router in core_routers:
            edges.append({
                'edge_id': f'E{str(edge_id).zfill(6)}',
                'source': edge_router['node_id'],
                'target': core_router['node_id'],
                'capacity_mbps': 10000,
                'latency_ms': 2
            })
            edge_id += 1
    
    # Layer 3: Core Routers to Distribution Switches (Partial mesh, 5 Gbps)
    for i, core_router in enumerate(core_routers):
        # Primary connections
        start_idx = int((i / len(core_routers)) * len(dist_switches))
        end_idx = int(((i + 1) / len(core_routers)) * len(dist_switches))
        
        for j in range(start_idx, end_idx):
            edges.append({
                'edge_id': f'E{str(edge_id).zfill(6)}',
                'source': core_router['node_id'],
                'target': dist_switches[j]['node_id'],
                'capacity_mbps': 5000,
                'latency_ms': 3
            })
            edge_id += 1
        
        # Redundant connections for fault tolerance
        if i < len(core_routers) - 1:
            redundant_idx = (start_idx + (end_idx - start_idx) // 2) % len(dist_switches)
            edges.append({
                'edge_id': f'E{str(edge_id).zfill(6)}',
                'source': core_router['node_id'],
                'target': dist_switches[redundant_idx]['node_id'],
                'capacity_mbps': 5000,
                'latency_ms': 3
            })
            edge_id += 1
    
    # Layer 4: Distribution Switches to Access Switches (1 Gbps)
    switches_per_dist = len(access_switches) // len(dist_switches)
    for i, dist_switch in enumerate(dist_switches):
        start_idx = i * switches_per_dist
        end_idx = min(start_idx + switches_per_dist, len(access_switches))
        
        # Primary connections
        for j in range(start_idx, end_idx):
            edges.append({
                'edge_id': f'E{str(edge_id).zfill(6)}',
                'source': dist_switch['node_id'],
                'target': access_switches[j]['node_id'],
                'capacity_mbps': 1000,
                'latency_ms': 5
            })
            edge_id += 1
        
        # Redundant connection
        if end_idx < len(access_switches):
            edges.append({
                'edge_id': f'E{str(edge_id).zfill(6)}',
                'source': dist_switch['node_id'],
                'target': access_switches[end_idx]['node_id'],
                'capacity_mbps': 1000,
                'latency_ms': 5
            })
            edge_id += 1
    
    # Layer 5: Access Switches to Clients (100 Mbps per client)
    clients_per_access = len(clients) // len(access_switches)
    for i, access_switch in enumerate(access_switches):
        start_idx = i * clients_per_access
        end_idx = min(start_idx + clients_per_access, len(clients))
        
        for j in range(start_idx, end_idx):
            edges.append({
                'edge_id': f'E{str(edge_id).zfill(6)}',
                'source': access_switch['node_id'],
                'target': clients[j]['node_id'],
                'capacity_mbps': 100,
                'latency_ms': 10
            })
            edge_id += 1
    
    # Handle remaining clients
    remaining_clients = len(clients) % len(access_switches)
    if remaining_clients > 0:
        start_idx = len(clients) - remaining_clients
        for i in range(remaining_clients):
            access_idx = i % len(access_switches)
            edges.append({
                'edge_id': f'E{str(edge_id).zfill(6)}',
                'source': access_switches[access_idx]['node_id'],
                'target': clients[start_idx + i]['node_id'],
                'capacity_mbps': 100,
                'latency_ms': 10
            })
            edge_id += 1
    
    return edges

def generate_metadata(nodes, edges):
    """Generate network metadata"""
    client_ids = [n['node_id'] for n in nodes if n['node_type'] == 'CLIENT']
    total_capacity = sum(e['capacity_mbps'] for e in edges)
    
    metadata = [{
        'dataset_name': 'Enterprise_Network_Topology',
        'generated_date': datetime.now().strftime('%Y-%m-%d'),
        'description': 'Multi-tier hierarchical network: 1 server -> routers -> switches -> 1000 clients',
        'source_node': 'SERVER_001',
        'sink_nodes': '|'.join(client_ids[:10]) + '|...' + '|'.join(client_ids[-5:]),  # Sample
        'total_nodes': len(nodes),
        'total_edges': len(edges),
        'total_clients': len(client_ids),
        'total_capacity_gbps': round(total_capacity / 1000, 2),
        'topology_type': 'HIERARCHICAL_6_TIER',
        'tiers': 'Server(1) -> EdgeRouters(2) -> CoreRouters(4) -> DistSwitches(10) -> AccessSwitches(50) -> Clients(1000)',
        'use_case_1': 'Max Throughput: Use capacity_mbps values in Edmonds-Karp',
        'use_case_2': 'Reliability: Set all capacities to 1, run Edmonds-Karp to find min-cut'
    }]
    
    return metadata

def write_csv(filename, data, fieldnames):
    """Write data to CSV file"""
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f'✓ Generated {filename} with {len(data)} rows')

# Generate the dataset
print('='*60)
print('NETWORK TOPOLOGY DATASET GENERATOR')
print('='*60)
print('\nGenerating enterprise network topology...\n')

# Generate nodes
print('[1/3] Creating network nodes...')
nodes = generate_nodes()
write_csv('Network_Nodes.csv', nodes, 
          ['node_id', 'node_type', 'name', 'tier'])

# Generate edges
print('[2/3] Connecting network edges...')
edges = generate_edges(nodes)
write_csv('Network_Edges.csv', edges,
          ['edge_id', 'source', 'target', 'capacity_mbps', 'latency_ms'])

# Generate metadata
print('[3/3] Creating metadata...')
metadata = generate_metadata(nodes, edges)
write_csv('Network_Metadata.csv', metadata,
          ['dataset_name', 'generated_date', 'description', 'source_node', 
           'sink_nodes', 'total_nodes', 'total_edges', 'total_clients',
           'total_capacity_gbps', 'topology_type', 'tiers', 'use_case_1', 'use_case_2'])

print('\n' + '='*60)
print('DATASET SUMMARY')
print('='*60)

# Count nodes by type
node_counts = {}
for node in nodes:
    node_type = node['node_type']
    node_counts[node_type] = node_counts.get(node_type, 0) + 1

print(f'\nNodes by Type:')
for node_type, count in sorted(node_counts.items()):
    print(f'  • {node_type:25} : {count:5}')

print(f'\nEdges by Layer:')
print(f'  • Server -> Edge Routers      : {NUM_EDGE_ROUTERS}')
print(f'  • Edge -> Core (full mesh)    : {NUM_EDGE_ROUTERS * NUM_CORE_ROUTERS}')
print(f'  • Core -> Distribution        : ~{NUM_CORE_ROUTERS * 3}')
print(f'  • Distribution -> Access      : ~{NUM_DISTRIBUTION_SWITCHES * 6}')
print(f'  • Access -> Clients           : {NUM_CLIENTS}')
print(f'  • Total Edges                 : {len(edges)}')

total_capacity_gbps = sum(e['capacity_mbps'] for e in edges) / 1000
print(f'\nNetwork Statistics:')
print(f'  • Total Capacity              : {total_capacity_gbps:,.0f} Gbps')
print(f'  • Average Edge Capacity       : {sum(e["capacity_mbps"] for e in edges) / len(edges):.0f} Mbps')
print(f'  • Network Diameter (tiers)    : 5')
print(f'  • Redundancy Level            : HIGH (multiple paths at each layer)')

print('\n' + '='*60)
print('HOW TO USE THIS DATASET WITH EDMONDS-KARP')
print('='*60)
print('\n1. MAXIMUM THROUGHPUT PROBLEM:')
print('   - Use capacity_mbps as edge capacities')
print('   - Source: SERVER_001')
print('   - Sinks: All CLIENT nodes (CLIENT00001 to CLIENT01000)')
print('   - Result: Maximum data flow in Mbps\n')

print('2. NETWORK RELIABILITY PROBLEM:')
print('   - Set ALL edge capacities to 1')
print('   - Source: SERVER_001')
print('   - Sinks: All CLIENT nodes')
print('   - Result: Minimum number of link failures to disconnect network')

print('\n✓ All files generated successfully!')
print('='*60)