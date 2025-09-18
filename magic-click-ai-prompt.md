# Magic Click Tool - AI Development Prompt

## Project Brief
Build a complete **Magic Click Tool** system - an automated photo experience platform for amusement parks, malls, events, and parties that creates surprise moments by capturing candid photos at one location and displaying them when customers are recognized at another location.

## Core System Flow
1. **Camera A (Capture Station)**: Automatically detects faces, captures multiple frames, selects the best photo, and stores it with a face ID
2. **Database**: Temporarily stores photos with face embeddings for the current session
3. **Camera B (Recognition Station)**: Detects faces, matches against database, and displays the person's photo on a big screen
4. **Control Panel**: Allows event staff to manage the system

## Technical Architecture Requirements

### Backend System
- **Language**: Python with FastAPI or Flask
- **Face Recognition**: Use OpenCV + face_recognition library or dlib
- **Database**: SQLite for session-based storage
- **Image Processing**: OpenCV + PIL for photo quality assessment
- **Real-time Processing**: Multi-threading for camera feeds

### Frontend Components
1. **Display Interface**: Web-based fullscreen display for the big screen
2. **Control Panel**: Simple web interface for event staff
3. **Camera Feeds**: Real-time video processing interfaces

### Key Modules to Implement

#### 1. Camera A Module (Photo Capture)
```python
# Features needed:
- Face detection from video stream
- Multi-frame capture per person (3-5 frames)
- Photo quality scoring (sharpness, eyes open, smile detection)
- Best photo selection algorithm
- Face embedding generation and storage
- Duplicate person detection (avoid re-capturing same person)
```

#### 2. Database Module
```python
# Schema:
- photo_id (unique)
- face_embedding (numpy array)
- image_path
- capture_timestamp
- quality_score
# Functions: save_photo, find_match, clear_session
```

#### 3. Camera B Module (Recognition & Display)
```python
# Features needed:
- Real-time face detection
- Face embedding comparison
- Match threshold configuration
- Display trigger system
- Fallback content management
```

#### 4. Display System
```html
<!-- Web-based fullscreen display -->
- Photo display with animations
- "We spotted you!" messages
- Customizable themes/templates
- Fallback brand content
- Smooth transitions
```

#### 5. Control Panel
```html
<!-- Staff interface -->
- Start/Stop/Reset session buttons
- Live camera previews
- Captured photos gallery
- System status indicators
- Display theme selector
```

## Implementation Steps

### Phase 1: Core Infrastructure
1. Set up project structure with proper modules
2. Implement basic camera capture using OpenCV
3. Create SQLite database schema and basic operations
4. Build face detection and recognition pipeline

### Phase 2: Photo Capture System
1. Implement Camera A module with face detection
2. Add photo quality assessment algorithm
3. Create face embedding generation and storage
4. Add duplicate detection to avoid re-capturing

### Phase 3: Recognition System  
1. Implement Camera B module with real-time recognition
2. Add face matching with configurable thresholds
3. Create display trigger system
4. Implement fallback content display

### Phase 4: User Interfaces
1. Build web-based display interface with animations
2. Create control panel for event staff
3. Add customizable themes and templates
4. Implement session management features

### Phase 5: Integration & Testing
1. Connect all modules together
2. Add error handling and logging
3. Optimize performance for real-time processing
4. Create deployment package

## Specific Technical Requirements

### Photo Quality Assessment Criteria
- **Sharpness**: Use Laplacian variance
- **Eyes Open**: Eye aspect ratio detection
- **Smile Detection**: Facial landmark analysis
- **Lighting**: Histogram analysis for proper exposure
- **Face Size**: Minimum face size requirements

### Face Recognition Specifications
- **Library**: face_recognition (based on dlib)
- **Encoding**: 128-dimensional face embeddings
- **Matching Threshold**: 0.6 (configurable)
- **Performance**: <100ms recognition time
- **Accuracy**: >95% for good quality photos

### Display Requirements
- **Resolution**: Support 1080p+ displays
- **Animations**: CSS3/JavaScript transitions
- **Themes**: Customizable color schemes and layouts
- **Response Time**: <500ms from recognition to display

## File Structure
```
magic-click-tool/
├── src/
│   ├── camera_a.py          # Photo capture module
│   ├── camera_b.py          # Recognition module  
│   ├── database.py          # Database operations
│   ├── face_processor.py    # Face detection/recognition
│   ├── photo_quality.py     # Quality assessment
│   └── main.py             # Main application
├── web/
│   ├── display/            # Big screen display interface
│   ├── control/            # Staff control panel
│   └── static/             # CSS, JS, images
├── config/
│   └── settings.py         # Configuration
├── requirements.txt
└── README.md
```

## Success Criteria
- Real-time face detection and recognition (30fps)
- Accurate photo quality selection
- Smooth display animations (<500ms response)
- Session-based data management
- Easy-to-use control panel
- Stable operation for 8+ hour events

## Getting Started Instructions
1. Create the project structure
2. Install required dependencies (OpenCV, face_recognition, FastAPI, etc.)
3. Implement each module step by step
4. Test with webcam before deploying to actual cameras
5. Create simple web interfaces for display and control
6. Package for easy deployment

Build this system with clean, modular code that's easy to maintain and extend. Focus on real-time performance and user experience.
