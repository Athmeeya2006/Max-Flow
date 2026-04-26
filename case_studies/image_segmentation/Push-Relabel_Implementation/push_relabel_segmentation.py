#!/usr/bin/env python3
"""
Image Segmentation using Push-Relabel (Preflow-Push) Algorithm
Based on Min-Cut Max-Flow Theorem

Steps:
1. Construct the graph: Each pixel is a node, edges connect neighbors
2. Set edge capacities: Based on intensity differences and terminal weights
3. Apply Push-Relabel: Push excess flow locally and raise node heights
4. Find min-cut: Max-flow equals min-cut
5. Segment the image: Reachable nodes in residual graph = foreground
"""

import numpy as np
from collections import deque
from PIL import Image
import os
import sys
import time
from typing import List, Tuple, Dict, Set


class PushRelabel:
    """
    Push-Relabel (Preflow-Push) Algorithm implementation.
    Uses FIFO vertex selection rule and current-arc optimization.
    """

    def __init__(self, num_vertices: int):
        self.n = num_vertices
        # Capacity and Flow matrices
        # Note: For very large images, these matrices consume significant memory.
        self.capacity = [[0] * num_vertices for _ in range(num_vertices)]
        self.flow = [[0] * num_vertices for _ in range(num_vertices)]
        self.adj = [[] for _ in range(num_vertices)]
        
        # Push-Relabel specific arrays
        self.excess = [0] * num_vertices
        self.height = [0] * num_vertices
        self.seen = [0] * num_vertices  # Current-arc optimization
        
        # Queue for active nodes (nodes with excess > 0)
        self.active_queue = deque()
        self.is_active = [False] * num_vertices

    def add_edge(self, u: int, v: int, cap: int):
        if cap <= 0:
            return
        self.capacity[u][v] += cap
        if v not in self.adj[u]:
            self.adj[u].append(v)
        if u not in self.adj[v]:
            self.adj[v].append(u)

    def push(self, u: int, v: int) -> bool:
        """
        Push flow from u to v.
        Returns True if flow was pushed.
        """
        # Calculate amount we can push: min(excess at u, remaining capacity)
        send = min(self.excess[u], self.capacity[u][v] - self.flow[u][v])
        
        self.flow[u][v] += send
        self.flow[v][u] -= send
        self.excess[u] -= send
        self.excess[v] += send
        
        return send > 0

    def relabel(self, u: int):
        """
        Increase height of u to allow it to push flow to a neighbor.
        New height = 1 + min(height of neighbors in residual graph)
        """
        min_height = float('inf')
        for v in self.adj[u]:
            # Check if edge has residual capacity
            if self.capacity[u][v] - self.flow[u][v] > 0:
                min_height = min(min_height, self.height[v])
        
        if min_height < float('inf'):
            self.height[u] = min_height + 1

    def discharge(self, u: int, source: int, sink: int):
        """
        Process a node u until it has no excess flow.
        It pushes to neighbors; if it gets stuck, it relabels and tries again.
        """
        while self.excess[u] > 0:
            # Check neighbors starting from last checked (current-arc optimization)
            if self.seen[u] < len(self.adj[u]):
                v = self.adj[u][self.seen[u]]
                
                # Condition to push: 
                # 1. Residual capacity exists
                # 2. Height of u is exactly one more than v (downhill)
                if (self.capacity[u][v] - self.flow[u][v] > 0 and 
                        self.height[u] == self.height[v] + 1):
                    
                    pushed = self.push(u, v)
                    
                    if pushed:
                        # If v is not source/sink and not already active, add to queue
                        if v != source and v != sink and not self.is_active[v]:
                            self.is_active[v] = True
                            self.active_queue.append(v)
                    
                    # If u ran out of excess, we stop discharging
                    if self.excess[u] == 0:
                        break
                
                # Move to next neighbor
                self.seen[u] += 1
            else:
                # We tried all neighbors and still have excess -> Relabel
                self.relabel(u)
                # Reset current-arc iterator to try neighbors again with new height
                self.seen[u] = 0

    def max_flow(self, source: int, sink: int) -> int:
        """
        Compute maximum flow using Push-Relabel
        """
        # 1. Initialization
        self.height = [0] * self.n
        self.excess = [0] * self.n
        
        # Source height is N (total nodes)
        self.height[source] = self.n
        
        # Push standard preflow: saturate all edges leaving source
        for v in self.adj[source]:
            cap = self.capacity[source][v]
            if cap > 0:
                self.flow[source][v] = cap
                self.flow[v][source] = -cap
                self.excess[v] += cap
                self.excess[source] -= cap
                
                # Add neighbor to active queue if not sink
                if v != sink and not self.is_active[v]:
                    self.is_active[v] = True
                    self.active_queue.append(v)

        # 2. Main Loop: Discharge active nodes
        processed_count = 0
        
        while self.active_queue:
            u = self.active_queue.popleft()
            self.is_active[u] = False
            
            self.discharge(u, source, sink)
            
            processed_count += 1
            if processed_count % 5000 == 0:
                print(f"    Push-Relabel ops: {processed_count}...", end="\r")

        print(f"  Push-Relabel finished. Total discharge ops: {processed_count}")
        
        # Max flow is the excess accumulated at the sink
        return self.excess[sink]

    def get_min_cut(self, source: int) -> Set[int]:
        """
        Get the set of vertices reachable from source in residual graph.
        Standard BFS on the final residual graph.
        """
        visited = [False] * self.n
        queue = deque([source])
        visited[source] = True
        reachable = {source}

        while queue:
            u = queue.popleft()
            for v in self.adj[u]:
                if (not visited[v]) and (self.capacity[u][v] > self.flow[u][v]):
                    visited[v] = True
                    reachable.add(v)
                    queue.append(v)

        return reachable


