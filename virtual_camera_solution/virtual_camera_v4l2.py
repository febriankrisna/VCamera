#!/usr/bin/env python3
"""
Virtual Camera for Android Testing with V4L2 support
Streams local video files to a virtual camera device using v4l2loopback
"""
import cv2
import numpy as np
import sys
import os
import time
import threading
import queue

try:
    import v4l2capture
    V4L2_AVAILABLE = True
except ImportError:
    print("v4l2capture not available. Install with: pip install v4l2capture")
    V4L2_AVAILABLE = False

class VirtualCamera:
    def __init__(self, video_path, device_path="/dev/video10", fps=30):
        self.video_path = video_path
        self.device_path = device_path
        self.fps = fps
        self.cap = cv2.VideoCapture(video_path)
        self.is_streaming = False
        
        # Get video properties
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fps_video = self.cap.get(cv2.CAP_PROP_FPS)
        
        if self.fps_video <= 0:
            self.fps_video = fps
            
        # Adjust to common camera resolutions if needed
        if self.width > 1920:
            self.width = 1920
        if self.height > 1080:
            self.height = 1080
            
        print(f"Video properties: {self.width}x{self.height}, {self.fps_video}fps")
        
        # Initialize virtual camera device if available
        self.video_device = None
        if V4L2_AVAILABLE:
            try:
                # Create v4l2 device
                video_device = v4l2capture.Video_device(device_path)
                size_x, size_y = video_device.set_format(self.width, self.height)
                print(f"Virtual camera device set to: {size_x}x{size_y}")
                video_device.create_buffers(1)
                self.video_device = video_device
            except Exception as e:
                print(f"Could not initialize v4l2 device: {e}")
                print("Make sure v4l2loopback is loaded: sudo modprobe v4l2loopback video_nr=10")
    
    def start_streaming(self):
        if not self.cap.isOpened():
            print(f"Error: Could not open video file {self.video_path}")
            return
            
        print(f"Streaming video from {self.video_path} to virtual camera {self.device_path}")
        print("Press 'q' to quit")
        
        # Start the video device if available
        if self.video_device:
            self.video_device.queue_all_buffers()
            self.video_device.start()
        
        frame_time = 1.0 / self.fps
        prev_frame_time = 0
        self.is_streaming = True
        
        # Create a window to show what's being streamed
        cv2.namedWindow('Virtual Camera Feed', cv2.WINDOW_AUTOSIZE)
        
        while self.is_streaming:
            ret, frame = self.cap.read()
            if not ret:
                # Loop the video
                print("Restarting video from beginning...")
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
                
            # Resize frame if needed to match target dimensions
            if frame.shape[1] != self.width or frame.shape[0] != self.height:
                frame = cv2.resize(frame, (self.width, self.height))
                
            # Calculate time to maintain desired FPS
            current_time = time.time()
            if (current_time - prev_frame_time) >= frame_time:
                # Display the frame
                cv2.imshow('Virtual Camera Feed', frame)
                
                # Send to virtual camera device if available
                if self.video_device:
                    # Convert OpenCV BGR to RGB and then to YUV for v4l2
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    try:
                        # Write frame to v4l2 device
                        self.video_device.write(rgb_frame.tobytes())
                    except Exception as e:
                        print(f"Error writing to v4l2 device: {e}")
                
                # Check for quit command
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                    
                prev_frame_time = current_time
            
        # Cleanup
        self.cleanup()
    
    def cleanup(self):
        self.is_streaming = False
        if self.video_device:
            try:
                self.video_device.stop()
            except:
                pass
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()

def setup_v4l2_device():
    """Helper function to set up v4l2loopback device"""
    print("Setting up v4l2loopback device...")
    print("Run this command to load the module:")
    print("sudo modprobe v4l2loopback video_nr=10 exclusive_caps=1 card_label='Virtual Camera'")
    print("\nTo install v4l2loopback:")
    print("Ubuntu/Debian: sudo apt-get install v4l2loopback-dkms v4l2loopback-utils")
    print("Or compile from: https://github.com/umlaeute/v4l2loopback")

def main():
    if len(sys.argv) < 2:
        print("Usage: python virtual_camera_v4l2.py <video_file_path> [device_path] [fps]")
        print("Example: python virtual_camera_v4l2.py /path/to/video.mp4 /dev/video10 30")
        print("\nMake sure v4l2loopback is loaded before running this script:")
        setup_v4l2_device()
        sys.exit(1)
        
    video_path = sys.argv[1]
    device_path = "/dev/video10"  # Default v4l2 device
    fps = 30
    
    if len(sys.argv) > 2:
        device_path = sys.argv[2]
        
    if len(sys.argv) > 3:
        try:
            fps = int(sys.argv[3])
        except ValueError:
            print("FPS must be an integer")
            sys.exit(1)
    
    if not os.path.exists(video_path):
        print(f"Error: Video file {video_path} does not exist")
        sys.exit(1)
        
    vc = VirtualCamera(video_path, device_path, fps)
    vc.start_streaming()

if __name__ == "__main__":
    main()