import cv2
import numpy as np
import os
import sys
import tempfile
from PIL import Image

# Import local Boykov-Kolmogorov implementation
try:
    from boykov_kolmogorov_segmentation import ImageSegmentation
except ImportError as e:
    print(f"Error importing Boykov-Kolmogorov: {e}")
    sys.exit(1)

def process_video(input_path, output_path, max_dimension=100, mode='intensity'):
    if not os.path.exists(input_path):
        print(f"Error: Input file not found: {input_path}")
        return

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"Error: Could not open video: {input_path}")
        return

    # Get video properties
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"Processing video: {input_path}")
    print(f"Mode: {mode}")
    print(f"Dimensions: {width}x{height}, FPS: {fps}, Total Frames: {total_frames}")

    # Calculate new dimensions based on max_dimension (preserving aspect ratio)
    if max(width, height) > max_dimension:
        if width > height:
            new_width = max_dimension
            new_height = int(height * max_dimension / width)
        else:
            new_height = max_dimension
            new_width = int(width * max_dimension / height)
    else:
        new_width = width
        new_height = height
    
    print(f"Processing Resolution: {new_width}x{new_height}")

    # Initialize VideoWriter
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (new_width, new_height), isColor=True)

    frame_idx = 0
    
    # Create a temporary directory for frame processing
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_input = os.path.join(temp_dir, "temp_in.png")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Check if we are in a TTY (terminal) or subprocess
            if sys.stdout.isatty():
                print(f"Processing frame {frame_idx+1}/{total_frames}...", end="\r")
            else:
                # For subprocess (Dashboard), print with newline and flush
                print(f"Processing frame {frame_idx+1}/{total_frames}...", flush=True)
            
            # Save frame to temp file
            cv2.imwrite(temp_input, frame)
            
            # Run segmentation
            # We suppress stdout to avoid spamming the console
            sys.stdout = open(os.devnull, 'w')
            try:
                seg = ImageSegmentation(temp_input, smoothness=50, max_dimension=max_dimension, mode=mode)
                segmented, _ = seg.segment()
            finally:
                sys.stdout = sys.__stdout__
            
            # Resize original frame to match processing dimensions
            frame_resized = cv2.resize(frame, (new_width, new_height))
            
            # Ensure mask is uint8 and binary (0 or 1)
            mask = segmented.astype(np.uint8)
            if mask.max() > 1:
                mask = mask // 255
            
            # Apply mask to frame (Broadcast mask to 3 channels)
            # Foreground = Frame * Mask
            # Background = Black
            masked_frame = frame_resized * mask[:, :, np.newaxis]
            masked_frame = masked_frame.astype(np.uint8)
            
            # Write to video
            out.write(masked_frame)
            
            frame_idx += 1

    cap.release()
    out.release()
    print(f"\nVideo processing complete. Output saved to: {output_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Process video for background removal using Graph Cuts.")
    parser.add_argument("input_video", help="Path to input video file")
    parser.add_argument("output_video", nargs='?', help="Path to output video file (optional)")
    parser.add_argument("--green-screen", action="store_true", help="Enable Green Screen mode (removes green background)")
    
    args = parser.parse_args()
    
    input_path = args.input_video
    output_path = args.output_video
    
    if not output_path:
        # Auto-generate output path
        base, ext = os.path.splitext(input_path)
        output_path = f"{base}_segmented{ext}"
        print(f"No output path provided. Saving to: {output_path}")
    
    mode = 'green_screen' if args.green_screen else 'intensity'
    
    process_video(input_path, output_path, mode=mode)
