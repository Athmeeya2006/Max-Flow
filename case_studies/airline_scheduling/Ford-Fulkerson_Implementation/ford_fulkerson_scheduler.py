#!/usr/bin/env python3
"""
Airline Pilot Scheduling using Ford-Fulkerson Algorithm (DFS-based)
Solves the bipartite matching problem of assigning pilots to flights
based on their aircraft qualifications.
"""

import csv
import time
import os
import sys
from collections import defaultdict
from typing import List, Dict, Set, Tuple

# Try to import psutil for memory monitoring (optional)
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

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
    
    def get_assignments(self, num_pilots: int, num_flights: int) -> List[Tuple[int, int]]:
        """Extract pilot-to-flight assignments from residual graph.
        Returns list of (pilot_index, flight_index) tuples."""
        assignments = []
        # Pilot nodes are 1 to num_pilots
        # Flight nodes are (num_pilots + 1) to (num_pilots + num_flights)
        for pilot_node in range(1, num_pilots + 1):
            for flight_node in range(num_pilots + 1, num_pilots + num_flights + 1):
                # If there's a backward edge with flow, there's an assignment
                if self.graph[flight_node][pilot_node] > 0:
                    pilot_idx = pilot_node - 1
                    flight_idx = flight_node - num_pilots - 1
                    assignments.append((pilot_idx, flight_idx))
        return assignments

class Pilot:
    """Pilot data structure"""
    def __init__(self, pilot_id: str, name: str, base_airport: str, qualifications: Set[str]):
        self.pilot_id = pilot_id
        self.name = name
        self.base_airport = base_airport
        self.qualifications = qualifications

class Flight:
    """Flight data structure"""
    def __init__(self, flight_id: str, airline: str, flight_num: str, 
                 origin: str, dest: str, tail_num: str, dep_time: str, aircraft_type: str):
        self.flight_id = flight_id
        self.airline = airline
        self.flight_num = flight_num
        self.origin = origin
        self.dest = dest
        self.tail_num = tail_num
        self.dep_time = dep_time
        self.aircraft_type = aircraft_type

