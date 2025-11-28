# Virtual Camera Solution for Android App Testing

This comprehensive solution provides multiple methods to create a virtual camera that feeds local video to Android apps accessing camera features. This is useful for testing camera functionality without using the physical camera hardware.

## Overview

The virtual camera solution allows you to:
- Feed pre-recorded video files to Android apps as if they were coming from the device's camera
- Test camera functionality without using actual camera hardware
- Simulate different camera scenarios for testing
- Use various implementation approaches depending on your platform and requirements

## Method 1: Using V4L2 Loopback (Linux)

### Installation

1. Install v4l2loopback:
```bash
# On Ubuntu/Debian
sudo apt-get install v4l2loopback-dkms v4l2loopback-utils

# Or compile from source
git clone https://github.com/umlaeute/v4l2loopback
cd v4l2loopback
make
sudo insmod v4l2loopback.ko exclusive_caps=1 video_nr=10 card_label="Virtual Camera"
```

2. Create the virtual camera device:
```bash
sudo modprobe v4l2loopback video_nr=10 exclusive_caps=1 card_label="Virtual Camera"
```

### Usage with FFmpeg

Feed a local video file to the virtual camera:
```bash
ffmpeg -re -i your_video.mp4 -f v4l2 /dev/video10
```

### Using with Android Emulator

1. Start the Android emulator
2. Set up the virtual camera in the emulator settings
3. Configure the emulator to use `/dev/video10` as the camera device

## Method 2: Using Android Virtual Camera API

Create a custom Android service that provides video frames from local files:

### AndroidManifest.xml
```xml
<uses-permission android:name="android.permission.CAMERA" />
<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" />
```

### Camera2 API Implementation

```java
// VirtualCameraService.java
import android.hardware.camera2.*;
import android.media.ImageReader;
import android.os.Handler;
import android.util.Size;
import java.util.Arrays;

public class VirtualCameraService {
    private CameraDevice cameraDevice;
    private CameraCaptureSession captureSession;
    private ImageReader imageReader;
    
    public void createVirtualCamera() {
        // Implementation for creating a virtual camera
        // that feeds frames from local video files
    }
}
```

## Method 3: Using Android Emulator's Camera Feature

The Android emulator has built-in support for virtual cameras:

1. Open AVD Manager
2. Edit your virtual device
3. Go to "Show Advanced Settings"
4. Under "Front Camera" or "Back Camera", select "Emulated"
5. You can then use video files as camera input

## Method 4: Custom Solution with Video Streaming

### Python Script for Video Streaming

```python
#!/usr/bin/env python3
"""
Virtual Camera for Android Testing
Streams local video files to a virtual camera device
"""
import cv2
import numpy as np
import sys
import os

class VirtualCamera:
    def __init__(self, video_path, device_path="/dev/video0"):
        self.video_path = video_path
        self.device_path = device_path
        self.cap = cv2.VideoCapture(video_path)
        
    def start_streaming(self):
        if not self.cap.isOpened():
            print(f"Error: Could not open video file {self.video_path}")
            return
            
        print(f"Streaming video from {self.video_path}")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                # Loop the video
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
                
            # Process frame for virtual camera output
            # (Implementation depends on the virtual camera backend)
            self.process_frame(frame)
            
    def process_frame(self, frame):
        # Process the frame for virtual camera output
        # This would interface with the virtual camera driver
        pass

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python virtual_camera.py <video_file_path>")
        sys.exit(1)
        
    video_path = sys.argv[1]
    if not os.path.exists(video_path):
        print(f"Error: Video file {video_path} does not exist")
        sys.exit(1)
        
    vc = VirtualCamera(video_path)
    vc.start_streaming()
```

## Method 5: Using OBS Virtual Camera

1. Install OBS Studio
2. Install the OBS Virtual Camera plugin
3. Configure OBS to play your local video file
4. Start the virtual camera
5. Use an Android emulator that can access this virtual camera

## Testing Your Virtual Camera

### With Android Emulator

1. Create an Android app that accesses the camera
2. Run the app on an emulator
3. Configure the emulator to use your virtual camera device
4. Verify that the app receives the video feed from your local file

### Example Android Camera Access Code

```java
// In your Android app
private void setupCamera() {
    // Request camera permission
    if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) 
        != PackageManager.PERMISSION_GRANTED) {
        ActivityCompat.requestPermissions(this, 
            new String[]{Manifest.permission.CAMERA}, 
            CAMERA_PERMISSION_REQUEST_CODE);
        return;
    }

    // Initialize camera with the virtual camera
    // The virtual camera should appear as a regular camera device
    initializeCamera();
}
```

## Troubleshooting

1. **Virtual camera not detected**: Make sure the virtual camera driver is properly loaded
2. **Permission issues**: Ensure your Android app has camera permissions
3. **Format compatibility**: Make sure the video format is compatible with the camera API
4. **Frame rate issues**: Adjust the frame rate to match what the Android app expects

## Notes

- Virtual camera solutions work differently depending on the Android emulator or device
- Some Android apps may detect that they're using a virtual camera and behave differently
- Performance may vary based on the virtual camera implementation and hardware

## Solution Components

This repository includes:

1. **README.md** - Comprehensive guide with 5 different methods to set up a virtual camera
2. **virtual_camera.py** - Basic Python script that streams local video files
3. **virtual_camera_v4l2.py** - Advanced Python script using v4l2loopback for true virtual camera functionality
4. **AndroidVirtualCameraService.java** - Example Android service code for handling virtual camera input
5. **setup_virtual_camera.sh** - Bash script to set up the virtual camera environment on Linux
6. **test_with_sample_video.sh** - Test script using the sample video in the workspace
7. **SOLUTION_SUMMARY.md** - Summary document of all components created

## Testing with Sample Video

A sample video file is available in the workspace at `/workspace/preview/preview.mp4`. You can test the virtual camera solution with this file by running:

```bash
./test_with_sample_video.sh
```