#!/bin/bash

# Setup script for virtual camera to feed local video to Android apps

echo "Virtual Camera Setup Script"
echo "==========================="

# Check if running on Linux (v4l2loopback only works on Linux)
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "Error: This setup is for Linux systems only"
    echo "For other systems, consider using OBS Virtual Camera or Android emulator features"
    exit 1
fi

# Check if v4l2loopback is installed
if ! command -v modprobe &> /dev/null || ! lsmod | grep -q v4l2loopback; then
    echo "Installing v4l2loopback..."
    
    # Check if running with sudo
    if [[ $EUID -eq 0 ]]; then
        # Install v4l2loopback
        if command -v apt-get &> /dev/null; then
            apt-get update
            apt-get install -y v4l2loopback-dkms v4l2loopback-utils
        elif command -v yum &> /dev/null; then
            yum install -y v4l2loopback-dkms
        else
            echo "Please install v4l2loopback manually for your distribution"
            echo "For Ubuntu/Debian: sudo apt-get install v4l2loopback-dkms v4l2loopback-utils"
            exit 1
        fi
    else
        echo "Please run this script with sudo to install v4l2loopback:"
        echo "sudo $0"
        exit 1
    fi
fi

# Load v4l2loopback module with proper parameters
echo "Loading v4l2loopback module..."
modprobe v4l2loopback video_nr=10 exclusive_caps=1 card_label="Virtual Camera"

# Verify the device was created
if [ -e /dev/video10 ]; then
    echo "Virtual camera device created successfully at /dev/video10"
else
    echo "Error: Virtual camera device was not created"
    exit 1
fi

# Check if ffmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo "Installing ffmpeg..."
    if command -v apt-get &> /dev/null; then
        apt-get install -y ffmpeg
    elif command -v yum &> /dev/null; then
        yum install -y ffmpeg
    else
        echo "Please install ffmpeg manually"
        exit 1
    fi
fi

echo ""
echo "Setup complete! You can now:"
echo "1. Run the virtual camera script: python virtual_camera_v4l2.py <video_file>"
echo "2. Or use ffmpeg directly: ffmpeg -re -i <video_file> -f v4l2 /dev/video10"
echo "3. Configure your Android emulator to use the virtual camera device"
echo ""
echo "To test the virtual camera, you can use:"
echo "  - v4l2-ctl --list-devices  # List video devices"
echo "  - ffplay /dev/video10      # Play the virtual camera feed"
echo ""

# Show available video devices
echo "Available video devices:"
if command -v v4l2-ctl &> /dev/null; then
    v4l2-ctl --list-devices
else
    ls -la /dev/video*
fi