def read_aircraft_registry(filename: str) -> Dict[str, str]:
    """Read aircraft registry and map tail numbers to aircraft types"""
    registry = {}
    try:
        with open(filename, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                tail_num = row['n_number']
                mfr = row['mfr']
                model = row['model']
                registry[tail_num] = f"{mfr} {model}"
    except FileNotFoundError:
        print(f"Error: Cannot open {filename}")
    return registry

def read_pilots(filename: str) -> List[Pilot]:
    """Read pilot data from CSV"""
    pilots = []
    try:
        with open(filename, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                pilot_id = row['pilot_id']
                name = row['name']
                base_airport = row['base_airport']
                qualifications = set(row['qualifications'].split('|'))
                pilots.append(Pilot(pilot_id, name, base_airport, qualifications))
    except FileNotFoundError:
        print(f"Error: Cannot open {filename}")
    return pilots

def read_flights(filename: str, registry: Dict[str, str]) -> List[Flight]:
    """Read flight data from CSV"""
    flights = []
    try:
        with open(filename, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                flight_id = row['flight_id']
                airline = row['airline']
                flight_num = row['flight_num']
                origin = row['origin']
                dest = row['dest']
                tail_num = row['tail_num']
                dep_time = row['dep_time']
                aircraft_type = registry.get(tail_num, "Unknown")
                flights.append(Flight(flight_id, airline, flight_num, 
                                    origin, dest, tail_num, dep_time, aircraft_type))
    except FileNotFoundError:
        print(f"Error: Cannot open {filename}")
    return flights

def print_section(title: str):
    """Print section header"""
    print(f"\n{title}")
    print("=" * len(title))

def save_output_file(pilots, flights, assignments, num_pilots, num_flights, max_staffed,
                     duration_ms):
    """Save detailed output to file with airline schedule"""
    with open('output.txt', 'w') as f:
        f.write("="*80 + "\n")
        f.write("AIRLINE PILOT SCHEDULING - FORD-FULKERSON ALGORITHM\n")
        f.write("="*80 + "\n\n")
        
        f.write("SUMMARY\n")
        f.write("-" * 80 + "\n")
        f.write(f"Total Flights: {num_flights}\n")
        f.write(f"Available Pilots: {num_pilots}\n")
        f.write(f"Staffed Flights: {max_staffed}\n")
        f.write(f"Unstaffed Flights: {num_flights - max_staffed}\n")
        f.write(f"Staffing Rate: {(max_staffed * 100.0 / num_flights):.2f}%\n")
        f.write(f"Execution Time: {duration_ms:.2f} ms\n\n")
        
        f.write("="*80 + "\n")
        f.write("AIRLINE SCHEDULE - PILOT ASSIGNMENTS\n")
        f.write("="*80 + "\n\n")
        
        if assignments:
            # Sort assignments by flight number for better readability
            sorted_assignments = sorted(assignments, key=lambda x: flights[x[1]].flight_num)
            
            f.write(f"{'No.':<5} {'Pilot':<25} {'Flight':<10} {'Route':<15} {'Aircraft':<20} {'Departure':<10}\n")
            f.write("-" * 80 + "\n")
            
            for idx, (pilot_idx, flight_idx) in enumerate(sorted_assignments, 1):
                pilot = pilots[pilot_idx]
                flight = flights[flight_idx]
                route = f"{flight.origin}→{flight.dest}"
                
                f.write(f"{idx:<5} {pilot.name:<25} {flight.flight_num:<10} "
                       f"{route:<15} {flight.aircraft_type:<20} {flight.dep_time:<10}\n")
            
            f.write("\n")
            f.write(f"Total Assignments: {len(assignments)}\n")
        else:
            f.write("No flight assignments could be made.\n")
        
        f.write("\n")
        f.write("="*80 + "\n")
        f.write("UNASSIGNED FLIGHTS\n")
        f.write("="*80 + "\n\n")
        
        # Find unassigned flights
        assigned_flight_indices = set(flight_idx for _, flight_idx in assignments)
        unassigned_flights = [(i, flights[i]) for i in range(num_flights) 
                             if i not in assigned_flight_indices]
        
        if unassigned_flights:
            f.write(f"{'Flight':<10} {'Route':<15} {'Aircraft':<20} {'Departure':<10} {'Qualified Pilots':<15}\n")
            f.write("-" * 80 + "\n")
            
            for idx, flight in unassigned_flights[:50]:  # Show first 50
                route = f"{flight.origin}→{flight.dest}"
                qualified_count = sum(1 for p in pilots if flight.aircraft_type in p.qualifications)
                
                f.write(f"{flight.flight_num:<10} {route:<15} {flight.aircraft_type:<20} "
                       f"{flight.dep_time:<10} {qualified_count:<15}\n")
            
            if len(unassigned_flights) > 50:
                f.write(f"\n... and {len(unassigned_flights) - 50} more unassigned flights\n")
            
            f.write(f"\nTotal Unassigned: {len(unassigned_flights)}\n")
        else:
            f.write("All flights have been assigned!\n")
        
        f.write("\n")
        f.write("="*80 + "\n")
        f.write("END OF SCHEDULE\n")
        f.write("="*80 + "\n")

def save_metrics_file(duration_ms):
    """Save performance metrics to file"""
    # Get memory usage if psutil is available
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
            f.write("\nNote: Install psutil for memory monitoring:\n")
            f.write("  pip install psutil\n")
        f.write("\n")
        
        f.write("="*60 + "\n")
        f.write("Algorithm: Ford-Fulkerson (Max Flow)\n")
        f.write("="*60 + "\n")

def main():
    # Read data files
    print("Loading datasets from CSV files...")
    # Adjust paths to point to data directory
    data_dir = '../data'
    if not os.path.exists(data_dir):
        # Fallback if running from a different location
        data_dir = 'case_studies/airline_scheduling/data'
    
    registry = read_aircraft_registry(os.path.join(data_dir, 'Aircraft_Registry.csv'))
    pilots = read_pilots(os.path.join(data_dir, 'Pilots.csv'))
    flights = read_flights(os.path.join(data_dir, 'Flights.csv'), registry)
    
    # Build statistics
    unique_aircraft_types = set()
    unique_airports = set()
    aircraft_type_count = defaultdict(int)
    pilot_qual_distribution = defaultdict(int)
    
    for flight in flights:
        unique_aircraft_types.add(flight.aircraft_type)
        unique_airports.add(flight.origin)
        unique_airports.add(flight.dest)
        aircraft_type_count[flight.aircraft_type] += 1
    
    for pilot in pilots:
        pilot_qual_distribution[len(pilot.qualifications)] += 1
        unique_aircraft_types.update(pilot.qualifications)
    
    print_section("DATASET STATISTICS:")
    print(f"  Pilots: {len(pilots)}")
    print(f"  Flights: {len(flights)}")
    print(f"  Unique Aircraft Types: {len(unique_aircraft_types)}")
    print(f"  Airports: {len(unique_airports)}\n")
    
    print("  Pilot Qualification Distribution:")
    for num_quals in sorted(pilot_qual_distribution.keys()):
        count = pilot_qual_distribution[num_quals]
        print(f"    {num_quals} qualifications: {count} pilots")
    print()
    
    print("  Top 10 Most Common Aircraft Types:")
    sorted_aircraft = sorted(aircraft_type_count.items(), key=lambda x: x[1], reverse=True)
    for i, (aircraft_type, count) in enumerate(sorted_aircraft[:10]):
        print(f"    {count:4d} flights: {aircraft_type}")
    print()
    
    # Build bipartite graph
    print_section("BUILDING BIPARTITE GRAPH:")
    
    num_pilots = len(pilots)
    num_flights = len(flights)
    n = num_pilots + num_flights + 2  # +2 for source and sink
    source = 0
    sink = n - 1
    
    print(f"  Graph nodes: {n}")
    print(f"    - Source: node 0")
    print(f"    - Pilots: nodes 1 to {num_pilots}")
    print(f"    - Flights: nodes {num_pilots + 1} to {num_pilots + num_flights}")
    print(f"    - Sink: node {sink}\n")
    
    scheduler = FordFulkerson(n)
    
    # Step 1: Connect source to all pilots (capacity 1)
    print("  Step 1: Connecting source to pilots...")
    for i in range(num_pilots):
        scheduler.add_edge(source, i + 1, 1)
    print(f"    Added {num_pilots} edges (source → pilots)")
    
    # Step 2: Connect pilots to flights they're qualified for
    print("  Step 2: Connecting pilots to qualified flights...")
    total_qualifications = 0
    qualified_count = 0
    
    for i, pilot in enumerate(pilots):
        for j, flight in enumerate(flights):
            total_qualifications += 1
            if flight.aircraft_type in pilot.qualifications:
                scheduler.add_edge(i + 1, num_pilots + 1 + j, 1)
                qualified_count += 1
    
    print(f"    Added {qualified_count} edges (pilots → flights)")
    match_rate = (qualified_count * 100.0 / total_qualifications) if total_qualifications > 0 else 0
    print(f"    Qualification match rate: {match_rate:.2f}%")
    
    # Step 3: Connect all flights to sink
    print("  Step 3: Connecting flights to sink...")
    for i in range(num_flights):
        scheduler.add_edge(num_pilots + 1 + i, sink, 1)
    print(f"    Added {num_flights} edges (flights → sink)\n")
    
    total_edges = num_pilots + qualified_count + num_flights
    print(f"  Total edges in graph: {total_edges}\n")
    
    # Run Ford-Fulkerson algorithm
    print("RUNNING FORD-FULKERSON ALGORITHM...")
    
    start_time = time.time()
    max_staffed = scheduler.max_flow(source, sink)
    end_time = time.time()
    duration_ms = (end_time - start_time) * 1000
    
    # Extract pilot-to-flight assignments
    assignments = scheduler.get_assignments(num_pilots, num_flights)
    
    print_section("PERFORMANCE METRICS:")
    print(f"  Execution Time: {duration_ms:.2f} ms")
    
    print_section("RESOURCE UTILIZATION:")
    pilot_util = (max_staffed * 100.0 / num_pilots) if num_pilots > 0 else 0
    print(f"  Pilot Utilization: {pilot_util:.2f}%")
    print(f"  Active Pilots: {max_staffed} / {num_pilots}")
    print(f"  Idle Pilots: {num_pilots - max_staffed}\n")
    
    # Generate detailed report
    print_section("DETAILED ANALYSIS:")
    
    # Find unstaffed flights
    if max_staffed < num_flights:
        # print("\n  Sample of Unstaffed Flights:")
        unstaffed_sample = []
        for flight in flights[:min(5, num_flights)]:
            qualified_pilots_count = sum(1 for p in pilots if flight.aircraft_type in p.qualifications)
            unstaffed_sample.append((flight, qualified_pilots_count))
        
    aircraft_demand = {}
    for flight in flights:
        aircraft_demand[flight.aircraft_type] = aircraft_demand.get(flight.aircraft_type, 0) + 1
    
    pilot_supply = {}
    for pilot in pilots:
        for qual in pilot.qualifications:
            pilot_supply[qual] = pilot_supply.get(qual, 0) + 1
    
    all_types = set(aircraft_demand.keys()) | set(pilot_supply.keys())
    critical_types = []
    
    for aircraft_type in sorted(all_types):
        demand = aircraft_demand.get(aircraft_type, 0)
        supply = pilot_supply.get(aircraft_type, 0)
        if demand > supply:
            critical_types.append((aircraft_type, demand, supply))
    
    # Save detailed output to file
    save_output_file(pilots, flights, assignments, num_pilots, num_flights, max_staffed, 
                     duration_ms)
    
    # Save metrics to file
    save_metrics_file(duration_ms)
    
    print("Output saved to: output.txt")
    print("Metrics saved to: metrics.txt\n")

if __name__ == "__main__":
    main()
