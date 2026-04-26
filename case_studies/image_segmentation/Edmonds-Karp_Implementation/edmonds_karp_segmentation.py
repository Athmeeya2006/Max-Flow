#!/usr/bin/env python3
"""
Image Segmentation using Edmonds-Karp Algorithm
Based on Min-Cut Max-Flow Theorem

Steps:
1. Construct the graph: Each pixel is a node, edges connect neighbors
2. Set edge capacities: Based on intensity differences and terminal weights
3. Apply Edmonds-Karp: Find maximum flow from source to sink via augmenting paths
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


class EdmondsKarp:
    """
    Edmonds-Karp Algorithm implementation for Maximum Flow.
    Uses BFS to find the shortest augmenting path in the residual graph.
    """

    def __init__(self, num_vertices: int):
        """
        Initialize the graph with given number of vertices

        Args:
            num_vertices: Total number of nodes in the graph
        """
        self.n = num_vertices
        # Capacity matrix: capacity[u][v] = capacity from u to v
        # Note: For large images, this matrix is memory intensive.
        self.capacity = [[0] * num_vertices for _ in range(num_vertices)]
        # Flow matrix: flow[u][v] = current flow from u to v
        self.flow = [[0] * num_vertices for _ in range(num_vertices)]
        # Adjacency list for efficiency (to avoid iterating all N nodes)
        self.adj = [[] for _ in range(num_vertices)]
        # Parent array to store the path found by BFS
        self.parent = [-1] * num_vertices

    def add_edge(self, u: int, v: int, cap: int):
        """
        Add an edge from u to v with given capacity

        Args:
            u: Source vertex
            v: Destination vertex
            cap: Capacity of the edge
        """
        if cap <= 0:
            return

        self.capacity[u][v] += cap

        # Add to adjacency list if not already present
        if v not in self.adj[u]:
            self.adj[u].append(v)
        if u not in self.adj[v]:
            self.adj[v].append(u)

    def bfs(self, source: int, sink: int) -> bool:
        """
        Find shortest augmenting path using BFS.
        Updates self.parent to store the path.

        Args:
            source: Source node
            sink: Sink node

        Returns:
            True if sink is reachable (augmenting path exists), False otherwise
        """
        self.parent = [-1] * self.n
        visited = [False] * self.n
        queue = deque([source])
        visited[source] = True
        self.parent[source] = -1

        while queue:
            u = queue.popleft()

            for v in self.adj[u]:
                # check if not visited and residual capacity exists
                if not visited[v] and self.capacity[u][v] - self.flow[u][v] > 0:
                    queue.append(v)
                    visited[v] = True
                    self.parent[v] = u
                    
                    # If we found the sink, we can stop early
                    if v == sink:
                        return True

        return False

    def max_flow(self, source: int, sink: int) -> int:
        """
        Compute maximum flow from source to sink using Edmonds-Karp

        Args:
            source: Source node
            sink: Sink node

        Returns:
            Maximum flow value
        """
  
        max_flow_value = 0
        path_count = 0

        # While there is an augmenting path from source to sink
        while self.bfs(source, sink):
            path_count += 1
            
            # Find minimum residual capacity of the edges along the path filled by BFS
            path_flow = float('inf')
            s = sink
            while s != source:
                u = self.parent[s]
                residual = self.capacity[u][s] - self.flow[u][s]
                path_flow = min(path_flow, residual)
                s = u

            # Add path flow to overall flow
            max_flow_value += path_flow

            # update residual capacities of the edges and reverse edges along the path
            v = sink
            while v != source:
                u = self.parent[v]
                self.flow[u][v] += path_flow
                self.flow[v][u] -= path_flow
                v = u
            
            # Optional: Print progress every 100 paths to show it's working
            if path_count % 100 == 0:
                print(f"    Augmenting paths found: {path_count}...", end="\r")

        print(f"  Edmonds-Karp finished. Total augmenting paths: {path_count}")
        return max_flow_value

    def get_min_cut(self, source: int) -> Set[int]:
        """
        Get the set of vertices reachable from source in residual graph
        after Max-Flow is calculated.

        Args:
            source: Source node

        Returns:
            Set of vertices reachable from source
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
    Image Segmentation using Graph-Cut with Edmonds-Karp Algorithm
    """

    def __init__(self, image_path: str, smoothness: int = 50, max_dimension: int = 80):
        """
        Initialize image segmentation

        Args:
            image_path: Path to input image
            smoothness: Smoothness parameter for neighbor edges
            max_dimension: Maximum width or height (images larger than this will be resized)
        """
        self.image_path = image_path
        self.smoothness = smoothness

        # Load and convert image to grayscale
        img = Image.open(image_path).convert('L')
        original_width, original_height = img.size

        # Resize if image is too large (to avoid computational explosion)
        if max(original_width, original_height) > max_dimension:
            # Calculate new dimensions while maintaining aspect ratio
            if original_width > original_height:
                new_width = max_dimension
                new_height = int(original_height * max_dimension / original_width)
            else:
                new_height = max_dimension
                new_width = int(original_width * max_dimension / original_height)

            img = img.resize((new_width, new_height), Image.LANCZOS)
            print(f"\n⚠️  Image resized: {original_width}×{original_height} → {new_width}×{new_height}")
            print(f"   (Original would require {original_width * original_height:,} nodes)")
            print(f"   (Resized requires {new_width * new_height:,} nodes - "
                  f"{100*new_width*new_height/(original_width*original_height):.1f}% of original)")

        self.width, self.height = img.size
        self.pixels = np.array(img, dtype=np.uint8)

        print(f"\nImage loaded: {os.path.basename(image_path)}")
        print(f"  Final dimensions: {self.width} × {self.height}")
        print(f"  Total pixels: {self.width * self.height}")

        # Warn if still large
        total_pixels = self.width * self.height
        if total_pixels > 30000:
            print(f"  ⚠️  WARNING: Large image! Processing may be heavy for max-flow.")
            estimated_time = total_pixels / 3000  # rough estimate
            print(f"  Rough estimated time: {estimated_time:.1f} seconds")

    def pixel_to_node(self, x: int, y: int) -> int:
        """Convert pixel coordinates to node index"""
        return y * self.width + x

    def node_to_pixel(self, node: int) -> Tuple[int, int]:
        """Convert node index to pixel coordinates"""
        y = node // self.width
        x = node % self.width
        return x, y

    def build_graph(self) -> Tuple[EdmondsKarp, int, int]:
        """
        Step 1 & 2: Construct the graph and set edge capacities

        Each pixel is a node. Edges connect:
        - Source to pixels (foreground likelihood)
        - Pixels to sink (background likelihood)
        - Neighboring pixels (smoothness constraint)

        Returns:
            Tuple of (graph, source_node, sink_node)
        """
        num_pixels = self.width * self.height
        source = num_pixels      # Source node index
        sink = num_pixels + 1    # Sink node index
        total_nodes = num_pixels + 2

        print(f"\nStep 1-2: Building graph...")
        print(f"  Nodes: {total_nodes} ({num_pixels} pixels + source + sink)")

        # Create graph (USING EDMONDS KARP)
        graph = EdmondsKarp(total_nodes)

        # Step 2: Set edge capacities
        edge_count = 0

        print(f"  Adding terminal edges (source ↔ pixels ↔ sink)...")
        # Terminal edges: source to pixels and pixels to sink
        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)
                intensity = int(self.pixels[y, x])

                # Foreground terminal weight (bright pixels likely foreground)
                fg_weight = intensity

                # Background terminal weight (dark pixels likely background)
                bg_weight = 255 - intensity

                # Add edges
                graph.add_edge(source, node, fg_weight)
                graph.add_edge(node, sink, bg_weight)
                edge_count += 2

        print(f"  Adding neighbor edges (smoothness constraints)...")
        # Neighbor edges: connect adjacent pixels with smoothness weight
        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)

                # Right neighbor
                if x + 1 < self.width:
                    neighbor = self.pixel_to_node(x + 1, y)

                    # Compute edge weight based on intensity difference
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

        Steps:
        3. Apply Edmonds-Karp to find maximum flow
        4. Find min-cut (equals max-flow by theorem)
        5. Segment image based on min-cut

        Returns:
            Tuple of (segmented_image, metrics)
        """
        # Step 1-2: Build graph
        start_time = time.time()
        graph, source, sink = self.build_graph()
        build_time = time.time() - start_time

        # Step 3: Apply Edmonds-Karp algorithm
        print(f"\nStep 3: Running Edmonds-Karp algorithm...")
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

        # By max-flow min-cut theorem: max_flow = min_cut_value
        print(f"  Min-cut value: {max_flow_value} (equals max-flow)")
        print(f"  Nodes on source side: {len(source_side)}")

        # Step 5: Segment the image
        print(f"\nStep 5: Segmenting image...")
        segmented = np.zeros((self.height, self.width), dtype=np.uint8)

        foreground_count = 0
        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)

                if node in source_side:
                    # Foreground (reachable from source)
                    segmented[y, x] = 255
                    foreground_count += 1
                else:
                    # Background
                    segmented[y, x] = 0

        background_count = self.width * self.height - foreground_count

        print(f"  Foreground pixels: {foreground_count} "
              f"({100*foreground_count/(self.width*self.height):.1f}%)")
        print(f"  Background pixels: {background_count} "
              f"({100*background_count/(self.width*self.height):.1f}%)")

        total_time = time.time() - start_time

        # Collect metrics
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
    """
    Process a single image for segmentation

    Args:
        input_path: Path to input image
        output_path: Path to save segmented image
        smoothness: Smoothness parameter
        max_dimension: Maximum dimension for resizing large images

    Returns:
        Dictionary of metrics
    """
    print(f"\n{'='*70}")
    print(f"Processing: {os.path.basename(input_path)}")
    print(f"{'='*70}")

    try:
        # Ensure output directory exists
        out_dir = os.path.dirname(output_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)

        # Perform segmentation
        seg = ImageSegmentation(input_path, smoothness, max_dimension)
        segmented, metrics = seg.segment()

        # Save result
        result_img = Image.fromarray(segmented, mode='L')
        result_img.save(output_path)

        print(f"\nSegmentation complete!")
        print(f"  Output saved to: {output_path}")
        print(f"  Total processing time: {metrics['total_time']:.3f} seconds")

        return metrics

    except Exception as e:
        print(f"\nError processing {input_path}: {e}")
        import traceback
        traceback.print_exc()
        return None


