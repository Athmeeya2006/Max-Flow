import os
import subprocess
import time
import glob
import csv
import sys

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
RESULTS_FILE = "benchmark_results.csv"

ALGORITHMS = {
    "Ford-Fulkerson": {
        "source": os.path.join(BASE_DIR, "ford_fulkerson", "ford_fulkerson.cpp"),
        "exe": os.path.join(BASE_DIR, "ford_fulkerson", "ford_fulkerson.exe")
    },
    "Edmonds-Karp": {
        "source": os.path.join(BASE_DIR, "edmonds_karp", "edmonds_karp.cpp"),
        "exe": os.path.join(BASE_DIR, "edmonds_karp", "edmonds_karp.exe")
    },
    "Dinic": {
        "source": os.path.join(BASE_DIR, "dinic", "dinic.cpp"),
        "exe": os.path.join(BASE_DIR, "dinic", "dinic.exe")
    },
    "Push-Relabel": {
        "source": os.path.join(BASE_DIR, "push_relabel", "push_relabel.cpp"),
        "exe": os.path.join(BASE_DIR, "push_relabel", "push_relabel.exe")
    },
    "Push-Relabel (Gap)": {
        "source": os.path.join(BASE_DIR, "push_relabel", "push_relabel_gap.cpp"),
        "exe": os.path.join(BASE_DIR, "push_relabel", "push_relabel_gap.exe")
    }
}

def compile_algorithms():
    print("Compiling algorithms...")
    for name, config in ALGORITHMS.items():
        print(f"  Compiling {name}...")
        cmd = ["g++", "-std=c++17", "-O2", "-o", config["exe"], config["source"]]
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"    Success")
        except subprocess.CalledProcessError as e:
            print(f"    Error: {e.stderr.decode()}")
            sys.exit(1)

def run_benchmark():
    datasets = sorted(glob.glob(os.path.join(DATASETS_DIR, "*.txt")))
    results = []

    print(f"\nRunning benchmarks on {len(datasets)} datasets...")
    
    # Header for CSV
    with open(RESULTS_FILE, 'w', newline='') as csvfile:
        fieldnames = ['Dataset', 'Nodes', 'Edges', 'Algorithm', 'Time_ms', 'Max_Flow']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for dataset in datasets:
            dataset_name = os.path.basename(dataset)
            print(f"\nDataset: {dataset_name}")
            
            # Get graph info
            with open(dataset, 'r') as f:
                line = f.readline().split()
                if not line: continue
                nodes, edges = line[0], line[1]

            for alg_name, config in ALGORITHMS.items():
                print(f"  Running {alg_name}...", end="", flush=True)
                
                start_time = time.time()
                try:
                    with open(dataset, 'r') as infile:
                        proc = subprocess.run(
                            [config["exe"]], 
                            stdin=infile, 
                            capture_output=True, 
                            text=True,
                            timeout=60 # Timeout for very slow runs
                        )
                    end_time = time.time()
                    
                    if proc.returncode != 0:
                        print(f" FAILED (Return Code {proc.returncode})")
                        continue

                    # Parse output
                    runtime_ms = (end_time - start_time) * 1000
                    max_flow = "N/A"
                    for line in proc.stdout.split('\n'):
                        if "Maximum Flow:" in line:
                            max_flow = line.split(":")[-1].strip()
                            break
                    
                    print(f" {runtime_ms:.2f} ms | Flow: {max_flow}")
                    
                    writer.writerow({
                        'Dataset': dataset_name,
                        'Nodes': nodes,
                        'Edges': edges,
                        'Algorithm': alg_name,
                        'Time_ms': f"{runtime_ms:.2f}",
                        'Max_Flow': max_flow
                    })
                    csvfile.flush()
                    
                except subprocess.TimeoutExpired:
                    print(" TIMEOUT")
                    writer.writerow({
                        'Dataset': dataset_name,
                        'Nodes': nodes,
                        'Edges': edges,
                        'Algorithm': alg_name,
                        'Time_ms': "TIMEOUT",
                        'Max_Flow': "N/A"
                    })
                except Exception as e:
                    print(f" ERROR: {e}")

if __name__ == "__main__":
    compile_algorithms()
    run_benchmark()
    print(f"\nBenchmark complete. Results saved to {RESULTS_FILE}")
