import sys
import os
import glob
import time
from PIL import Image
import numpy as np

# Import local Boykov-Kolmogorov implementation
try:
    from boykov_kolmogorov_segmentation import ImageSegmentation
except ImportError as e:
    print(f"Error importing Boykov-Kolmogorov: {e}")
    sys.exit(1)

def segment_video_frames(input_dir, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    frames = sorted(glob.glob(os.path.join(input_dir, "*.png")))
    print(f"Found {len(frames)} frames in {input_dir}")

    total_time = 0
    
    for i, frame_path in enumerate(frames):
        frame_name = os.path.basename(frame_path)
        output_path = os.path.join(output_dir, frame_name)
        
        print(f"Processing frame {i+1}/{len(frames)}: {frame_name}...", end="", flush=True)
        
        start_time = time.time()
        
        # Initialize segmentation for this frame
        # We use a smaller max_dimension to keep it fast for video
        seg = ImageSegmentation(frame_path, smoothness=50, max_dimension=100)
        segmented, metrics = seg.segment()
        
        # Save result
        result_img = Image.fromarray(segmented, mode='L')
        result_img.save(output_path)
        
        duration = time.time() - start_time
        total_time += duration
        print(f" Done ({duration:.3f}s)")

    print(f"\nVideo segmentation complete.")
    print(f"Total time: {total_time:.2f}s")
    print(f"Average FPS: {len(frames) / total_time:.2f}")

if __name__ == "__main__":
    input_frames_dir = os.path.join(BASE_DIR, "input_frames")
    output_frames_dir = os.path.join(BASE_DIR, "output_frames")
    segment_video_frames(input_frames_dir, output_frames_dir)
