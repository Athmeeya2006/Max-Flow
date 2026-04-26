import os
import subprocess
import sys
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CASE_STUDIES_DIR = os.path.join(BASE_DIR, "case_studies")

CASE_STUDIES = {
    "airline_scheduling": [
        ("Edmonds-Karp", "Edmonds-Karp_Implementation/edmonds_karp_scheduler.py"),
        ("Dinic", "dinic/dinics.py"),
        ("Push-Relabel", "Push-Relabel_Implementation/push_relabel_scheduler.py"),
        ("Hopcroft-Karp", "Hopcroft-Karp_Implementation/hopcroft_karp_scheduler.py")
    ],
    "image_segmentation": [
        ("Edmonds-Karp", "Edmonds-Karp_Implementation/edmonds_karp_segmentation.py"),
        ("Dinic", "Dinic/dinics.py"),
        ("Push-Relabel", "Push-Relabel_Implementation/push_relabel_segmentation.py"),
        ("Boykov-Kolmogorov", "Boykov-Kolmogorov_Implementation/boykov_kolmogorov_segmentation.py")
    ],
    "network_routing": [
        ("Edmonds-Karp", "Edmonds-Karp_Implementation/edmonds_karp_network.py"),
        ("Dinic", "Dinic/dinics.py"),
        ("Push-Relabel", "Push-Relabel_Implementation/push_relabel_network.py")
    ]
}

def run_case_studies():
    print("Running Case Studies...")
    
    results = {}

    for study, scripts in CASE_STUDIES.items():
        print(f"\n=== {study} ===")
        results[study] = {}
        study_dir = os.path.join(CASE_STUDIES_DIR, study)
        
        for alg_name, script_rel_path in scripts:
            script_path = os.path.join(study_dir, script_rel_path)
            if not os.path.exists(script_path):
                print(f"  Warning: Script not found: {script_path}")
                continue
                
            print(f"  Running {alg_name}...", end="", flush=True)
            
            try:
                # Run script and capture stdout/stderr
                # Most scripts print metrics to stdout or save to file
                # We'll just run them to ensure they generate their output files/logs
                # and maybe capture the last few lines of output which usually contain the summary
                
                proc = subprocess.run(
                    [sys.executable, script_path],
                    cwd=os.path.dirname(script_path), # Run in script's dir
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                if proc.returncode == 0:
                    print(" Done")
                    # Store output for analysis (simplified)
                    results[study][alg_name] = "Success"
                else:
                    print(" Failed")
                    print(proc.stderr)
                    results[study][alg_name] = "Failed"
                    
            except Exception as e:
                print(f" Error: {e}")
                results[study][alg_name] = f"Error: {e}"

if __name__ == "__main__":
    run_case_studies()
