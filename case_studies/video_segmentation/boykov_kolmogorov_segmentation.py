#!/usr/bin/env python3
"""
Image Segmentation using Boykov-Kolmogorov Algorithm
Optimized for Grid Graphs (Computer Vision)

Steps:
1. Construct the graph: Each pixel is a node, edges connect neighbors
2. Set edge capacities: Based on intensity differences and terminal weights
3. Apply Boykov-Kolmogorov: Find maximum flow using search tree reuse
4. Find min-cut: Max-flow equals min-cut
5. Segment the image
"""

import numpy as np
from collections import deque
from PIL import Image
import os
import sys
import time
from typing import List, Tuple, Dict, Set

class BoykovKolmogorov:
    """
    Boykov-Kolmogorov Algorithm for Maximum Flow
    Maintains two search trees (S and T) and reuses them.
    """

    def __init__(self, num_vertices: int, source: int, sink: int):
        self.n = num_vertices
        self.source = source
        self.sink = sink
        
        # Graph structure
        # capacity[u][v] stores residual capacity
        # We use a dictionary of dictionaries for sparse graph efficiency
        self.capacity = [{} for _ in range(num_vertices)]
        # Reverse edge mapping for quick access
        self.reverse_map = [{} for _ in range(num_vertices)]
        
        # Tree structure
        # tree[u]: 0 = free, 1 = S-tree, 2 = T-tree
        self.tree = [0] * num_vertices
        # parent[u]: parent node in the search tree
        self.parent = [None] * num_vertices
        
        # Active nodes for growth phase
        self.active = deque()
        
        # Orphans for adoption phase
        self.orphans = deque()
        
        # Initialize terminals
        self.tree[source] = 1
        self.tree[sink] = 2
        self.parent[source] = source  # Source is its own parent (root)
        self.parent[sink] = sink      # Sink is its own parent (root)
        self.active.append(source)
        self.active.append(sink)
        
        # Timestamp to avoid re-scanning
        self.time = 0
        self.timestamp = [0] * num_vertices

    def add_edge(self, u: int, v: int, cap: int):
        """Add directed edge with capacity"""
        if cap <= 0: return
        
        # Add forward edge
        if v not in self.capacity[u]:
            self.capacity[u][v] = 0
        self.capacity[u][v] += cap
        
        # Add backward edge (initial capacity 0)
        if u not in self.capacity[v]:
            self.capacity[v][u] = 0
            
    def add_bidirectional_edge(self, u: int, v: int, cap: int):
        """Add undirected edge (two directed edges)"""
        self.add_edge(u, v, cap)
        self.add_edge(v, u, cap)

    def grow(self) -> int:
        """
        Grow the search trees (S and T) until they meet.
        Returns the connecting node (or -1 if no path found).
        """
        while self.active:
            u = self.active[0] # Peek
            
            # Check if u is still valid active node
            if self.tree[u] == 0:
                self.active.popleft()
                continue
                
            tree_type = self.tree[u]
            

            
            # If we are in T-tree, we need to check incoming edges too?
            # Standard BK implementation usually handles undirected edges or 
            # checks reverse edges for T-tree growth. 
            # For simplicity in this directed graph version, we assume 
            # the graph construction adds reverse edges with 0 capacity.
            # But wait, T-tree grows backwards.
            
            # Actually, for T-tree (sink side), we follow reverse edges with capacity > 0 in reverse graph
            # which corresponds to capacity > 0 in forward graph from OTHER to CURRENT.
            # But here we iterate outgoing edges.
            # Let's stick to the standard description where we check neighbors.
            
            # Refined logic for directed graph:
            # If u is in S-tree: look for v such that cap(u,v) > 0
            # If u is in T-tree: look for v such that cap(v,u) > 0 (incoming flow)
            
            # To support T-tree growth properly efficiently, we need incoming edges.
            # But since we added reverse edges with 0 capacity, we can just check all neighbors?
            # No, capacity[v][u] > 0 means we can push flow v->u.
            
            # Let's use the standard neighbor iteration but handle S and T cases.
            
            # If u is S-node: try to push to v
            if tree_type == 1:
                for v, cap in self.capacity[u].items():
                    if cap > 0:
                        if self.tree[v] == 0:
                            self.tree[v] = 1
                            self.parent[v] = u
                            self.active.append(v)
                        elif self.tree[v] == 2:
                            return u, v # S -> T connection
            
            if tree_type == 2:
                for v in self.capacity[u]: # v is neighbor of u
                    # Check if there is capacity from v to u
                    if self.capacity[v].get(u, 0) > 0:
                        if self.tree[v] == 0:
                            self.tree[v] = 2
                            self.parent[v] = u # Parent in T-tree points towards sink (u is closer to sink)
                            self.active.append(v)
                        elif self.tree[v] == 1:
                            return v, u # S -> T connection
            
            self.active.popleft()
            
        return -1, -1

    def augment(self, u: int, v: int) -> int:
        """
        Augment flow along the path found through edge u->v.
        u is in S-tree, v is in T-tree.
        """
        # Find bottleneck capacity
        bottleneck = self.capacity[u][v]
        
        # Trace back in S-tree
        curr = u
        while curr != self.source:
            p = self.parent[curr]
            bottleneck = min(bottleneck, self.capacity[p][curr])
            curr = p
            
        # Trace forward in T-tree
        curr = v
        while curr != self.sink:
            p = self.parent[curr]
            # Parent in T-tree is towards sink, so edge is curr -> p
            bottleneck = min(bottleneck, self.capacity[curr][p])
            curr = p
            
        # Push flow
        self.capacity[u][v] -= bottleneck
        self.capacity[v][u] += bottleneck
        
        # Update S-tree
        curr = u
        while curr != self.source:
            p = self.parent[curr]
            self.capacity[p][curr] -= bottleneck
            self.capacity[curr][p] += bottleneck
            if self.capacity[p][curr] == 0:
                self.parent[curr] = None
                self.orphans.append(curr)
            curr = p
            
        # Update T-tree
        curr = v
        while curr != self.sink:
            p = self.parent[curr]
            self.capacity[curr][p] -= bottleneck
            self.capacity[p][curr] += bottleneck
            if self.capacity[curr][p] == 0:
                self.parent[curr] = None
                self.orphans.append(curr)
            curr = p
            
        return bottleneck

    def find_origin(self, node: int) -> int:
        """Trace back parent pointers to find the origin (source or sink)"""
        curr = node
        visited = set()
        while curr is not None:
            if curr in visited: return None # Cycle detected
            visited.add(curr)
            if curr == self.source: return self.source
            if curr == self.sink: return self.sink
            if self.parent[curr] == curr: return curr # Should be source/sink
            curr = self.parent[curr]
        return None

    def adopt(self):
        """
        Process orphans (nodes disconnected from source/sink) to repair trees.
        """
        while self.orphans:
            u = self.orphans.popleft()
            
            if self.tree[u] == 1: # S-tree orphan
                # Try to find a new parent from neighbors in S-tree
                found = False
                for v in self.capacity[u]: # Neighbors
                    # Check incoming edge v->u
                    if self.capacity[v].get(u, 0) > 0:
                        if self.tree[v] == 1 and self.parent[v] is not None:
                             # Check if v is rooted to source
                             origin = self.find_origin(v)
                             if origin == self.source:
                                 self.parent[u] = v
                                 found = True
                                 break
                
                if not found:
                    # Remove u from S-tree and make its children orphans
                    for v, cap in self.capacity[u].items():
                        if self.tree[v] == 1 and self.parent[v] == u:
                            self.parent[v] = None
                            self.orphans.append(v)
                    self.tree[u] = 0
            
            elif self.tree[u] == 2: # T-tree orphan
                # Try to find new parent p such that u->p has capacity
                found = False
                for v, cap in self.capacity[u].items():
                    if cap > 0:
                        if self.tree[v] == 2 and self.parent[v] is not None:
                            # Check if v is rooted to sink
                            origin = self.find_origin(v)
                            if origin == self.sink:
                                self.parent[u] = v
                                found = True
                                break
                            
                if not found:
                    # Remove u from T-tree
                    # Children of u in T-tree are nodes v such that v->u (parent of v is u)
                    for v in self.capacity[u]:
                        if self.tree[v] == 2 and self.parent[v] == u:
                            self.parent[v] = None
                            self.orphans.append(v)
                    self.tree[u] = 0

    def max_flow(self) -> int:
        flow = 0
        while True:
            u, v = self.grow()
            if u == -1:
                break
            
            pushed = self.augment(u, v)
            flow += pushed
            
            self.adopt()
            
        return flow

    def get_source_partition(self) -> Set[int]:
        """Return all nodes in the S-tree (Source partition)"""
        return {u for u in range(self.n) if self.tree[u] == 1}

