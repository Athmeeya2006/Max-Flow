import os
os.environ["QT_QPA_PLATFORM"] = "xcb"
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import cv2
from PIL import Image, ImageTk
from visualizer import GraphVisualizer
from ai_camera import AICamera
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import glob
import subprocess
import time
import sys
import threading
import re

class DashboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FlowMax Algorithm Performance Dashboard")
        self.root.geometry("1400x900")
        
        # Configure Style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Custom Colors
        bg_color = "#2c3e50"
        fg_color = "#ecf0f1"
        accent_color = "#3498db"
        
        self.style.configure(".", background=bg_color, foreground=fg_color, font=("Helvetica", 10))
        self.style.configure("TLabel", background=bg_color, foreground=fg_color)
        self.style.configure("TButton", background=accent_color, foreground="white", padding=6, font=("Helvetica", 10, "bold"))
        self.style.map("TButton", background=[('active', '#2980b9')])
        self.style.configure("TFrame", background=bg_color)
        self.style.configure("TLabelframe", background=bg_color, foreground=fg_color)
        self.style.configure("TLabelframe.Label", background=bg_color, foreground=accent_color, font=("Helvetica", 12, "bold"))
        self.style.configure("TNotebook", background=bg_color, tabposition='n')
        self.style.configure("TNotebook.Tab", background="#34495e", foreground="white", padding=[10, 5], font=("Helvetica", 10))
        self.style.map("TNotebook.Tab", background=[('selected', accent_color)])
        
        self.root.configure(bg=bg_color)
        
        # Header
        header_frame = tk.Frame(root, bg="#34495e", height=60)
        header_frame.pack(fill=tk.X)
        tk.Label(header_frame, text="FlowMax Dashboard", bg="#34495e", fg="white", font=("Helvetica", 24, "bold")).pack(pady=10)
        
        # Notebook (Tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Tab 1: Standard Benchmarks
        self.tab_benchmarks = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_benchmarks, text="  Standard Algorithms  ")
        self.setup_benchmark_tab()
        
        # Tab 2: Case Studies
        self.tab_casestudies = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_casestudies, text="  Case Studies  ")
        self.setup_casestudies_tab()

        # Tab 3: Video Segmentation
        self.tab_video = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_video, text="  Video Segmentation  ")
        self.setup_video_tab()

        # Tab 4: Algorithm Visualizer
        self.tab_visualizer = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_visualizer, text="  Algo Visualizer  ")
        self.visualizer = GraphVisualizer(self.tab_visualizer)
        self.visualizer.pack(fill=tk.BOTH, expand=True)

        # Tab 5: AI Camera
        self.tab_ai = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_ai, text="  AI Camera  ")
        self.ai_camera = AICamera(self.tab_ai)
        self.ai_camera.pack(fill=tk.BOTH, expand=True)
        
        # Algorithm Paths
        self.base_dir = os.path.dirname(__file__)
        self.algorithms = {
            "Ford-Fulkerson": {
                "type": "cpp",
                "path": os.path.join(self.base_dir, "ford_fulkerson", "ford_fulkerson.exe"),
                "source": os.path.join(self.base_dir, "ford_fulkerson", "ford_fulkerson.cpp")
            },
            "Edmonds-Karp": {
                "type": "python",
                "path": os.path.join(self.base_dir, "edmonds_karp", "edmonds_karp.py")
            },
            "Dinic": {
                "type": "python",
                "path": os.path.join(self.base_dir, "dinic", "dinic.py")
            },
            "Push-Relabel": {
                "type": "cpp",
                "path": os.path.join(self.base_dir, "push_relabel", "push_relabel.exe"),
                "source": os.path.join(self.base_dir, "push_relabel", "push_relabel.cpp")
            },
            "Push-Relabel (Gap Heuristic)": {
                "type": "cpp",
                "path": os.path.join(self.base_dir, "push_relabel", "push_relabel_gap.exe"),
                "source": os.path.join(self.base_dir, "push_relabel", "push_relabel_gap.cpp")
            }
        }
        
        # Check C++ compilation
        self.check_cpp_compilation()

    def setup_benchmark_tab(self):
        # Main Layout
        main_frame = ttk.Frame(self.tab_benchmarks, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left Panel (Controls)
        left_panel = ttk.LabelFrame(main_frame, text="Configuration", padding="10")
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Dataset Selection
        ttk.Label(left_panel, text="Select Datasets:").pack(anchor=tk.W, pady=(0, 5))
        
        self.dataset_listbox = tk.Listbox(left_panel, selectmode=tk.MULTIPLE, width=40, height=20, 
                                          bg="#34495e", fg="white", selectbackground="#3498db", borderwidth=0)
        self.dataset_listbox.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Scrollbar for listbox
        scrollbar = ttk.Scrollbar(self.dataset_listbox, orient="vertical", command=self.dataset_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.dataset_listbox.config(yscrollcommand=scrollbar.set)
        
        # Load Datasets
        self.datasets_dir = os.path.join(os.path.dirname(__file__), "datasets")
        self.load_datasets()
        
        # Run Button
        self.run_btn = ttk.Button(left_panel, text="▶ Run Benchmark", command=self.run_benchmark)
        self.run_btn.pack(fill=tk.X, pady=10)
        
        # Progress Bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(left_panel, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=10)
        
        # Status Label
        self.status_lbl = ttk.Label(left_panel, text="Ready", wraplength=250)
        self.status_lbl.pack(fill=tk.X)
        
        # Right Panel (Plots)
        right_panel = ttk.LabelFrame(main_frame, text="Performance Analysis", padding="10")
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Matplotlib Figure
        plt.style.use('dark_background')
        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(8, 8))
        self.fig.patch.set_facecolor('#2c3e50')
        self.fig.tight_layout(pad=3.0)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_panel)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def setup_casestudies_tab(self):
        main_frame = ttk.Frame(self.tab_casestudies, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left: Controls
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        
        ttk.Label(left_frame, text="Select Case Study:", font=("Helvetica", 14)).pack(anchor=tk.W, pady=(0, 10))
        
        self.case_study_var = tk.StringVar()
        self.case_study_var.set("airline_scheduling")
        
        studies = [
            ("Airline Scheduling", "airline_scheduling"),
            ("Image Segmentation", "image_segmentation"),
            ("Network Routing", "network_routing")
        ]
        
        for text, val in studies:
            rb = ttk.Radiobutton(left_frame, text=text, variable=self.case_study_var, value=val)
            rb.pack(anchor=tk.W, pady=5)
            
        ttk.Label(left_frame, text="Algorithms:", font=("Helvetica", 12)).pack(anchor=tk.W, pady=(20, 10))
        
        self.cs_alg_vars = {
            "Ford-Fulkerson": tk.BooleanVar(value=True),
            "Edmonds-Karp": tk.BooleanVar(value=True),
            "Dinic": tk.BooleanVar(value=True),
            "Push-Relabel": tk.BooleanVar(value=True),
            "Hopcroft-Karp": tk.BooleanVar(value=False),
            "Boykov-Kolmogorov": tk.BooleanVar(value=False)
        }
        
        for alg, var in self.cs_alg_vars.items():
            cb = ttk.Checkbutton(left_frame, text=alg, variable=var)
            cb.pack(anchor=tk.W, pady=2)
            
        self.run_cs_btn = ttk.Button(left_frame, text="▶ Run Analysis", command=self.run_case_study)
        self.run_cs_btn.pack(anchor=tk.W, pady=20)
        
        # Right: Output and Plots
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Output Text
        output_frame = ttk.LabelFrame(right_frame, text="Execution Output", padding="10")
        output_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.cs_output = scrolledtext.ScrolledText(output_frame, bg="#34495e", fg="white", font=("Consolas", 10), height=15)
        self.cs_output.pack(fill=tk.BOTH, expand=True)
        
        # Plot Frame
        self.base_dir = os.path.dirname(__file__)
        self.algorithms = {
            "Ford-Fulkerson": {
                "type": "cpp",
                "path": os.path.join(self.base_dir, "ford_fulkerson", "ford_fulkerson.exe"),
                "source": os.path.join(self.base_dir, "ford_fulkerson", "ford_fulkerson.cpp")
            },
            "Edmonds-Karp": {
                "type": "cpp",
                "path": os.path.join(self.base_dir, "edmonds_karp", "edmonds_karp.exe"),
                "source": os.path.join(self.base_dir, "edmonds_karp", "edmonds_karp.cpp")
            },
            "Dinic": {
                "type": "cpp",
                "path": os.path.join(self.base_dir, "dinic", "dinic.exe"),
                "source": os.path.join(self.base_dir, "dinic", "dinic.cpp")
            },
            "Push-Relabel": {
                "type": "cpp",
                "path": os.path.join(self.base_dir, "push_relabel", "push_relabel.exe"),
                "source": os.path.join(self.base_dir, "push_relabel", "push_relabel.cpp")
            },
            "Push-Relabel (Gap Heuristic)": {
                "type": "cpp",
                "path": os.path.join(self.base_dir, "push_relabel", "push_relabel_gap.exe"),
                "source": os.path.join(self.base_dir, "push_relabel", "push_relabel_gap.cpp")
            }
        }
        
        # Check C++ compilation
        self.check_cpp_compilation()
        
        plot_frame = ttk.LabelFrame(right_frame, text="Performance Comparison", padding="10")
        plot_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
        
        self.cs_fig, self.cs_ax = plt.subplots(figsize=(6, 4))
        self.cs_fig.patch.set_facecolor('#2c3e50')
        self.cs_fig.tight_layout()
        
        self.cs_canvas = FigureCanvasTkAgg(self.cs_fig, master=plot_frame)
        self.cs_canvas.draw()
        self.cs_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def load_datasets(self):
        if not os.path.exists(self.datasets_dir):
            return
        files = sorted(glob.glob(os.path.join(self.datasets_dir, "*.txt")))
        for f in files:
            self.dataset_listbox.insert(tk.END, os.path.basename(f))
            
    def check_cpp_compilation(self):
        # Compile Ford-Fulkerson
        ff_config = self.algorithms["Ford-Fulkerson"]
        if not os.path.exists(ff_config["path"]):
            self.status_lbl.config(text="Compiling Ford-Fulkerson...")
            self.root.update()
            try:
                subprocess.run(
                    ["g++", "-std=c++17", "-O2", "-o", ff_config["path"], ff_config["source"]],
                    check=True,
                    capture_output=True
                )
            except subprocess.CalledProcessError as e:
                messagebox.showerror("Compilation Error", f"Failed to compile Ford-Fulkerson:\n{e.stderr.decode()}")
            except FileNotFoundError:
                 pass

        # Compile Edmonds-Karp
        ek_config = self.algorithms["Edmonds-Karp"]
        if not os.path.exists(ek_config["path"]):
            self.status_lbl.config(text="Compiling Edmonds-Karp...")
            self.root.update()
            try:
                subprocess.run(
                    ["g++", "-std=c++17", "-O2", "-o", ek_config["path"], ek_config["source"]],
                    check=True,
                    capture_output=True
                )
            except subprocess.CalledProcessError as e:
                messagebox.showerror("Compilation Error", f"Failed to compile Edmonds-Karp:\n{e.stderr.decode()}")
            except FileNotFoundError:
                 pass

        # Compile Dinic
        dinic_config = self.algorithms["Dinic"]
        if not os.path.exists(dinic_config["path"]):
            self.status_lbl.config(text="Compiling Dinic...")
            self.root.update()
            try:
                subprocess.run(
                    ["g++", "-std=c++17", "-O2", "-o", dinic_config["path"], dinic_config["source"]],
                    check=True,
                    capture_output=True
                )
            except subprocess.CalledProcessError as e:
                messagebox.showerror("Compilation Error", f"Failed to compile Dinic:\n{e.stderr.decode()}")
            except FileNotFoundError:
                 pass

        # Compile Standard Push-Relabel
        pr_config = self.algorithms["Push-Relabel"]
        if not os.path.exists(pr_config["path"]):
            self.status_lbl.config(text="Compiling Push-Relabel...")
            self.root.update()
            try:
                subprocess.run(
                    ["g++", "-std=c++17", "-O2", "-o", pr_config["path"], pr_config["source"]],
                    check=True,
                    capture_output=True
                )
            except subprocess.CalledProcessError as e:
                messagebox.showerror("Compilation Error", f"Failed to compile Push-Relabel:\n{e.stderr.decode()}")
            except FileNotFoundError:
                 pass

        # Compile Gap Heuristic Push-Relabel
        gap_config = self.algorithms["Push-Relabel (Gap Heuristic)"]
        if not os.path.exists(gap_config["path"]):
            self.status_lbl.config(text="Compiling Gap Heuristic Push-Relabel...")
            self.root.update()
            try:
                subprocess.run(
                    ["g++", "-std=c++17", "-O2", "-o", gap_config["path"], gap_config["source"]],
                    check=True,
                    capture_output=True
                )
                self.status_lbl.config(text="All C++ algorithms compiled successfully.")
            except subprocess.CalledProcessError as e:
                messagebox.showerror("Compilation Error", f"Failed to compile Gap Heuristic Push-Relabel:\n{e.stderr.decode()}")
            except FileNotFoundError:
                 pass

    def run_benchmark(self):
        selected_indices = self.dataset_listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("Warning", "Please select at least one dataset.")
            return
            
        datasets = [self.dataset_listbox.get(i) for i in selected_indices]
        results = {alg: [] for alg in self.algorithms}
        graph_sizes = []
        
        total_steps = len(datasets) * len(self.algorithms)
        step = 0
        
        self.run_btn.config(state=tk.DISABLED)
        
        def task():
            nonlocal step
            for dataset_name in datasets:
                dataset_path = os.path.join(self.datasets_dir, dataset_name)
                
                try:
                    with open(dataset_path, 'r') as f:
                        line = f.readline().split()
                        if len(line) >= 2:
                            v, e = int(line[0]), int(line[1])
                            graph_sizes.append(v + e)
                        else:
                            graph_sizes.append(0)
                except:
                    graph_sizes.append(0)

                for alg_name, config in self.algorithms.items():
                    self.root.after(0, lambda s=f"Running {alg_name} on {dataset_name}...": self.status_lbl.config(text=s))
                    self.root.after(0, lambda v=(step / total_steps) * 100: self.progress_var.set(v))
                    
                    runtime = self.execute_algorithm(config, dataset_path)
                    results[alg_name].append(runtime)
                    step += 1
            
            self.root.after(0, lambda: self.finish_benchmark(datasets, graph_sizes, results))

        threading.Thread(target=task, daemon=True).start()

    def finish_benchmark(self, datasets, graph_sizes, results):
        self.progress_var.set(100)
        self.status_lbl.config(text="Benchmark Complete")
        self.run_btn.config(state=tk.NORMAL)
        self.plot_results(datasets, graph_sizes, results)

    def execute_algorithm(self, config, dataset_path):
        try:
            start_time = time.time()
            with open(dataset_path, 'r') as infile:
                cmd = [sys.executable, config["path"]] if config["type"] == "python" else [config["path"]]
                subprocess.run(cmd, stdin=infile, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            end_time = time.time()
            return (end_time - start_time) * 1000
        except Exception as e:
            print(f"Error: {e}")
            return 0

    def plot_results(self, datasets, graph_sizes, results):
        self.ax1.clear()
        self.ax2.clear()
        
        # Bar Chart
        x = range(len(datasets))
        width = 0.25
        # Define colors for each algorithm
        color_map = {
            "Ford-Fulkerson": "#3498db", # Blue
            "Edmonds-Karp": "#e74c3c", # Red
            "Dinic": "#2ecc71",        # Green
            "Push-Relabel": "#f1c40f", # Yellow
            "Push-Relabel (Gap Heuristic)": "#9b59b6" # Purple
        }
        
        for i, (alg_name, times) in enumerate(results.items()):
            offset = (i - 1) * width
            color = color_map.get(alg_name, "#ffffff") # Default to white if unknown
            self.ax1.bar([p + offset for p in x], times, width, label=alg_name, color=color)
            
        self.ax1.set_ylabel('Time (ms)', color='white')
        self.ax1.set_title('Execution Time by Dataset', color='white')
        self.ax1.set_xticks(x)
        self.ax1.set_xticklabels(datasets, rotation=45, ha='right', color='white')
        self.ax1.tick_params(axis='y', colors='white')
        self.ax1.legend()
        
        # Line Chart
        sorted_indices = sorted(range(len(graph_sizes)), key=lambda k: graph_sizes[k])
        sorted_sizes = [graph_sizes[i] for i in sorted_indices]
        
        for i, (alg_name, times) in enumerate(results.items()):
            sorted_times = [times[i] for i in sorted_indices]
            color = color_map.get(alg_name, "#ffffff")
            self.ax2.plot(sorted_sizes, sorted_times, marker='o', label=alg_name, color=color)
            
        self.ax2.set_xlabel('Graph Size (V + E)', color='white')
        self.ax2.set_ylabel('Time (ms)', color='white')
        self.ax2.set_title('Performance Scaling', color='white')
        self.ax2.tick_params(axis='x', colors='white')
        self.ax2.tick_params(axis='y', colors='white')
        self.ax2.legend()
        self.ax2.grid(True, alpha=0.3)
        
        self.canvas.draw()

    def run_case_study(self):
        study = self.case_study_var.get()
        self.cs_output.delete(1.0, tk.END)
        self.cs_output.insert(tk.END, f"Running {study} Analysis...\n\n")
        
        # Map study to scripts
        scripts = {
            "airline_scheduling": {
                "Ford-Fulkerson": ("case_studies/airline_scheduling/Ford-Fulkerson_Implementation", "ford_fulkerson_scheduler.py"),
                "Edmonds-Karp": ("case_studies/airline_scheduling/Edmonds-Karp_Implementation", "edmonds_karp_scheduler.py"),
                "Dinic": ("case_studies/airline_scheduling/dinic", "dinics.py"),
                "Push-Relabel": ("case_studies/airline_scheduling/Push-Relabel_Implementation", "push_relabel_scheduler.py"),
                "Hopcroft-Karp": ("case_studies/airline_scheduling/Hopcroft-Karp_Implementation", "hopcroft_karp_scheduler.py")
            },
            "image_segmentation": {
                "Ford-Fulkerson": ("case_studies/image_segmentation/Ford-Fulkerson_Implementation", "ford_fulkerson_segmentation.py"),
                "Edmonds-Karp": ("case_studies/image_segmentation/Edmonds-Karp_Implementation", "edmonds_karp_segmentation.py"),
                "Dinic": ("case_studies/image_segmentation/Dinic", "dinics.py"),
                "Push-Relabel": ("case_studies/image_segmentation/Push-Relabel_Implementation", "push_relabel_segmentation.py"),
                "Boykov-Kolmogorov": ("case_studies/image_segmentation/Boykov-Kolmogorov_Implementation", "boykov_kolmogorov_segmentation.py")
            },
            "network_routing": {
                "Ford-Fulkerson": ("case_studies/network_routing/Ford-Fulkerson_Implementation", "ford_fulkerson_routing.py"),
                "Edmonds-Karp": ("case_studies/network_routing/Edmonds-Karp_Implementation", "edmonds_karp_network.py"),
                "Dinic": ("case_studies/network_routing/Dinic", "dinics.py"),
                "Push-Relabel": ("case_studies/network_routing/Push-Relabel_Implementation", "push_relabel_network.py")
            }
        }
        
        if study not in scripts:
            return
            
        selected_algs = [alg for alg, var in self.cs_alg_vars.items() if var.get()]
        if not selected_algs:
            messagebox.showwarning("Warning", "Please select at least one algorithm.")
            return
            
        self.run_cs_btn.config(state=tk.DISABLED)
        results = {}
        
        def task():
            for alg in selected_algs:
                if alg not in scripts[study]:
                    continue
                    
                cwd_rel, script_name = scripts[study][alg]
                cwd = os.path.join(self.base_dir, cwd_rel)
                
                self.root.after(0, lambda a=alg: self.cs_output.insert(tk.END, f"--- Running {a} ---\n"))
                
                try:
                    start_time = time.time()
                    process = subprocess.Popen(
                        [sys.executable, script_name],
                        cwd=cwd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True
                    )
                    
                    stdout, stderr = process.communicate()
                    end_time = time.time()
                    runtime = (end_time - start_time) * 1000
                    
                    # Parse runtime from output if available (more accurate)
                    # Look for "Execution Time: X ms"
                    match = re.search(r"Execution Time:\s*([\d.]+)\s*ms", stdout)
                    if match:
                        runtime = float(match.group(1))
                    
                    results[alg] = runtime
                    
                    self.root.after(0, lambda out=stdout: self.cs_output.insert(tk.END, out))
                    if stderr:
                        self.root.after(0, lambda err=stderr: self.cs_output.insert(tk.END, f"\nERRORS:\n{err}"))
                    self.root.after(0, lambda: self.cs_output.insert(tk.END, "\n"))
                    self.root.after(0, lambda: self.cs_output.see(tk.END))
                    
                except Exception as e:
                    self.root.after(0, lambda err=str(e): self.cs_output.insert(tk.END, f"Error: {err}\n"))
                    results[alg] = 0

            self.root.after(0, lambda: self.finish_case_study(results))

        threading.Thread(target=task, daemon=True).start()

    def finish_case_study(self, results):
        self.run_cs_btn.config(state=tk.NORMAL)
        self.cs_output.insert(tk.END, "Analysis Complete.\n")
        self.plot_case_study_results(results)

    def plot_case_study_results(self, results):
        self.cs_ax.clear()
        
        algs = list(results.keys())
        times = list(results.values())
        colors = ['#e74c3c', '#2ecc71', '#f1c40f'] # Red, Green, Yellow
        
        # Match colors to algorithms
        bar_colors = []
        for alg in algs:
            if alg == "Edmonds-Karp": bar_colors.append(colors[0])
            elif alg == "Dinic": bar_colors.append(colors[1])
            else: bar_colors.append(colors[2])
        
        self.cs_ax.bar(algs, times, color=bar_colors)
        self.cs_ax.set_ylabel('Execution Time (ms)', color='white')
        self.cs_ax.set_title('Algorithm Performance Comparison', color='white')
        self.cs_ax.tick_params(axis='x', colors='white')
        self.cs_ax.tick_params(axis='y', colors='white')
        
        self.cs_canvas.draw()

    def setup_video_tab(self):
        main_frame = ttk.Frame(self.tab_video, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Top Panel: Controls
        controls_frame = ttk.LabelFrame(main_frame, text="Video Processing", padding="10")
        controls_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 20))

        # Input Selection
        input_frame = ttk.Frame(controls_frame)
        input_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(input_frame, text="Input Video:").pack(side=tk.LEFT, padx=(0, 10))
        self.video_input_path = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.video_input_path, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(input_frame, text="Browse...", command=self.select_input_video).pack(side=tk.LEFT)

        # Options
        options_frame = ttk.Frame(controls_frame)
        options_frame.pack(fill=tk.X, pady=5)
        
        self.green_screen_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="Green Screen Mode", variable=self.green_screen_var).pack(side=tk.LEFT, padx=(0, 20))
        
        self.process_video_btn = ttk.Button(options_frame, text="▶ Process Video", command=self.process_video_gui)
        self.process_video_btn.pack(side=tk.LEFT)

        # Progress
        progress_frame = ttk.Frame(controls_frame)
        progress_frame.pack(fill=tk.X, pady=10)
        
        self.video_progress_var = tk.DoubleVar()
        self.video_progress_bar = ttk.Progressbar(progress_frame, variable=self.video_progress_var, maximum=100)
        self.video_progress_bar.pack(fill=tk.X)
        
        self.video_status_lbl = ttk.Label(progress_frame, text="Ready")
        self.video_status_lbl.pack(anchor=tk.W, pady=(5, 0))

        # Bottom Panel: Video Player
        player_frame = ttk.LabelFrame(main_frame, text="Output Preview", padding="10")
        player_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)

        self.video_canvas = tk.Canvas(player_frame, bg="black")
        self.video_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Play Controls
        play_controls = ttk.Frame(player_frame)
        play_controls.pack(fill=tk.X, pady=5)
        
        self.play_btn = ttk.Button(play_controls, text="▶ Play Output", command=self.play_output_video, state=tk.DISABLED)
        self.play_btn.pack(side=tk.LEFT)

    def select_input_video(self):
        filename = filedialog.askopenfilename(
            initialdir=os.path.join(self.base_dir, "case_studies", "video_segmentation", "input"),
            title="Select Input Video",
            filetypes=(("MP4 files", "*.mp4"), ("AVI files", "*.avi"), ("All files", "*.*"))
        )
        if filename:
            self.video_input_path.set(filename)

    def process_video_gui(self):
        input_path = self.video_input_path.get()
        if not input_path or not os.path.exists(input_path):
            messagebox.showerror("Error", "Please select a valid input video.")
            return

        # Define output path
        input_dir = os.path.dirname(input_path)
        input_name = os.path.splitext(os.path.basename(input_path))[0]
        # Try to save to 'output' folder if input is in 'input' folder
        if os.path.basename(input_dir) == "input":
            output_dir = os.path.join(os.path.dirname(input_dir), "output")
        else:
            output_dir = os.path.join(input_dir, "output")
            
        if not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
            
        output_path = os.path.join(output_dir, f"{input_name}_segmented.mp4")
        self.current_output_video = output_path

        # Script path
        script_path = os.path.join(self.base_dir, "case_studies", "video_segmentation", "process_video.py")
        
        cmd = [sys.executable, script_path, input_path, output_path]
        if self.green_screen_var.get():
            cmd.append("--green-screen")

        self.process_video_btn.config(state=tk.DISABLED)
        self.video_status_lbl.config(text="Processing...")
        self.video_progress_var.set(0)
        self.play_btn.config(state=tk.DISABLED)

        def task():
            try:
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    universal_newlines=True
                )
                
                total_frames = 100 # Default fallback
                
                for line in process.stdout:
                    # Parse progress
                    # "Processing frame 12/60..."
                    match = re.search(r"Processing frame (\d+)/(\d+)", line)
                    if match:
                        current = int(match.group(1))
                        total = int(match.group(2))
                        total_frames = total
                        progress = (current / total) * 100
                        self.root.after(0, lambda v=progress: self.video_progress_var.set(v))
                        self.root.after(0, lambda s=f"Processing Frame: {current} / {total}": self.video_status_lbl.config(text=s))
                    elif "Dimensions:" in line:
                         self.root.after(0, lambda s=line.strip(): self.video_status_lbl.config(text=s))

                process.wait()
                
                if process.returncode == 0:
                    self.root.after(0, lambda: self.finish_video_processing(True))
                else:
                    self.root.after(0, lambda: self.finish_video_processing(False, "Process failed"))
                    
            except Exception as e:
                self.root.after(0, lambda: self.finish_video_processing(False, str(e)))

        threading.Thread(target=task, daemon=True).start()

    def finish_video_processing(self, success, error_msg=""):
        self.process_video_btn.config(state=tk.NORMAL)
        if success:
            self.video_progress_var.set(100)
            self.video_status_lbl.config(text=f"Processing Complete! Saved to {os.path.basename(self.current_output_video)}")
            self.play_btn.config(state=tk.NORMAL)
            messagebox.showinfo("Success", "Video processing complete.")
        else:
            self.video_status_lbl.config(text=f"Error: {error_msg}")
            messagebox.showerror("Error", f"Video processing failed:\n{error_msg}")

    def play_output_video(self):
        if not hasattr(self, 'current_output_video') or not os.path.exists(self.current_output_video):
            return
            
        self.play_btn.config(state=tk.DISABLED)
        self.video_status_lbl.config(text="Playing video...")
        
        def play_task():
            cap = cv2.VideoCapture(self.current_output_video)
            if not cap.isOpened():
                return
                
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps <= 0: fps = 30
            delay = int(1000 / fps)
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                    
                # Resize to fit canvas
                canvas_width = self.video_canvas.winfo_width()
                canvas_height = self.video_canvas.winfo_height()
                
                if canvas_width > 1 and canvas_height > 1:
                    # Maintain aspect ratio
                    h, w = frame.shape[:2]
                    scale = min(canvas_width/w, canvas_height/h)
                    new_w = int(w * scale)
                    new_h = int(h * scale)
                    frame = cv2.resize(frame, (new_w, new_h))
                
                # Convert to RGB for Tkinter
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.root.after(0, lambda i=imgtk: self.video_canvas.create_image(canvas_width//2, canvas_height//2, image=i, anchor=tk.CENTER))
                # Keep reference to avoid garbage collection
                self.root.after(0, lambda i=imgtk: setattr(self, 'current_frame_image', i))
                
                time.sleep(1/fps)
                
            cap.release()
            self.root.after(0, lambda: self.play_btn.config(state=tk.NORMAL))
            self.root.after(0, lambda: self.video_status_lbl.config(text="Playback finished."))

        threading.Thread(target=play_task, daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = DashboardApp(root)
    root.mainloop()
