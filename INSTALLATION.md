# Magic Click Tool - Installation Guide

## System Requirements

### Hardware Requirements
- **CPU**: Intel i5 or AMD Ryzen 5 (minimum), Intel i7 or AMD Ryzen 7 (recommended)
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 10GB free space minimum
- **GPU**: Optional but recommended for better performance (NVIDIA GPU with CUDA support)
- **Cameras**: 2x USB cameras (1080p or higher recommended)
- **Display**: Large screen, TV, or projector for photo display

### Software Requirements
- **Operating System**: Windows 10/11, macOS 10.15+, or Ubuntu 18.04+
- **Python**: 3.8 or higher
- **Internet Connection**: Required for initial setup and dependency installation

## Installation Steps

### 1. Download and Extract
```bash
# Download the Magic Click Tool package
# Extract to your desired location
cd /path/to/magic-click-tool
```

### 2. Install Python Dependencies
```bash
# Install required packages
pip install -r requirements.txt

# For GPU acceleration (optional)
pip install opencv-python-headless
```

### 3. Install System Dependencies

#### Windows
```bash
# Install Microsoft Visual C++ Redistributable
# Download from: https://aka.ms/vs/17/release/vc_redist.x64.exe

# Install CMake (required for dlib)
# Download from: https://cmake.org/download/
```

#### macOS
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install cmake
brew install pkg-config
```

#### Ubuntu/Debian
```bash
# Update package list
sudo apt update

# Install system dependencies
sudo apt install -y python3-pip python3-dev
sudo apt install -y cmake build-essential
sudo apt install -y libopencv-dev python3-opencv
sudo apt install -y libboost-all-dev
```

### 4. Verify Installation
```bash
# Run the startup script to check everything
python start_magic_click.py
```

## Camera Setup

### 1. Connect Cameras
- Connect Camera A (capture camera) to USB port
- Connect Camera B (recognition camera) to another USB port
- Ensure cameras are recognized by the system

### 2. Test Cameras
```bash
# Test camera access
python -c "import cv2; print('Camera 0:', cv2.VideoCapture(0).isOpened()); print('Camera 1:', cv2.VideoCapture(1).isOpened())"
```

### 3. Configure Camera Settings
Edit `config/settings.py` or create `config/config.json`:
```json
{
  "camera": {
    "camera_a_id": 0,
    "camera_b_id": 1,
    "camera_a_width": 1280,
    "camera_a_height": 720
  }
}
```

## Display Setup

### 1. Connect Display
- Connect large screen, TV, or projector
- Set as extended display (not mirrored)
- Position for optimal viewing by customers

### 2. Configure Display
- Set display resolution to 1080p or higher
- Adjust brightness and contrast for optimal viewing
- Test display with: http://localhost:8000/display

## Network Configuration

### 1. Local Network Setup
```bash
# For local network access, update host setting
# Edit src/main.py or config/settings.py
host = "0.0.0.0"  # Allow external connections
port = 8000
```

### 2. Firewall Configuration
```bash
# Windows Firewall
# Allow Python through Windows Firewall on port 8000

# Linux UFW
sudo ufw allow 8000

# macOS
# System Preferences > Security & Privacy > Firewall > Options
# Allow incoming connections for Python
```

## Troubleshooting

### Common Issues

#### 1. Camera Not Detected
```bash
# Check camera permissions (Windows/macOS)
# Try different USB ports
# Update camera drivers
# Test with: python -c "import cv2; cv2.VideoCapture(0).read()"
```

#### 2. Face Recognition Not Working
```bash
# Install additional dependencies
pip install cmake
pip install dlib

# For Windows, you might need:
pip install dlib-binary
```

#### 3. Performance Issues
```bash
# Reduce camera resolution
# Lower face detection model quality
# Close unnecessary applications
# Consider GPU acceleration
```

#### 4. Web Interface Not Loading
```bash
# Check if server is running: http://localhost:8000
# Verify firewall settings
# Check console for error messages
```

### Log Files
- Application logs: `logs/magic_click.log`
- Error logs: Check console output
- Database: `data/magic_click.db`

### Getting Help
1. Check the logs for error messages
2. Verify all dependencies are installed
3. Test individual components with `test_system.py`
4. Ensure cameras and display are properly connected

## Performance Optimization

### 1. Hardware Optimization
- Use SSD storage for better I/O performance
- Ensure adequate RAM (16GB+ recommended)
- Use dedicated GPU for face recognition
- Use high-quality USB 3.0 cameras

### 2. Software Optimization
```python
# Edit config/settings.py
face_detection_model = "hog"  # Faster than "cnn"
capture_frames = 3  # Reduce from default 5
recognition_threshold = 0.6  # Adjust for accuracy vs speed
```

### 3. System Optimization
- Close unnecessary applications
- Disable Windows visual effects
- Set power plan to "High Performance"
- Ensure good lighting conditions

## Security Considerations

### 1. Data Privacy
- Photos are stored temporarily and session-based
- No personal information is collected
- Clear data regularly using the control panel

### 2. Network Security
- Use local network only for sensitive environments
- Consider VPN for remote access
- Regular security updates

### 3. Physical Security
- Secure camera positions
- Protect control panel access
- Regular system monitoring

## Maintenance

### 1. Regular Tasks
- Clear old session data weekly
- Check log files for errors
- Update dependencies monthly
- Backup configuration files

### 2. System Health
- Monitor CPU and memory usage
- Check camera functionality
- Verify display quality
- Test face recognition accuracy

### 3. Updates
```bash
# Update Python packages
pip install --upgrade -r requirements.txt

# Update system
# Follow OS-specific update procedures
```

## Support

For technical support:
1. Check this installation guide
2. Review the troubleshooting section
3. Check log files for specific errors
4. Test with the provided test scripts

Remember to test the complete system before deploying in a production environment!