class ImageSegmentation:
    """
    Image Segmentation using Graph-Cut with Boykov-Kolmogorov Algorithm
    """

    def __init__(self, image_path: str, smoothness: int = 50, max_dimension: int = 80, mode: str = 'intensity'):
        self.image_path = image_path
        self.smoothness = smoothness
        self.mode = mode

        # Load image
        if self.mode == 'green_screen':
            self.img_pil = Image.open(image_path).convert('RGB')
        else:
            self.img_pil = Image.open(image_path).convert('L')
            
        original_width, original_height = self.img_pil.size

        if max(original_width, original_height) > max_dimension:
            if original_width > original_height:
                new_width = max_dimension
                new_height = int(original_height * max_dimension / original_width)
            else:
                new_height = max_dimension
                new_width = int(original_width * max_dimension / original_height)

            self.img_pil = self.img_pil.resize((new_width, new_height), Image.LANCZOS)
            # print(f"\n⚠️  Image resized: {original_width}×{original_height} → {new_width}×{new_height}")

        self.width, self.height = self.img_pil.size
        
        if self.mode == 'green_screen':
            self.pixels = np.array(self.img_pil, dtype=np.uint8) # RGB
        else:
            self.pixels = np.array(self.img_pil, dtype=np.uint8) # Grayscale

        # print(f"\nImage loaded: {os.path.basename(image_path)}")
        # print(f"  Final dimensions: {self.width} × {self.height}")

    def pixel_to_node(self, x: int, y: int) -> int:
        return y * self.width + x

    def build_graph(self) -> Tuple[BoykovKolmogorov, int, int]:
        num_pixels = self.width * self.height
        source = num_pixels
        sink = num_pixels + 1
        total_nodes = num_pixels + 2

        # print(f"\nStep 1-2: Building graph...")
        bk = BoykovKolmogorov(total_nodes, source, sink)
        edge_count = 0

        # print(f"  Adding terminal edges...")
        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)
                
                if self.mode == 'green_screen':
                    # Green Screen Logic
                    # Green is (0, 255, 0)
                    # Calculate distance to Green
                    r, g, b = self.pixels[y, x]
                    # Cast to int to avoid overflow (uint8 wraps around)
                    r, g, b = int(r), int(g), int(b)
                    
                    # Simple Euclidean distance in RGB
                    # dist = sqrt((r-0)^2 + (g-255)^2 + (b-0)^2)
                    # We want:
                    # Small distance (Green) -> High BG weight (Sink)
                    # Large distance (Not Green) -> High FG weight (Source)
                    
                    dist_g = np.sqrt(r**2 + (g-255)**2 + b**2)
                    max_dist = 442.0 # sqrt(255^2 + 255^2 + 255^2) approx
                    
                    # Normalize distance 0..255
                    norm_dist = int((dist_g / max_dist) * 255)
                    
                    # If close to green (small norm_dist), it should be background (Sink)
                    # So Sink weight should be high when norm_dist is low
                    # Let's say:
                    # Sink Weight = 255 - norm_dist (High for Green)
                    # Source Weight = norm_dist (High for Non-Green)
                    
                    # Boost the separation
                    if norm_dist < 80: # Very Green
                        bg_weight = 1000
                        fg_weight = 0
                    else:
                        bg_weight = 255 - norm_dist
                        fg_weight = norm_dist
                        
                else:
                    # Intensity Logic (Bright = FG)
                    intensity = int(self.pixels[y, x])
                    fg_weight = intensity
                    bg_weight = 255 - intensity
                
                bk.add_edge(source, node, fg_weight)
                bk.add_edge(node, sink, bg_weight)
                edge_count += 2

        # print(f"  Adding neighbor edges...")
        for y in range(self.height):
            for x in range(self.width):
                node = self.pixel_to_node(x, y)

                # Helper to get difference
                def get_diff(p1, p2):
                    if self.mode == 'green_screen':
                        # RGB difference (L1 norm)
                        return np.sum(np.abs(p1.astype(int) - p2.astype(int))) // 3
                    else:
                        return abs(int(p1) - int(p2))

                # Right neighbor
                if x + 1 < self.width:
                    neighbor = self.pixel_to_node(x + 1, y)
                    diff = get_diff(self.pixels[y, x], self.pixels[y, x + 1])
                    weight = self.smoothness + (255 - diff) // 5
                    bk.add_bidirectional_edge(node, neighbor, weight)
                    edge_count += 2

                # Bottom neighbor
                if y + 1 < self.height:
                    neighbor = self.pixel_to_node(x, y + 1)
                    diff = get_diff(self.pixels[y, x], self.pixels[y + 1, x])
                    weight = self.smoothness + (255 - diff) // 5
                    bk.add_bidirectional_edge(node, neighbor, weight)
                    edge_count += 2

        # print(f"  Total edges added: {edge_count}")
        return bk, source, sink

    def segment(self) -> Tuple[np.ndarray, Dict]:
        start_time = time.time()
        bk, source, sink = self.build_graph()
        build_time = time.time() - start_time

        print(f"\nStep 3: Running Boykov-Kolmogorov algorithm...")
        flow_start = time.time()
        max_flow_value = bk.max_flow()
        flow_time = time.time() - flow_start

        print(f"  Maximum flow: {max_flow_value}")
        print(f"  Runtime (max-flow): {flow_time:.3f} seconds")

        print(f"\nStep 4: Finding minimum cut...")
        cut_start = time.time()
        source_side = bk.get_source_partition()
        cut_time = time.time() - cut_start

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

        total_time = time.time() - start_time
        
        metrics = {
            'filename': os.path.basename(self.image_path),
            'width': self.width,
            'height': self.height,
            'total_pixels': self.width * self.height,
            'max_flow': max_flow_value,
            'foreground_pixels': foreground_count,
            'background_pixels': self.width * self.height - foreground_count,
            'foreground_percent': 100 * foreground_count / (self.width * self.height),
            'build_time': build_time,
            'flow_time': flow_time,
            'cut_time': cut_time,
            'total_time': total_time
        }

        return segmented, metrics

