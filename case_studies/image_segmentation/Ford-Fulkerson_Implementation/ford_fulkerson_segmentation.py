#!/usr/bin/env python3
"""
Image Segmentation using Ford-Fulkerson Algorithm (DFS-based)
Based on Min-Cut Max-Flow Theorem

Steps:
1. Construct the graph: Each pixel is a node, edges connect neighbors
2. Set edge capacities: Based on intensity differences and terminal weights
3. Apply Ford-Fulkerson: Find maximum flow from source to sink via augmenting paths (DFS)
4. Find min-cut: Max-flow equals min-cut (by theorem)
5. Segment the image: Nodes reachable from source = foreground, others = background
"""

import numpy as np
from collections import deque
from PIL import Image
import os
import sys
import time
from typing import List, Tuple, Dict, Set

# Increase recursion limit just in case, though we'll try to use iterative or careful recursion
sys.setrecursionlimit(20000)

class FordFulkerson:
    """
    Ford-Fulkerson Algorithm implementation for Maximum Flow.
    Uses DFS to find augmenting paths in the residual graph.
    """

    def __init__(self, num_vertices: int):
        """
        Initialize the graph with given number of vertices

        Args:
            num_vertices: Total number of nodes in the graph
        """
        self.n = num_vertices
        # Capacity matrix: capacity[u][v] = capacity from u to v
        self.capacity = [[0] * num_vertices for _ in range(num_vertices)]
        # Flow matrix: flow[u][v] = current flow from u to v
        self.flow = [[0] * num_vertices for _ in range(num_vertices)]
        # Adjacency list for efficiency
        self.adj = [[] for _ in range(num_vertices)]
        self.visited = [False] * num_vertices
        self.parent = [-1] * num_vertices

    def add_edge(self, u: int, v: int, cap: int):
        """
        Add an edge from u to v with given capacity
        """
        if cap <= 0:
            return

        self.capacity[u][v] += cap

        # Add to adjacency list if not already present
        if v not in self.adj[u]:
            self.adj[u].append(v)
        if u not in self.adj[v]:
            self.adj[v].append(u)

    def dfs(self, u: int, sink: int, flow: int) -> int:
        """
        Find augmenting path using DFS (Recursive)
        """
        if u == sink:
            return flow
        
        self.visited[u] = True
        
        for v in self.adj[u]:
            residual = self.capacity[u][v] - self.flow[u][v]
            if not self.visited[v] and residual > 0:
                self.parent[v] = u
                new_flow = min(flow, residual)
                pushed = self.dfs(v, sink, new_flow)
                if pushed > 0:
                    return pushed
        
        return 0

    def max_flow(self, source: int, sink: int) -> int:
        """
        Compute maximum flow from source to sink using Ford-Fulkerson
        """
        max_flow_value = 0
        path_count = 0

        while True:
            self.visited = [False] * self.n
            self.parent = [-1] * self.n
            
            # Find an augmenting path using DFS
            path_flow = self.dfs(source, sink, float('inf'))
            
            if path_flow == 0:
                break
                
            path_count += 1
            max_flow_value += path_flow
            
            # Update residual capacities
            v = sink
            while v != source:
                u = self.parent[v]
                self.flow[u][v] += path_flow
                self.flow[v][u] -= path_flow
                v = u
            
            if path_count % 100 == 0:
                print(f"    Augmenting paths found: {path_count}...", end="\r")

        print(f"  Ford-Fulkerson finished. Total augmenting paths: {path_count}")
        return max_flow_value

    def get_min_cut(self, source: int) -> Set[int]:
        """
        Get the set of vertices reachable from source in residual graph
        after Max-Flow is calculated.
        """
        visited = [False] * self.n
        queue = deque([source])
        visited[source] = True
        reachable = {source}

        while queue:
            u = queue.popleft()

            for v in self.adj[u]:
                # Check if there's remaining capacity in residual graph
                if (not visited[v]) and (self.capacity[u][v] > self.flow[u][v]):
                    visited[v] = True
                    reachable.add(v)
                    queue.append(v)

        return reachable


