#!/usr/bin/env python3
"""
Airline Pilot Scheduling using Hopcroft-Karp Algorithm
Solves the bipartite matching problem of assigning pilots to flights
based on their aircraft qualifications.
"""

import csv
import time
import os
from collections import defaultdict, deque
from typing import List, Dict, Set, Tuple

# Try to import psutil for memory monitoring (optional)
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

class HopcroftKarp:
    """Hopcroft-Karp algorithm for maximum bipartite matching"""
    
    def __init__(self, u_count: int, v_count: int):
        self.u_count = u_count  # Number of nodes in set U (Pilots)
        self.v_count = v_count  # Number of nodes in set V (Flights)
        self.adj = defaultdict(list) # Adjacency list for U -> V
        self.pair_u = {} # Matching for U
        self.pair_v = {} # Matching for V
        self.dist = {}   # Distance to NIL (dummy node)
        
    def add_edge(self, u: int, v: int):
        """Add an edge from u (1-based) to v (1-based)"""
        # Internal 1-based indexing for U and V
        self.adj[u].append(v)
        
    def bfs(self) -> bool:
        """BFS to find augmenting paths"""
        queue = deque()
        for u in range(1, self.u_count + 1):
            if u not in self.pair_u:
                self.dist[u] = 0
                queue.append(u)
            else:
                self.dist[u] = float('inf')
        
        self.dist[0] = float('inf') # 0 represents NIL
        
        while queue:
            u = queue.popleft()
            if self.dist[u] < self.dist[0]:
                for v in self.adj[u]:
                    if v in self.pair_v:
                        next_u = self.pair_v[v]
                        if self.dist[next_u] == float('inf'):
                            self.dist[next_u] = self.dist[u] + 1
                            queue.append(next_u)
                    else:
                        self.dist[0] = self.dist[u] + 1
        
        return self.dist[0] != float('inf')
    
    def dfs(self, u: int) -> bool:
        """DFS to find augmenting paths in the layered graph"""
        if u != 0:
            for v in self.adj[u]:
                next_u = self.pair_v.get(v, 0)
                if self.dist[next_u] == self.dist[u] + 1:
                    if self.dfs(next_u):
                        self.pair_v[v] = u
                        self.pair_u[u] = v
                        return True
            self.dist[u] = float('inf')
            return False
        return True
    
    def max_matching(self) -> int:
        """Compute maximum matching"""
        matching = 0
        while self.bfs():
            for u in range(1, self.u_count + 1):
                if u not in self.pair_u:
                    if self.dfs(u):
                        matching += 1
        return matching
    
    def get_assignments(self) -> List[Tuple[int, int]]:
        """Extract pilot-to-flight assignments.
        Returns list of (pilot_index, flight_index) tuples (0-based)."""
        assignments = []
        for v, u in self.pair_v.items():
            # u is pilot (1-based), v is flight (1-based)
            assignments.append((u - 1, v - 1))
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
        f.write("AIRLINE PILOT SCHEDULING - HOPCROFT-KARP ALGORITHM\n")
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
        f.write("Algorithm: Hopcroft-Karp (Max Matching)\n")
        f.write("="*60 + "\n")

def main():
    # Read data files
    print("Loading datasets from CSV files...")
    registry = read_aircraft_registry('../data/Aircraft_Registry.csv')
    pilots = read_pilots('../data/Pilots.csv')
    flights = read_flights('../data/Flights.csv', registry)
    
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
    
    print(f"  Set U (Pilots): {num_pilots}")
    print(f"  Set V (Flights): {num_flights}\n")
    
    scheduler = HopcroftKarp(num_pilots, num_flights)
    
    # Connect pilots to flights they're qualified for
    print("  Connecting pilots to qualified flights...")
    total_qualifications = 0
    qualified_count = 0
    
    for i, pilot in enumerate(pilots):
        for j, flight in enumerate(flights):
            total_qualifications += 1
            if flight.aircraft_type in pilot.qualifications:
                # Add edge from pilot i+1 to flight j+1
                scheduler.add_edge(i + 1, j + 1)
                qualified_count += 1
    
    print(f"    Added {qualified_count} edges (pilots → flights)")
    match_rate = (qualified_count * 100.0 / total_qualifications) if total_qualifications > 0 else 0
    print(f"    Qualification match rate: {match_rate:.2f}%")
    
    # Run Hopcroft-Karp algorithm
    print("RUNNING HOPCROFT-KARP ALGORITHM...")
    
    start_time = time.time()
    max_staffed = scheduler.max_matching()
    end_time = time.time()
    duration_ms = (end_time - start_time) * 1000
    
    # Extract pilot-to-flight assignments
    assignments = scheduler.get_assignments()
    
    print_section("PERFORMANCE METRICS:")
    print(f"  Execution Time: {duration_ms:.2f} ms")
    
    print_section("RESOURCE UTILIZATION:")
    pilot_util = (max_staffed * 100.0 / num_pilots) if num_pilots > 0 else 0
    print(f"  Pilot Utilization: {pilot_util:.2f}%")
    print(f"  Active Pilots: {max_staffed} / {num_pilots}")
    print(f"  Idle Pilots: {num_pilots - max_staffed}\n")
    
    # Generate detailed report
    print_section("DETAILED ANALYSIS:")
    
    # Save detailed output to file
    save_output_file(pilots, flights, assignments, num_pilots, num_flights, max_staffed, 
                     duration_ms)
    
    # Save metrics to file
    save_metrics_file(duration_ms)
    
    print("Output saved to: output.txt")
    print("Metrics saved to: metrics.txt\n")

if __name__ == "__main__":
    main()
