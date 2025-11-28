#!/bin/bash

# Test script to demonstrate virtual camera with sample video

echo "Testing Virtual Camera with Sample Video"
echo "========================================"

VIDEO_FILE="/workspace/preview/preview.mp4"

if [ ! -f "$VIDEO_FILE" ]; then
    echo "Error: Sample video file not found at $VIDEO_FILE"
    exit 1
fi

echo "Found video file: $VIDEO_FILE"
echo "Video info:"
ffprobe -v quiet -show_format -show_streams "$VIDEO_FILE" | grep -E "(width|height|avg_frame_rate|codec_name|duration)" | head -10

echo ""
echo "To test the virtual camera with this video:"
echo ""
echo "Method 1 - Direct FFmpeg (if v4l2loopback is set up):"
echo "  ffmpeg -re -i $VIDEO_FILE -f v4l2 /dev/video10"
echo ""
echo "Method 2 - Using Python script (basic):"
echo "  python3 virtual_camera.py $VIDEO_FILE"
echo ""
echo "Method 3 - Using Python script (with v4l2 support):"
echo "  python3 virtual_camera_v4l2.py $VIDEO_FILE"
echo ""
echo "Make sure to set up the virtual camera first using:"
echo "  sudo ./setup_virtual_camera.sh"
echo ""
echo "After setting up the virtual camera, you can verify it's working with:"
echo "  ffplay /dev/video10  # This should show the video feed"
echo ""
echo "For Android emulator testing:"
echo "1. Configure the emulator to use the virtual camera device"
echo "2. Run your Android app that accesses the camera"
echo "3. The app should receive the video feed from $VIDEO_FILE"