class ImageSegmentation:
    """
    Image Segmentation using Graph-Cut with Push-Relabel Algorithm
    """

    def __init__(self, image_path: str, smoothness: int = 50, max_dimension: int = 80):
        """
        Initialize image segmentation
        
        Args:
            image_path: Input image path
            smoothness: Smoothness parameter
            max_dimension: Max dimension for resize. 
                           Defaulting to 100 to ensure reasonable runtime with Python Push-Relabel.
        """
        self.image_path = image_path
        self.smoothness = smoothness

        # Load and convert to grayscale
        img = Image.open(image_path).convert('L')
        original_width, original_height = img.size

        # Resize if image is too large
        if max(original_width, original_height) > max_dimension:
            if original_width > original_height:
                new_width = max_dimension
                new_height = int(original_height * max_dimension / original_width)
            else:
                new_height = max_dimension
                new_width = int(original_width * max_dimension / original_height)

            img = img.resize((new_width, new_height), Image.LANCZOS)
            print(f"\n⚠️  Image resized: {original_width}×{original_height} → {new_width}×{new_height}")

        self.width, self.height = img.size
        self.pixels = np.array(img, dtype=np.uint8)

        print(f"\nImage loaded: {os.path.basename(image_path)}")
        print(f"  Final dimensions: {self.width} × {self.height}")
        print(f"  Total pixels: {self.width * self.height}")

        # Warn if still large (Push-Relabel in Python is slower than C++)
        total_pixels = self.width * self.height
        if total_pixels > 15000:
            print(f"  ⚠️  WARNING: Large image for Python Push-Relabel.")
            print(f"  This may take significantly longer than Dinic.")

    def pixel_to_node(self, x: int, y: int) -> int:
        return y * self.width + x

    def build_graph(self) -> Tuple[PushRelabel, int, int]:
        num_pixels = self.width * self.height
        source = num_pixels
        sink = num_pixels + 1
        total_nodes = num_pixels + 2

        print(f"\nStep 1-2: Building graph...")
        print(f"  Nodes: {total_nodes} ({num_pixels} pixels + source + sink)")

        graph = PushRelabel(total_nodes)
        edge_count = 0

        # Terminal edges
        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)
                intensity = int(self.pixels[y, x])
                
                # Simple intensity model
                fg_weight = intensity
                bg_weight = 255 - intensity

                graph.add_edge(source, node, fg_weight)
                graph.add_edge(node, sink, bg_weight)
                edge_count += 2

        # Neighbor edges
        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)

                # Right neighbor
                if x + 1 < self.width:
                    neighbor = self.pixel_to_node(x + 1, y)
                    diff = abs(int(self.pixels[y, x]) - int(self.pixels[y, x + 1]))
                    weight = self.smoothness + (255 - diff) // 5
                    graph.add_edge(node, neighbor, weight)
                    graph.add_edge(neighbor, node, weight)
                    edge_count += 2

                # Bottom neighbor
                if y + 1 < self.height:
                    neighbor = self.pixel_to_node(x, y + 1)
                    diff = abs(int(self.pixels[y, x]) - int(self.pixels[y + 1, x]))
                    weight = self.smoothness + (255 - diff) // 5
                    graph.add_edge(node, neighbor, weight)
                    graph.add_edge(neighbor, node, weight)
                    edge_count += 2

        print(f"  Total edges added: {edge_count}")
        return graph, source, sink

    def segment(self) -> Tuple[np.ndarray, Dict]:
        start_time = time.time()
        graph, source, sink = self.build_graph()
        build_time = time.time() - start_time

        print(f"\nStep 3: Running Push-Relabel algorithm...")
        flow_start = time.time()
        max_flow_value = graph.max_flow(source, sink)
        flow_time = time.time() - flow_start

        print(f"  Maximum flow: {max_flow_value}")
        print(f"  Runtime (max-flow): {flow_time:.3f} seconds")

        print(f"\nStep 4: Finding minimum cut...")
        cut_start = time.time()
        source_side = graph.get_min_cut(source)
        cut_time = time.time() - cut_start

        print(f"  Nodes on source side: {len(source_side)}")

        print(f"\nStep 5: Segmenting image...")
        segmented = np.zeros((self.height, self.width), dtype=np.uint8)
        foreground_count = 0

        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)
                if node in source_side:
                    segmented[y, x] = 255
                    foreground_count += 1
                else:
                    segmented[y, x] = 0

        background_count = self.width * self.height - foreground_count
        total_time = time.time() - start_time

        print(f"  Foreground: {foreground_count} ({100*foreground_count/(self.width*self.height):.1f}%)")

        metrics = {
            'filename': os.path.basename(self.image_path),
            'width': self.width,
            'height': self.height,
            'total_pixels': self.width * self.height,
            'max_flow': max_flow_value,
            'foreground_pixels': foreground_count,
            'background_pixels': background_count,
            'foreground_percent': 100 * foreground_count / (self.width * self.height),
            'build_time': build_time,
            'flow_time': flow_time,
            'cut_time': cut_time,
            'total_time': total_time
        }

        return segmented, metrics


