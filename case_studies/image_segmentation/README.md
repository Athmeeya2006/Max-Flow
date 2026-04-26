# Case Study 2: Image Segmentation

## Problem Description
Separate foreground from background in images using graph-cut techniques based on the min-cut max-flow theorem.

## Algorithm
Uses Edmonds-Karp algorithm to find minimum cut in a graph representation of the image.

## Graph Structure
- **Nodes**: Each pixel + source (foreground) + sink (background)
- **Terminal Edges**: 
  - Source to pixels (foreground likelihood)
  - Pixels to sink (background likelihood)
- **Neighbor Edges**: Smoothness constraints between adjacent pixels

## Min-Cut Max-Flow Theorem
The minimum cut that separates source from sink equals the maximum flow. By finding the max flow, we automatically identify the optimal segmentation boundary.

## Applications
- Photo editing (background removal)
- Medical imaging (tumor detection)
- Video processing (object tracking)
- Autonomous vehicles (object recognition)

## Compilation
```bash
cd case_studies/image_segmentation
g++ -std=c++17 -O2 -I../../common Edmonds-Karp_Implementation.cpp -o image_seg
./image_seg
```

## Key Features
- Global optimization (exact solution)
- Balances data term and smoothness term
- Fast computation for real-time applications
- Extensible to color, texture, and 3D data
