# How to Run Magic Click Tool Manually

## Quick Start (Recommended)

### 1. Automatic Startup
```bash
# Navigate to the project directory
cd /path/to/magic-click-tool

# Run the automatic startup script
python start_magic_click.py
```

The startup script will:
- Check Python version and dependencies
- Set up directories
- Test cameras (optional)
- Run basic system tests
- Start the server automatically

## Manual Step-by-Step Setup

### 1. Prerequisites
- **Python 3.8+** installed
- **pip** package manager
- **Git** (for cloning repository)

### 2. Install Dependencies
```bash
# Install core dependencies
pip install fastapi uvicorn numpy pillow loguru pydantic pydantic-settings

# Install computer vision (required)
pip install opencv-python

# Optional: Install face_recognition for better accuracy
# Note: Requires CMake and Visual Studio Build Tools on Windows
pip install face-recognition

# Or install all at once
pip install -r requirements.txt
```

### 3. Directory Structure Setup
```bash
# Create necessary directories
mkdir -p data/photos data/temp logs config
```

### 4. Start the Server

#### Option A: From Root Directory
```bash
# Start from project root
cd src
python main.py
```

#### Option B: Using Uvicorn Directly
```bash
# From project root
cd src
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### Option C: Production Mode
```bash
# From project root
cd src
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 1
```

### 5. Access the System
Once the server starts, you'll see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

Open your browser and navigate to:
- **Main Page**: http://localhost:8000
- **Control Panel**: http://localhost:8000/control
- **Display Interface**: http://localhost:8000/display
- **API Documentation**: http://localhost:8000/docs

## System Testing

### 1. Run Integration Tests
```bash
# Test all system components
python test_system.py
```

### 2. Test Individual Components
```bash
# Test database
python -c "from src.database import db; db.init_database(); print('Database OK')"

# Test face processor
python -c "from src.face_processor import face_processor; print('Face processor OK')"

# Test photo quality
python -c "from src.photo_quality import quality_assessor; print('Photo quality OK')"
```

## Configuration

### 1. Basic Configuration
Edit `config/settings.py` or create `config/config.json`:

```json
{
  "camera": {
    "camera_a_id": 0,
    "camera_b_id": 1,
    "camera_a_width": 1280,
    "camera_a_height": 720,
    "camera_b_width": 1280,
    "camera_b_height": 720
  },
  "face_recognition": {
    "model": "hog",
    "tolerance": 0.6,
    "min_face_size": 50
  },
  "capture": {
    "frames_per_person": 5,
    "min_quality_score": 0.4,
    "capture_interval": 2.0
  },
  "display": {
    "display_duration": 10,
    "theme": "default",
    "show_animations": true
  }
}
```

### 2. Environment Variables
```bash
# Set environment variables (optional)
export MAGIC_CLICK_HOST=0.0.0.0
export MAGIC_CLICK_PORT=8000
export MAGIC_CLICK_DEBUG=false
```

## Camera Setup

### 1. Connect Cameras
- Connect Camera A (capture) to USB port
- Connect Camera B (recognition) to another USB port

### 2. Test Camera Access
```bash
# Test camera availability
python -c "import cv2; print('Camera 0:', cv2.VideoCapture(0).isOpened()); print('Camera 1:', cv2.VideoCapture(1).isOpened())"
```

### 3. Camera Configuration
- **Camera A**: Position for photo capture (good background, lighting)
- **Camera B**: Position for recognition (customer walking path)

## Operating the System

### 1. Start a Session
1. Open Control Panel: http://localhost:8000/control
2. Click "Start Session"
3. Monitor camera previews
4. System is ready for customers

### 2. Monitor Operation
- Watch session statistics
- Check photo gallery
- Monitor system logs

### 3. Display Interface
1. Open Display Interface: http://localhost:8000/display
2. Connect to large screen/projector
3. Photos will appear automatically when customers are recognized

## Troubleshooting

### Common Issues

#### 1. Server Won't Start
```bash
# Check if port is in use
netstat -an | grep 8000

# Use different port
cd src
uvicorn main:app --port 8001
```

#### 2. Cameras Not Working
```bash
# Check camera permissions
# Try different camera IDs (0, 1, 2, etc.)
# Update camera drivers
# Check USB connections
```

#### 3. Face Recognition Issues
```bash
# Install face_recognition library
pip install cmake
pip install dlib
pip install face-recognition

# Or use OpenCV fallback (automatic)
```

#### 4. Web Interface Not Loading
```bash
# Check server is running
curl http://localhost:8000

# Check firewall settings
# Try different browser
# Clear browser cache
```

### Log Files
- **Application logs**: `logs/magic_click.log`
- **Console output**: Check terminal where server is running
- **Database**: `data/magic_click.db`

## Performance Optimization

### 1. Hardware
- Use SSD storage
- 16GB+ RAM recommended
- Dedicated GPU for face recognition
- High-quality USB 3.0 cameras

### 2. Software Settings
```python
# In config/settings.py
face_detection_model = "hog"  # Faster than "cnn"
capture_frames = 3  # Reduce from default 5
recognition_threshold = 0.6  # Adjust for speed vs accuracy
```

### 3. System
- Close unnecessary applications
- Set high performance power plan
- Ensure good lighting conditions
- Use wired network connection

## Security

### 1. Network Security
```bash
# For local network only
uvicorn main:app --host 127.0.0.1 --port 8000

# For network access (be careful)
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 2. Data Privacy
- Photos are stored temporarily
- Clear session data regularly
- No personal information collected
- Face embeddings are anonymous

## Stopping the System

### 1. Graceful Shutdown
- Press `Ctrl+C` in terminal
- Or close terminal window

### 2. Force Stop
```bash
# Find process
ps aux | grep python

# Kill process
kill -9 <process_id>
```

## Advanced Usage

### 1. Multiple Instances
```bash
# Run multiple instances on different ports
cd src
uvicorn main:app --port 8001 &
uvicorn main:app --port 8002 &
```

### 2. Reverse Proxy (Nginx)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 3. Process Management (PM2)
```bash
# Install PM2
npm install -g pm2

# Start with PM2
pm2 start "python main.py" --name magic-click

# Monitor
pm2 status
pm2 logs magic-click
```

## Support

For issues:
1. Check this manual
2. Review log files
3. Run test scripts
4. Check GitHub repository for updates

The Magic Click Tool is now ready to create magical moments! 🎭✨