def process_image(input_path: str, output_path: str,
                  smoothness: int = 50, max_dimension: int = 80) -> Dict:
    print(f"\n{'='*70}")
    print(f"Processing: {os.path.basename(input_path)}")
    print(f"{'='*70}")

    try:
        out_dir = os.path.dirname(output_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)

        seg = ImageSegmentation(input_path, smoothness, max_dimension)
        segmented, metrics = seg.segment()

        result_img = Image.fromarray(segmented, mode='L')
        result_img.save(output_path)

        print(f"\nSegmentation complete!")
        print(f"  Output saved to: {output_path}")
        return metrics

    except Exception as e:
        print(f"\nError processing {input_path}: {e}")
        import traceback
        traceback.print_exc()
        return None


def generate_report(metrics_list: List[Dict], output_dir: str):
    """
    Generate a comprehensive metrics report matching Dinic's format
    """
    report_path = os.path.join(output_dir, 'metrics_python.txt')

    with open(report_path, 'w') as f:
        f.write("="*70 + "\n")
        f.write("  IMAGE SEGMENTATION METRICS - PUSH-RELABEL (PYTHON)\n")
        f.write("="*70 + "\n\n")

        f.write("Individual Image Results:\n")
        f.write("-"*70 + "\n")
        f.write(f"{'Filename':<30} {'Dimensions':<15} {'Time(s)':<12} {'Max-Flow':<12}\n")
        f.write("-"*70 + "\n")

        total_time = 0
        total_pixels = 0

        for m in metrics_list:
            dims = f"{m['width']}×{m['height']}"
            f.write(f"{m['filename']:<30} {dims:<15} {m['total_time']:<12.3f} {m['max_flow']:<12}\n")
            total_time += m['total_time']
            total_pixels += m['total_pixels']

        f.write("\n")
        f.write("="*70 + "\n")
        f.write("  SUMMARY STATISTICS\n")
        f.write("="*70 + "\n\n")

        f.write(f"Total images processed: {len(metrics_list)}\n")
        f.write(f"Total processing time: {total_time:.3f} seconds\n")
        f.write(f"Average time per image: {total_time/len(metrics_list):.3f} seconds\n")
        f.write(f"Total pixels processed: {total_pixels:,}\n")
        f.write(f"Average pixels per image: {total_pixels//len(metrics_list):,}\n\n")

        avg_build = sum(m['build_time'] for m in metrics_list) / len(metrics_list)
        avg_flow = sum(m['flow_time'] for m in metrics_list) / len(metrics_list)
        avg_cut = sum(m['cut_time'] for m in metrics_list) / len(metrics_list)

        f.write("Average Time Breakdown:\n")
        f.write(f"  Graph construction: {avg_build:.3f} seconds\n")
        f.write(f"  Max-flow computation: {avg_flow:.3f} seconds\n")
        f.write(f"  Min-cut extraction: {avg_cut:.3f} seconds\n\n")

        f.write("Algorithm Details:\n")
        f.write("  Name: Push-Relabel (Preflow-Push)\n")
        f.write("  Method: Local discharge (FIFO vertex selection)\n")
        f.write("  Optimization: Current-arc pointer + Gap Heuristic (optional)\n")
        f.write("  Complexity: O(V^3) standard\n")
        f.write("  Application: Min-Cut Max-Flow for Image Segmentation\n\n")

        f.write("="*70 + "\n")

    print(f"\nMetrics report saved to: {report_path}")


