import cv2
import numpy as np
import os

def generate_video(output_path, width=320, height=240, frames=60):
    # Define the codec and create VideoWriter object
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, 30.0, (width, height))

    print(f"Generating video: {output_path}")
    
    for i in range(frames):
        # Create a black background
        frame = np.zeros((height, width, 3), np.uint8)
        
        # Moving circle
        center_x = int(width * (0.2 + 0.6 * (i / frames)))
        center_y = int(height / 2)
        radius = 30
        color = (255, 255, 255) # White
        thickness = -1 # Filled
        
        cv2.circle(frame, (center_x, center_y), radius, color, thickness)
        
        # Add some noise/texture to make it interesting
        noise = np.random.randint(0, 50, (height, width, 3), dtype=np.uint8)
        frame = cv2.add(frame, noise)

        out.write(frame)

    out.release()
    print("Video generation complete.")

if __name__ == "__main__":
    output_dir = os.path.dirname(os.path.abspath(__file__))
    video_path = os.path.join(output_dir, "synthetic_test.mp4")
    generate_video(video_path)
