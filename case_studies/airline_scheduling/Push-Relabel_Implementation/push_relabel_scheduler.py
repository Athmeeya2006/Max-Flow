#!/usr/bin/env python3
"""
Airline Pilot Scheduling using Push-Relabel Algorithm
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
    
    def get_assignments(self, num_pilots: int, num_flights: int) -> List[Tuple[int, int]]:
        """Extract pilot-to-flight assignments from residual graph.
        Returns list of (pilot_index, flight_index) tuples."""
        assignments = []
        # Pilot nodes are 1 to num_pilots
        # Flight nodes are (num_pilots + 1) to (num_pilots + num_flights)
        flight_start_node = num_pilots + 1
        flight_end_node = num_pilots + num_flights
        
        for pilot_node in range(1, num_pilots + 1):
            for flight_node in range(flight_start_node, flight_end_node + 1):
                # If there's a backward edge with flow, there's an assignment
                if self.graph[flight_node][pilot_node] > 0:
                    pilot_idx = pilot_node - 1
                    flight_idx = flight_node - flight_start_node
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
    registry: Dict[str, str] = {}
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
    pilots: List[Pilot] = []
    try:
        with open(filename, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                pilot_id = row['pilot_id']
                name = row['name']
                base_airport = row['base_airport']
                qualifications = set(row['qualifications'].split('|')) if row['qualifications'] else set()
                pilots.append(Pilot(pilot_id, name, base_airport, qualifications))
    except FileNotFoundError:
        print(f"Error: Cannot open {filename}")
    return pilots


def read_flights(filename: str, registry: Dict[str, str]) -> List[Flight]:
    """Read flight data from CSV"""
    flights: List[Flight] = []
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
                     duration_ms, push_relabel):
    """Save detailed output to file with airline schedule"""
    with open('output.txt', 'w') as f:
        f.write("="*80 + "\n")
        f.write("AIRLINE PILOT SCHEDULING - PUSH-RELABEL ALGORITHM\n")
        f.write("="*80 + "\n\n")

        f.write("SUMMARY\n")
        f.write("-" * 80 + "\n")
        f.write(f"Total Flights: {num_flights}\n")
        f.write(f"Available Pilots: {num_pilots}\n")
        f.write(f"Staffed Flights: {max_staffed}\n")
        f.write(f"Unstaffed Flights: {num_flights - max_staffed}\n")
        f.write(f"Staffing Rate: {(max_staffed * 100.0 / num_flights):.2f}%\n")
        f.write(f"Execution Time: {duration_ms:.2f} ms\n\n")

        f.write("ALGORITHM STATISTICS\n")
        f.write("-" * 80 + "\n")
        f.write(f"Push Operations: {push_relabel.push_count:,}\n")
        f.write(f"Relabel Operations: {push_relabel.relabel_count:,}\n")
        if push_relabel.push_count > 0:
            ratio = push_relabel.relabel_count / push_relabel.push_count
            f.write(f"Relabel/Push Ratio: {ratio:.2f}\n")
        f.write("\n")

        f.write("="*80 + "\n")
        f.write("AIRLINE SCHEDULE - PILOT ASSIGNMENTS\n")
        f.write("="*80 + "\n\n")

        if assignments:
            # Sort assignments by flight number for better readability
            sorted_assignments = sorted(assignments, key=lambda x: flights[x[1]].flight_num)

            f.write(f"{'No.':<5} {'Pilot':<25} {'Flight':<10} {'Route':<15} "
                    f"{'Aircraft':<20} {'Departure':<10}\n")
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
            f.write(f"{'Flight':<10} {'Route':<15} {'Aircraft':<20} "
                    f"{'Departure':<10} {'Qualified Pilots':<15}\n")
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


def save_metrics_file(duration_ms, push_relabel):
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
            f.write("\nNote: Install psutil for memory monitoring:\n")
            f.write("  pip install psutil\n")
        f.write("\n")

        f.write("="*60 + "\n")
        f.write("Algorithm: Push-Relabel (FIFO variant)\n")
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
        print(f"    {i+1}. {aircraft_type}: {count} flights")

    # Build bipartite graph for maximum bipartite matching
    print_section("BUILDING BIPARTITE MATCHING GRAPH")
    
    num_pilots = len(pilots)
    num_flights = len(flights)
    
    # Nodes: 0=source, 1..num_pilots=pilots, (num_pilots+1)..(num_pilots+num_flights)=flights, last=sink
    total_nodes = 1 + num_pilots + num_flights + 1
    source = 0
    sink = total_nodes - 1
    
    graph = PushRelabel(total_nodes)
    
    # Add edges from source to pilots (capacity 1)
    for i in range(num_pilots):
        pilot_node = i + 1
        graph.add_edge(source, pilot_node, 1)
    
    # Add edges from flights to sink (capacity 1)
    for i in range(num_flights):
        flight_node = num_pilots + 1 + i
        graph.add_edge(flight_node, sink, 1)
    
    # Add edges from pilots to flights they're qualified for
    compatibility_edges = 0
    for pilot_idx, pilot in enumerate(pilots):
        pilot_node = pilot_idx + 1
        for flight_idx, flight in enumerate(flights):
            flight_node = num_pilots + 1 + flight_idx
            if flight.aircraft_type in pilot.qualifications:
                graph.add_edge(pilot_node, flight_node, 1)
                compatibility_edges += 1
    
    print(f"Graph nodes: {total_nodes}")
    print(f"Source-to-pilot edges: {num_pilots}")
    print(f"Flight-to-sink edges: {num_flights}")
    print(f"Pilot-to-flight compatibility edges: {compatibility_edges}")
    print(f"Total edges: {num_pilots + num_flights + compatibility_edges}")

    # Solve max flow = max bipartite matching
    print_section("SOLVING MAXIMUM BIPARTITE MATCHING")
    start_time = time.time()
    max_staffed = graph.max_flow(source, sink)
    end_time = time.time()
    duration_ms = (end_time - start_time) * 1000

    # Extract assignments
    assignments = graph.get_assignments(num_pilots, num_flights)

    # Print results
    print(f"Maximum staffed flights: {max_staffed}")
    print(f"Staffing rate: {(max_staffed * 100.0 / num_flights):.2f}%")
    print(f"Execution time: {duration_ms:.2f} ms")
    print(f"Push operations: {graph.push_count:,}")
    print(f"Relabel operations: {graph.relabel_count:,}")

    # Save output files
    save_output_file(pilots, flights, assignments, num_pilots, num_flights, 
                     max_staffed, duration_ms, graph)
    save_metrics_file(duration_ms, graph)
    
    print(f"\nOutput saved to: output.txt")
    print(f"Metrics saved to: metrics.txt")


if __name__ == "__main__":
    main()
