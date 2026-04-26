# Case Study 3: Airline Crew Scheduling

## Problem Description
Assign pilots to flights based on qualifications using bipartite matching through maximum flow.

## Scenario
An airline has:
- 5 Pilots with different qualifications
- 6 Scheduled flights
- Each pilot can fly maximum 1 flight per day
- Each flight needs exactly 1 pilot
- Pilots have specific route qualifications

## Problem Formulation

### Bipartite Graph
```
Source → Pilots → Flights → Sink
```

### Constraints
1. **Pilot Constraint**: Each pilot can be assigned to at most 1 flight
2. **Flight Constraint**: Each flight needs exactly 1 pilot
3. **Qualification Constraint**: Pilot can only fly qualified routes

## Algorithm Used
**Edmonds-Karp Algorithm**
- Solves bipartite matching via maximum flow
- Time Complexity: O(VE²)
- Guarantees optimal assignment

## Why Maximum Flow for Matching?

The bipartite matching problem can be reduced to maximum flow:
1. Add source connected to all pilots (capacity 1)
2. Add edges from pilots to qualified flights (capacity 1)
3. Add edges from flights to sink (capacity 1)
4. Maximum flow = Maximum matching

## Pilot Qualifications Matrix

| Pilot | LA→NY | NY→CHI | CHI→SF | SF→SEA | SEA→LA | LA→CHI |
|-------|-------|--------|--------|--------|--------|--------|
| Alice |   ✓   |   ✓    |        |   ✓    |        |        |
| Bob   |       |   ✓    |   ✓    |        |        |   ✓    |
| Carol |   ✓   |        |        |   ✓    |   ✓    |        |
| Dave  |       |        |   ✓    |        |   ✓    |   ✓    |
| Eve   |       |   ✓    |        |   ✓    |        |   ✓    |

## Real-World Considerations

### 1. Regulatory Compliance
- **Duty Hours**: Pilots can't exceed 8-10 hours/day
- **Rest Periods**: Minimum 10-12 hours between flights
- **Monthly Limits**: Maximum flight hours per month
- **Currency**: Recent experience on specific aircraft

### 2. Operational Factors
- **Base Assignments**: Pilots assigned to specific airports
- **Seniority**: Senior pilots get preference
- **Training**: Recurrent training requirements
- **Leave**: Vacation and sick leave

### 3. Cost Optimization
- **Positioning**: Minimize deadhead flights
- **Overtime**: Avoid expensive overtime
- **Accommodation**: Hotel costs for layovers
- **Crew Pairing**: Efficient multi-day sequences

## Extensions

### Multi-Day Scheduling
- Sequence of flights over multiple days
- Pairings (round-trips) and rotations
- Home base return requirements

### Reserve Pilots
- Standby crew for disruptions
- Call-out probability modeling
- Reserve coverage optimization

### Real-Time Updates
- Flight delays and cancellations
- Pilot illness or unavailability
- Re-optimization algorithms

## Business Applications Beyond Airlines

### 1. Healthcare
- **Doctor-Shift Assignment**
- **Nurse Scheduling**
- Specialty requirements matching

### 2. Manufacturing
- **Worker-Machine Assignment**
- **Skill-based task allocation**
- Shift planning

### 3. Education
- **Teacher-Course Assignment**
- **Room-Time Slot Allocation**
- Lab supervisor scheduling

### 4. Logistics
- **Driver-Route Assignment**
- **Truck-Delivery Matching**
- Warehouse staff allocation

### 5. Sports
- **Referee-Game Assignment**
- **Venue-Event Matching**
- Tournament scheduling

## Compilation and Execution
```bash
cd case_studies/crew_scheduling
g++ -std=c++17 -O2 -Wall -I../../ main.cpp -o crew_scheduling
./crew_scheduling
```

## Expected Output
The program provides:
1. Optimal pilot-flight assignment
2. Maximum number of staffed flights
3. Coverage analysis
4. Bottleneck identification
5. Operational recommendations
6. Compliance considerations

## Key Insights
- **Optimal Solution**: Guaranteed by max flow algorithm
- **Scalability**: Handles hundreds of pilots and flights
- **Flexibility**: Easy to add constraints
- **Real-time**: Fast enough for operational use
