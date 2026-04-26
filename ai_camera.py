import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import cv2
from PIL import Image, ImageTk
import numpy as np
import os

class AICamera(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.cap = None
        self.is_running = False
        self.ai_mode = False
        self.bg_image = None
        
        # Load Face Detector (Pre-trained AI Model)
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        self.setup_ui()
        
    def setup_ui(self):
        # Controls
        controls = ttk.Frame(self, padding=5)
        controls.pack(fill=tk.X)
        
        self.btn_start = ttk.Button(controls, text="Start Camera", command=self.toggle_camera)
        self.btn_start.pack(side=tk.LEFT, padx=5)
        
        self.chk_ai = ttk.Checkbutton(controls, text="AI Background Removal", command=self.toggle_ai_mode)
        self.chk_ai.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(controls, text="Load Background", command=self.load_background).pack(side=tk.LEFT, padx=5)
        
        self.status_lbl = ttk.Label(controls, text="Camera Off", foreground="gray")
        self.status_lbl.pack(side=tk.RIGHT, padx=10)
        
        # Video Display
        self.video_frame = ttk.Frame(self)
        self.video_frame.pack(fill=tk.BOTH, expand=True)
        
        self.lbl_video = ttk.Label(self.video_frame)
        self.lbl_video.pack(expand=True)
        
    def toggle_camera(self):
        if self.is_running:
            self.stop_camera()
        else:
            self.start_camera()
            
    def start_camera(self):
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Error", "Could not open webcam.")
                return
                
            self.is_running = True
            self.btn_start.config(text="Stop Camera")
            self.status_lbl.config(text="Camera On", foreground="green")
            self.update_frame()
        except Exception as e:
            messagebox.showerror("Error", f"Camera error: {e}")
            
    def stop_camera(self):
        self.is_running = False
        if self.cap:
            self.cap.release()
        self.btn_start.config(text="Start Camera")
        self.status_lbl.config(text="Camera Off", foreground="gray")
        self.lbl_video.config(image='')
        
    def toggle_ai_mode(self):
        self.ai_mode = not self.ai_mode
        if self.ai_mode and self.bg_image is None:
            # Default BG
            self.bg_image = np.zeros((480, 640, 3), dtype=np.uint8)
            self.bg_image[:] = [50, 50, 50] # Dark Gray
                
    def load_background(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.jpeg")])
        if path:
            img = cv2.imread(path)
            if img is not None:
                self.bg_image = cv2.resize(img, (640, 480))
            else:
                messagebox.showerror("Error", "Could not load image.")

    def update_frame(self):
        if not self.is_running: return
        
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.resize(frame, (640, 480))
            
            if self.ai_mode:
                # 1. Detect Face (The "AI" Part)
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
                
                if len(faces) > 0:
                    # Use the largest face
                    (x, y, w, h) = max(faces, key=lambda f: f[2] * f[3])
                    
                    # Expand rect slightly to include body (heuristic)
                    x = max(0, x - 50)
                    y = max(0, y - 50)
                    w = min(640 - x, w + 100)
                    h = min(480 - y, h + 300) # Assume body is below face
                    rect = (x, y, w, h)
                    
                    # 2. Video Segmentation (GrabCut / Max Flow)
                    # Optimization: Downscale for speed
                    scale = 0.25
                    small_frame = cv2.resize(frame, (0,0), fx=scale, fy=scale)
                    small_rect = tuple([int(v * scale) for v in rect])
                    
                    mask = np.zeros(small_frame.shape[:2], np.uint8)
                    bgdModel = np.zeros((1,65), np.float64)
                    fgdModel = np.zeros((1,65), np.float64)
                    
                    try:
                        # GrabCut initializes with Rect (Source/Sink seeds)
                        cv2.grabCut(small_frame, mask, small_rect, bgdModel, fgdModel, 1, cv2.GC_INIT_WITH_RECT)
                        
                        # Process mask
                        mask2 = np.where((mask==2)|(mask==0), 0, 1).astype('uint8')
                        
                        # Upscale mask
                        mask2 = cv2.resize(mask2, (640, 480), interpolation=cv2.INTER_NEAREST)
                        
                        # Apply to frame
                        if self.bg_image is None:
                             self.bg_image = np.zeros_like(frame)
                        
                        bg_resized = cv2.resize(self.bg_image, (640, 480))
                        
                        # Blend
                        fg = frame * mask2[:, :, np.newaxis]
                        bg = bg_resized * (1 - mask2[:, :, np.newaxis])
                        frame = fg + bg
                        
                        # Draw detection box for visualization
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        
                    except Exception as e:
                        print(f"GrabCut error: {e}")
                
            # Convert to Tkinter
            cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2image)
            imgtk = ImageTk.PhotoImage(image=img)
            self.lbl_video.imgtk = imgtk
            self.lbl_video.configure(image=imgtk)
        
        self.after(10, self.update_frame)