def process_image(input_path: str, output_path: str, smoothness: int = 50, max_dimension: int = 150) -> Dict:
    print(f"\n{'='*70}")
    print(f"Processing: {os.path.basename(input_path)}")
    print(f"{'='*70}")

    try:
        out_dir = os.path.dirname(output_path)
        if out_dir: os.makedirs(out_dir, exist_ok=True)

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
    INPUT_IMAGES = [
        "./../data/Sheep.jpg",
        "./../data/Football.jpg",
        "./../data/Penguin.jpg"
    ]
    OUTPUT_DIR = "./output"
    METRICS_DIR = "./metrics"
    SMOOTHNESS = 50
    MAX_DIMENSION = 80

    print("="*70)
    print("BOYKOV-KOLMOGOROV IMAGE SEGMENTATION")
    print("="*70)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(METRICS_DIR, exist_ok=True)

    for input_image in INPUT_IMAGES:
        if not os.path.exists(input_image):
            print(f"Error: Input image not found: {input_image}")
            continue

        base_name = os.path.splitext(os.path.basename(input_image))[0]
        output_image = os.path.join(OUTPUT_DIR, f"{base_name}_output.png")

        metrics = process_image(input_image, output_image, SMOOTHNESS, MAX_DIMENSION)

        if metrics:
            report_path = os.path.join(METRICS_DIR, f"metrics_{base_name}.txt")
            with open(report_path, 'w') as f:
                f.write("=" * 70 + "\n")
                f.write("  IMAGE SEGMENTATION METRICS - BOYKOV-KOLMOGOROV ALGORITHM (PYTHON)\n")
                f.write("=" * 70 + "\n\n")
                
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
                f.write(f"  Foreground pixels: {metrics['foreground_pixels']:,} ({metrics['foreground_percent']:.1f}%)\n")
                f.write(f"  Background pixels: {metrics['background_pixels']:,} ({100 - metrics['foreground_percent']:.1f}%)\n\n")
                
                f.write("Performance Metrics:\n")
                f.write(f"  Graph construction time: {metrics['build_time']:.3f} seconds\n")
                f.write(f"  Max-flow computation time: {metrics['flow_time']:.3f} seconds\n")
                f.write(f"  Min-cut extraction time: {metrics['cut_time']:.3f} seconds\n")
                f.write(f"  Total processing time: {metrics['total_time']:.3f} seconds\n\n")
                
                f.write("Graph Statistics:\n")
                f.write(f"  Total nodes: {metrics['total_pixels'] + 2:,} (pixels + source + sink)\n")
                f.write(f"  Approximate edges: ~{metrics['total_pixels'] * 4:,}\n")
                f.write("  Edge types:\n")
                f.write("    - Terminal edges: source→pixels and pixels→sink\n")
                f.write("    - Neighbor edges: horizontal and vertical pixel connections\n\n")
                f.write("=" * 70 + "\n")
            print(f"Metrics saved to {report_path}")

if __name__ == "__main__":
    main()
