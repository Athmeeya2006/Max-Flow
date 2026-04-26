# Push-Relabel Algorithm for Image Segmentation

## Overview

This directory contains the **Push-Relabel algorithm** implementation for binary image segmentation using graph cuts. Push-Relabel is a maximum flow algorithm that uses local push and relabel operations instead of finding augmenting paths.

## Algorithm Details

### Push-Relabel Algorithm
- **Type**: Maximum flow / Graph-cut based segmentation
- **Time Complexity**: O(V²E) with FIFO selection, O(V³) worst case
- **Space Complexity**: O(V + E)
- **Characteristics**:
  - Uses height labels for vertices
  - Local push operations to move flow
  - Relabel operations to adjust heights
  - FIFO queue for active vertex selection

### Key Concepts

1. **Preflow**: Unlike Edmonds-Karp, Push-Relabel maintains excess flow at vertices
2. **Height Labels**: Each vertex has a height; flow can only be pushed downhill
3. **Push Operation**: Send flow from vertex u to v when height[u] = height[v] + 1
4. **Relabel Operation**: Increase height of a vertex when no push is possible

### Advantages over Edmonds-Karp
- ✓ No need to search for augmenting paths repeatedly
- ✓ Local operations allow better cache performance
- ✓ More suitable for parallelization
- ✓ Can be faster on dense graphs

### Challenges
- ✗ Many relabel operations on complex images
- ✗ Higher memory usage for maintaining height labels and excess
- ✗ Can be slower than Edmonds-Karp on simple images due to overhead

## Implementation Details

### Graph Construction

Each image is converted to a flow network:

```
Source (s) → Pixels → Sink (t)
           ↕
        Neighbors
```

1. **Nodes**: Each pixel is a node, plus source and sink nodes
   - Total nodes = width × height + 2

2. **Terminal Edges**:
   - Source → Pixel: capacity = pixel intensity (foreground likelihood)
   - Pixel → Sink: capacity = 255 - intensity (background likelihood)

3. **Neighbor Edges**:
   - 4-connectivity (up, down, left, right)
   - Capacity based on intensity similarity
   - Weight = smoothness + (255 - |intensity_diff|) / 5

### Segmentation Process

1. **Build Graph**: Construct flow network from image
2. **Run Push-Relabel**: Compute maximum flow from source to sink
3. **Find Min-Cut**: By max-flow min-cut theorem, max flow = min cut
4. **Extract Segmentation**: BFS from source to find reachable pixels
   - Reachable pixels = Foreground (white)
   - Unreachable pixels = Background (black)

## Memory Optimization

This implementation uses **sparse graph representation** with dictionaries instead of adjacency matrices to handle large images efficiently:

- Capacity and flow stored as `{(u,v): value}` dictionaries
- Only stores edges that actually exist
- Reduces memory from O(V²) to O(E)

## Usage

### Single Image Processing

```bash
python3 push_relabel_segmentation.py <input_image> [output_image]
```

Example:
```bash
python3 push_relabel_segmentation.py ../data/Football.jpg output/Football_output.png
```

### Batch Processing

```bash
python3 push_relabel_segmentation.py --batch <input_dir> [output_dir]
```

Example:
```bash
python3 push_relabel_segmentation.py --batch ../data output
```

### Parameters

- `--smoothness <value>`: Smoothness parameter for neighbor edges (default: 50)
- `--max-dim <value>`: Maximum image dimension in pixels (default: 80)

### Image Resizing

Images larger than `max_dimension` pixels in either width or height are automatically resized while maintaining aspect ratio. This is necessary because:

- Push-Relabel complexity grows with V³ (number of vertices cubed)
- A 500×500 image = 250,000 nodes → billions of operations
- An 80×80 image = 6,400 nodes → much more tractable

**Default**: 80 pixels (for reasonable performance in Python)

## Results

### Performance Summary (on test images)

| Image | Dimensions | Pixels | Time | Push Ops | Relabel Ops | Flow Value |
|-------|-----------|--------|------|----------|-------------|------------|
| Football | 80×79 | 6,320 | 65.5s | 470,605 | 15,492,120 | 116,131 |
| Penguin | 80×53 | 4,240 | 27.9s | 1,066,039 | 6,255,626 | 288,708 |
| Sheep | 80×53 | 4,240 | 26.6s | 628,241 | 6,085,174 | 277,386 |

### Key Observations

1. **Football (Slowest)**:
   - Most relabel operations (15.5M)
   - Complex boundaries (multiple players)
   - Highest relabel-to-push ratio (~33:1)

2. **Penguin (Middle)**:
   - Clear subject distinction
   - More pushes, fewer relabels
   - Better flow characteristics

3. **Sheep (Fastest)**:
   - Best performance overall
   - Smooth segmentation boundaries
   - Optimal push/relabel ratio (~9.7:1)

## File Structure

```
Push-Relabel_Implementation/
├── push_relabel_segmentation.py  # Main implementation
├── output/                         # Segmented images
│   ├── Football_output.png
│   ├── Penguin_output.png
│   ├── Sheep_output.png
│   
└── metrics/                        # Individual image metrics
    ├── metrics_Football.txt
    ├── metrics_Penguin.txt
    └── metrics_Sheep.txt
    └── segmentation_metrics.txt   # Overall metrics report
```

## Dependencies

```bash
pip install numpy pillow
```

Or using conda:
```bash
conda install numpy pillow
```

## Algorithm Comparison

### Push-Relabel vs Edmonds-Karp

| Aspect | Push-Relabel | Edmonds-Karp |
|--------|-------------|--------------|
| Approach | Local operations | Path finding |
| Complexity | O(V²E) - O(V³) | O(VE²) |
| Path finding | Not needed | BFS per iteration |
| Memory | Higher (heights, excess) | Lower |
| Parallelization | Easier | Harder |
| Best for | Dense graphs | Sparse graphs |
| Image segmentation | Good for large images | Good for small images |

## Performance Tips

1. **Reduce Image Size**: Use smaller `--max-dim` for faster processing
2. **Adjust Smoothness**: Lower smoothness = faster but less smooth segmentation
3. **Use Batch Mode**: More efficient for multiple images
4. **Memory**: Close other applications when processing large images

## Technical Notes

### Why is it slower than expected?

1. **Python Overhead**: Python's dictionary operations and loops are slower than C++
2. **Dense Graphs**: Images create very dense graphs (each pixel has 4+ neighbors)
3. **Many Relabels**: Complex images require millions of relabel operations
4. **FIFO Queue**: Managing the active vertex queue has overhead

### Optimization Opportunities

- Implementing in C++ would be 10-100x faster
- Using gap relabeling heuristic would reduce relabel operations
- Parallel push operations could utilize multiple cores
- Better data structures (e.g., priority queues) might help

## References

1. Goldberg, A. V., & Tarjan, R. E. (1988). "A new approach to the maximum-flow problem"
2. Boykov, Y., & Kolmogorov, V. (2004). "An experimental comparison of min-cut/max-flow algorithms"
3. Max-Flow Min-Cut Theorem (Ford-Fulkerson, 1956)

## Acknowledgments

Part of the FlowMax project demonstrating maximum flow algorithms for various applications.

---

**Note**: For production use or larger images, consider using optimized libraries like:
- OpenCV's grabCut
- scikit-image's graph cuts
- PyMaxflow (Python bindings for C++ implementation)
