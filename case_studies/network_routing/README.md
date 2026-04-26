# Case Study 1: Network Bandwidth Optimization

# Case Study 1: Network Routing and Reliability

## Problem Description
Analyze and optimize network routing between cities with multiple redundant paths to ensure reliable data transmission even during link failures.

## Scenario
A data center has:
- 1 Main Server (source)
- 2 Routers for load distribution
- 2 Switches for final distribution
- Client pool (sink)

Each link has a maximum bandwidth capacity in Mbps.

## Network Topology
```
Server(0) → Router1(1) → Switch1(3) → Clients(5)
         ↘ Router2(2) ↗ Switch2(4) ↗
```

## Algorithm Used
**Edmonds-Karp Algorithm**
- Time Complexity: O(VE²)
- Guaranteed to find the maximum flow
- Uses BFS to find shortest augmenting paths

## Real-World Applications
1. **Content Delivery Networks (CDN)**
   - Optimize content distribution to users
   - Minimize latency and maximize throughput

2. **Data Center Traffic Engineering**
   - Balance load across multiple paths
   - Identify and resolve bottlenecks

3. **Cloud Computing**
   - Resource allocation between services
   - Inter-datacenter communication optimization

4. **Network Capacity Planning**
   - Determine infrastructure upgrade priorities
   - Cost-benefit analysis of link upgrades

## Compilation and Execution
```bash
cd case_studies/network_bandwidth
g++ -std=c++17 -O2 -Wall -I../../ main.cpp -o network_bandwidth
./network_bandwidth
```

## Expected Output
The program will:
1. Display the network topology
2. Run Edmonds-Karp algorithm
3. Report maximum throughput
4. Provide analysis and recommendations
5. Suggest practical improvements