class ImageSegmentation:
    """
    Image Segmentation using Graph-Cut with Ford-Fulkerson Algorithm
    """

    def __init__(self, image_path: str, smoothness: int = 50, max_dimension: int = 60):
        """
        Initialize image segmentation
        Note: Default max_dimension reduced to 60 for DFS safety
        """
        self.image_path = image_path
        self.smoothness = smoothness

        # Load and convert image to grayscale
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
            print(f"   (Original would require {original_width * original_height:,} nodes)")
            print(f"   (Resized requires {new_width * new_height:,} nodes)")

        self.width, self.height = img.size
        self.pixels = np.array(img, dtype=np.uint8)

        print(f"\nImage loaded: {os.path.basename(image_path)}")
        print(f"  Final dimensions: {self.width} × {self.height}")
        print(f"  Total pixels: {self.width * self.height}")

    def pixel_to_node(self, x: int, y: int) -> int:
        """Convert pixel coordinates to node index"""
        return y * self.width + x

    def node_to_pixel(self, node: int) -> Tuple[int, int]:
        """Convert node index to pixel coordinates"""
        y = node // self.width
        x = node % self.width
        return x, y

    def build_graph(self) -> Tuple[FordFulkerson, int, int]:
        """
        Step 1 & 2: Construct the graph and set edge capacities
        """
        num_pixels = self.width * self.height
        source = num_pixels      # Source node index
        sink = num_pixels + 1    # Sink node index
        total_nodes = num_pixels + 2

        print(f"\nStep 1-2: Building graph...")
        print(f"  Nodes: {total_nodes} ({num_pixels} pixels + source + sink)")

        # Create graph (USING FORD FULKERSON)
        graph = FordFulkerson(total_nodes)

        # Step 2: Set edge capacities
        edge_count = 0

        print(f"  Adding terminal edges (source ↔ pixels ↔ sink)...")
        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)
                intensity = int(self.pixels[y, x])

                # Foreground terminal weight
                fg_weight = intensity
                # Background terminal weight
                bg_weight = 255 - intensity

                graph.add_edge(source, node, fg_weight)
                graph.add_edge(node, sink, bg_weight)
                edge_count += 2

        print(f"  Adding neighbor edges (smoothness constraints)...")
        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)

                # Right neighbor
                if x + 1 < self.width:
                    neighbor = self.pixel_to_node(x + 1, y)
                    intensity_diff = abs(int(self.pixels[y, x]) - int(self.pixels[y, x + 1]))
                    weight = self.smoothness + (255 - intensity_diff) // 5
                    graph.add_edge(node, neighbor, weight)
                    graph.add_edge(neighbor, node, weight)
                    edge_count += 2

                # Bottom neighbor
                if y + 1 < self.height:
                    neighbor = self.pixel_to_node(x, y + 1)
                    intensity_diff = abs(int(self.pixels[y, x]) - int(self.pixels[y + 1, x]))
                    weight = self.smoothness + (255 - intensity_diff) // 5
                    graph.add_edge(node, neighbor, weight)
                    graph.add_edge(neighbor, node, weight)
                    edge_count += 2

        print(f"  Total edges added: {edge_count}")
        return graph, source, sink

    def segment(self) -> Tuple[np.ndarray, Dict]:
        """
        Perform complete image segmentation
        """
        # Step 1-2: Build graph
        start_time = time.time()
        graph, source, sink = self.build_graph()
        build_time = time.time() - start_time

        # Step 3: Apply Ford-Fulkerson algorithm
        print(f"\nStep 3: Running Ford-Fulkerson algorithm...")
        flow_start = time.time()
        max_flow_value = graph.max_flow(source, sink)
        flow_time = time.time() - flow_start

        print(f"  Maximum flow: {max_flow_value}")
        print(f"  Runtime (max-flow): {flow_time:.3f} seconds")

        # Step 4: Find min-cut
        print(f"\nStep 4: Finding minimum cut...")
        cut_start = time.time()
        source_side = graph.get_min_cut(source)
        cut_time = time.time() - cut_start

        # Step 5: Segment the image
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
                  smoothness: int = 50, max_dimension: int = 60) -> Dict:
    """
    Process a single image for segmentation
    """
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


def main():
    """Main entry point"""
    INPUT_IMAGES = [
        "./../data/Sheep.jpg",
        "./../data/Football.jpg",
        "./../data/Penguin.jpg"
    ]

    OUTPUT_DIR = "./output"
    METRICS_DIR = "./metrics"
    SMOOTHNESS = 50
    MAX_DIMENSION = 60  # Reduced for DFS

    print("="*70)
    print("FORD-FULKERSON IMAGE SEGMENTATION - MULTI IMAGE")
    print("="*70)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(METRICS_DIR, exist_ok=True)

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
            report_path = os.path.join(METRICS_DIR, f"metrics_{base_name}.txt")
            with open(report_path, 'w') as f:
                f.write("="*70 + "\n")
                f.write("  IMAGE SEGMENTATION METRICS - FORD-FULKERSON (PYTHON)\n")
                f.write("="*70 + "\n\n")
                f.write(f"  Max-Flow: {metrics['max_flow']}\n")
                f.write(f"  Time: {metrics['total_time']:.3f}s\n")
            print(f"\nMetrics report saved to: {report_path}")

if __name__ == "__main__":
    main()