def generate_report(metrics_list: List[Dict], output_dir: str):
    """
    Generate a comprehensive metrics report

    Args:
        metrics_list: List of metrics dictionaries
        output_dir: Directory to save report
    """
    report_path = os.path.join(output_dir, 'metrics_python.txt')

    with open(report_path, 'w') as f:
        f.write("="*70 + "\n")
        f.write("  IMAGE SEGMENTATION METRICS - EDMONDS-KARP ALGORITHM (PYTHON)\n")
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
        f.write("  Name: Edmonds-Karp Algorithm\n")
        f.write("  Method: Shortest Augmenting Path (BFS)\n")
        f.write("  Typical Time Complexity: O(V * E^2)\n")
        f.write("  Space Complexity: O(V^2) in this implementation (capacity/flow matrices)\n")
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
    MAX_DIMENSION = 80      # Maximum width/height (images will be resized if larger)

    # ============================================================

    print("="*70)
    print("EDMONDS-KARP IMAGE SEGMENTATION - MULTI IMAGE")
    print("="*70)
    print(f"\nConfiguration:")
    print(f"  Images: {', '.join(INPUT_IMAGES)}")
    print(f"  Output directory: {OUTPUT_DIR}")
    print(f"  Metrics directory: {METRICS_DIR}")
    print(f"  Smoothness parameter: {SMOOTHNESS}")
    print(f"  Max dimension: {MAX_DIMENSION}")
    print(f"\nImages larger than {MAX_DIMENSION}×{MAX_DIMENSION} will be automatically resized")
    print(f"   to keep max-flow computation manageable.\n")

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
                f.write("  IMAGE SEGMENTATION METRICS - EDMONDS-KARP ALGORITHM (PYTHON)\n")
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

    print(f"\n{'='*70}")
    print("PROCESSING COMPLETE!")
    print(f"{'='*70}")
    print(f"  Segmented images saved to: {OUTPUT_DIR}")
    print(f"  Metrics reports saved to: {METRICS_DIR}")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()