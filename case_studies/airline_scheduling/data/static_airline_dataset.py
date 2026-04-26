import csv
import random
from datetime import datetime, timedelta

# Configuration
NUM_FLIGHTS = 1000
NUM_PILOTS = 250
FLIGHT_DATE = "2024-01-15"

# Aircraft types with realistic distribution
AIRCRAFT_TYPES = [
    {"mfr": "BOEING", "models": ["737-700", "737-800", "737-900", "737 MAX 8", "777-200", "777-300", "787-8", "787-9"], "weight": 0.35},
    {"mfr": "AIRBUS", "models": ["A320-200", "A321-200", "A319-100", "A330-200", "A330-300", "A350-900"], "weight": 0.30},
    {"mfr": "EMBRAER", "models": ["ERJ-175", "ERJ-190", "E175", "E190"], "weight": 0.15},
    {"mfr": "BOMBARDIER", "models": ["CRJ-700", "CRJ-900", "CRJ-200"], "weight": 0.12},
    {"mfr": "MCDONNELL DOUGLAS", "models": ["MD-80", "MD-88", "MD-90"], "weight": 0.08}
]

# Major US airports
AIRPORTS = [
    'ATL', 'DFW', 'DEN', 'ORD', 'LAX', 'CLT', 'MCO', 'LAS', 'PHX', 'MIA',
    'SEA', 'IAH', 'EWR', 'SFO', 'BOS', 'MSP', 'DTW', 'PHL', 'LGA', 'FLL',
    'BWI', 'DCA', 'MDW', 'SLC', 'SAN', 'PDX', 'TPA', 'STL', 'AUS', 'DAL'
]

AIRLINES = ['AA', 'DL', 'UA', 'WN', 'B6', 'NK', 'F9', 'AS']

def generate_tail_number():
    """Generate realistic US aircraft tail number"""
    num = random.randint(1000, 9999)
    letters = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ', k=2))
    return f"N{num}{letters}"

def select_aircraft_type():
    """Select aircraft type based on realistic distribution"""
    rand = random.random()
    cumulative = 0
    for aircraft_type in AIRCRAFT_TYPES:
        cumulative += aircraft_type["weight"]
        if rand <= cumulative:
            model = random.choice(aircraft_type["models"])
            return aircraft_type["mfr"], model
    return AIRCRAFT_TYPES[0]["mfr"], random.choice(AIRCRAFT_TYPES[0]["models"])

def generate_flights(num_flights, date):
    """Generate flight data"""
    flights = []
    tail_to_aircraft = {}
    
    for i in range(num_flights):
        flight_num = random.randint(1000, 9999)
        airline = random.choice(AIRLINES)
        origin = random.choice(AIRPORTS)
        dest = random.choice([a for a in AIRPORTS if a != origin])
        
        tail_num = generate_tail_number()
        
        # Ensure each tail number consistently maps to same aircraft
        if tail_num not in tail_to_aircraft:
            mfr, model = select_aircraft_type()
            tail_to_aircraft[tail_num] = (mfr, model)
        
        dep_hour = random.randint(0, 23)
        dep_minute = random.randint(0, 59)
        dep_time = f"{dep_hour:02d}{dep_minute:02d}"
        
        flights.append({
            "flight_id": f"FL{i+1:06d}",
            "fl_date": date,
            "airline": airline,
            "flight_num": f"{airline}{flight_num}",
            "origin": origin,
            "dest": dest,
            "tail_num": tail_num,
            "dep_time": dep_time
        })
    
    return flights, tail_to_aircraft

def generate_aircraft_registry(tail_to_aircraft):
    """Generate FAA-style aircraft registry"""
    registry = []
    for tail_num, (mfr, model) in tail_to_aircraft.items():
        mfr_mdl_code = f"{mfr[:3]}_{model.replace('-', '').replace(' ', '')}".upper()
        registry.append({
            "n_number": tail_num,
            "mfr": mfr,
            "model": model,
            "mfr_mdl_code": mfr_mdl_code
        })
    return registry

def generate_pilots(num_pilots, tail_to_aircraft):
    """Generate pilot data with qualifications"""
    pilots = []
    unique_aircraft = list(set([f"{mfr} {model}" for mfr, model in tail_to_aircraft.values()]))
    
    for i in range(num_pilots):
        pilot_id = f"P{i+1:05d}"
        base_airport = random.choice(AIRPORTS[:10])  # Concentrate at major hubs
        
        # Pilots have 1-4 qualifications
        num_quals = random.randint(1, min(4, len(unique_aircraft)))
        qualifications = random.sample(unique_aircraft, num_quals)
        
        pilots.append({
            "pilot_id": pilot_id,
            "name": f"Pilot_{i+1}",
            "base_airport": base_airport,
            "qualifications": "|".join(qualifications)
        })
    
    return pilots

def write_csv(filename, data, fieldnames):
    """Write data to CSV file"""
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"✓ Generated {filename} with {len(data)} rows")

# Generate all datasets
print("Generating airline datasets...")
print("=" * 50)

# Step 1: Generate flights
flights, tail_to_aircraft = generate_flights(NUM_FLIGHTS, FLIGHT_DATE)
write_csv('Flights.csv', flights, 
          ['flight_id', 'fl_date', 'airline', 'flight_num', 'origin', 'dest', 'tail_num', 'dep_time'])

# Step 2: Generate aircraft registry
registry = generate_aircraft_registry(tail_to_aircraft)
write_csv('Aircraft_Registry.csv', registry,
          ['n_number', 'mfr', 'model', 'mfr_mdl_code'])

# Step 3: Generate pilots
pilots = generate_pilots(NUM_PILOTS, tail_to_aircraft)
write_csv('Pilots.csv', pilots,
          ['pilot_id', 'name', 'base_airport', 'qualifications'])

print("=" * 50)
print(f"Dataset Summary:")
print(f"  • Flights: {len(flights)}")
print(f"  • Unique Aircraft: {len(registry)}")
print(f"  • Pilots: {len(pilots)}")
print(f"  • Aircraft Types: {len(set([f'{mfr} {model}' for mfr, model in tail_to_aircraft.values()]))}")
print(f"  • Airports: {len(set([f['origin'] for f in flights] + [f['dest'] for f in flights]))}")
print("\n✓ All files generated successfully!")