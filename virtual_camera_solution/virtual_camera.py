#!/usr/bin/env python3
"""
Virtual Camera for Android Testing
Streams local video files to a virtual camera device
"""
import cv2
import numpy as np
import sys
import os
import time

class VirtualCamera:
    def __init__(self, video_path, fps=30):
        self.video_path = video_path
        self.fps = fps
        self.cap = cv2.VideoCapture(video_path)
        
        # Get video properties
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fps_video = self.cap.get(cv2.CAP_PROP_FPS)
        
        if self.fps_video <= 0:
            self.fps_video = fps
        
        print(f"Video properties: {self.width}x{self.height}, {self.fps_video}fps")
        
    def start_streaming(self):
        if not self.cap.isOpened():
            print(f"Error: Could not open video file {self.video_path}")
            return
            
        print(f"Streaming video from {self.video_path}")
        print("Press 'q' to quit")
        
        frame_time = 1.0 / self.fps
        prev_frame_time = 0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                # Loop the video
                print("Restarting video from beginning...")
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
                
            # Calculate time to maintain desired FPS
            current_time = time.time()
            if (current_time - prev_frame_time) >= frame_time:
                # Display the frame (in a real implementation, this would go to virtual camera)
                cv2.imshow('Virtual Camera Feed', frame)
                
                # Check for quit command
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                    
                prev_frame_time = current_time
            
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()

def main():
    if len(sys.argv) < 2:
        print("Usage: python virtual_camera.py <video_file_path> [fps]")
        print("Example: python virtual_camera.py /path/to/video.mp4 30")
        sys.exit(1)
        
    video_path = sys.argv[1]
    fps = 30
    
    if len(sys.argv) > 2:
        try:
            fps = int(sys.argv[2])
        except ValueError:
            print("FPS must be an integer")
            sys.exit(1)
    
    if not os.path.exists(video_path):
        print(f"Error: Video file {video_path} does not exist")
        sys.exit(1)
        
    vc = VirtualCamera(video_path, fps)
    vc.start_streaming()

if __name__ == "__main__":
    main()