def main():
    """Main entry point - Process three specified images"""

    # ============================================================
    # CONFIGURATION: Specify your three images here
    # ============================================================

    INPUT_IMAGES = [
        "./../data/Sheep.jpg",
        "./../data/Football.jpg",
        "./../data/Penguin.jpg"
    ]

    OUTPUT_DIR = "./output"
    METRICS_DIR = "./metrics"
    SMOOTHNESS = 50          # Edge weight for neighbor connections
    MAX_DIMENSION = 80     # Max dimension (kept safe for Python Push-Relabel)

    # ============================================================

    print("="*70)
    print("PUSH-RELABEL IMAGE SEGMENTATION - MULTI IMAGE")
    print("="*70)
    print(f"\nConfiguration:")
    print(f"  Images: {', '.join(INPUT_IMAGES)}")
    print(f"  Output directory: {OUTPUT_DIR}")
    print(f"  Metrics directory: {METRICS_DIR}")
    print(f"  Smoothness parameter: {SMOOTHNESS}")
    print(f"  Max dimension: {MAX_DIMENSION}")
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(METRICS_DIR, exist_ok=True)

    all_metrics = []

    for input_image in INPUT_IMAGES:
        if not os.path.exists(input_image):
            print(f"Error: Input image not found: {input_image}")
            continue

        base_name = os.path.splitext(os.path.basename(input_image))[0]
        output_image = os.path.join(OUTPUT_DIR, f"{base_name}_output.png")

        metrics = process_image(input_image, output_image,
                                smoothness=SMOOTHNESS,
                                max_dimension=MAX_DIMENSION)

        if metrics:
            all_metrics.append(metrics)
            report_path = os.path.join(METRICS_DIR, f"metrics_{base_name}.txt")

            with open(report_path, 'w') as f:
                f.write("="*70 + "\n")
                f.write("  IMAGE SEGMENTATION METRICS - PUSH-RELABEL (PYTHON)\n")
                f.write("="*70 + "\n\n")

                f.write("Input Configuration:\n")
                f.write(f"  Input image: {input_image}\n")
                f.write(f"  Output image: {output_image}\n")
                f.write(f"  Smoothness: {SMOOTHNESS}\n")
                f.write(f"  Max dimension: {MAX_DIMENSION}\n\n")

                f.write("Image Details:\n")
                f.write(f"  Filename: {metrics['filename']}\n")
                f.write(f"  Dimensions: {metrics['width']} × {metrics['height']}\n")
                f.write(f"  Total pixels: {metrics['total_pixels']:,}\n\n")

                f.write("Segmentation Results:\n")
                f.write(f"  Maximum flow: {metrics['max_flow']}\n")
                f.write(f"  Min-cut value: {metrics['max_flow']} (by max-flow min-cut theorem)\n")
                f.write(f"  Foreground pixels: {metrics['foreground_pixels']:,} "
                        f"({metrics['foreground_percent']:.1f}%)\n")
                f.write(f"  Background pixels: {metrics['background_pixels']:,} "
                        f"({100-metrics['foreground_percent']:.1f}%)\n\n")

                f.write("Performance Metrics:\n")
                f.write(f"  Graph construction time: {metrics['build_time']:.3f} seconds\n")
                f.write(f"  Max-flow computation time: {metrics['flow_time']:.3f} seconds\n")
                f.write(f"  Min-cut extraction time: {metrics['cut_time']:.3f} seconds\n")
                f.write(f"  Total processing time: {metrics['total_time']:.3f} seconds\n\n")

                f.write("Graph Statistics:\n")
                f.write(f"  Total nodes: {metrics['total_pixels'] + 2:,} "
                        f"(pixels + source + sink)\n")
                f.write(f"  Approximate edges: ~{metrics['total_pixels'] * 4:,}\n")
                f.write("  Edge types:\n")
                f.write("    - Terminal edges: source→pixels and pixels→sink\n")
                f.write("    - Neighbor edges: horizontal and vertical pixel connections\n\n")

                f.write("="*70 + "\n")

            print(f"\nMetrics report saved to: {report_path}")
        else:
            print(f"\nSegmentation failed for {input_image}!")

    # Generate the combined summary report
    if all_metrics:
        generate_report(all_metrics, METRICS_DIR)

    print(f"\n{'='*70}")
    print("PROCESSING COMPLETE!")
    print(f"{'='*70}")
    print(f"  Segmented images saved to: {OUTPUT_DIR}")
    print(f"  Metrics reports saved to: {METRICS_DIR}")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()