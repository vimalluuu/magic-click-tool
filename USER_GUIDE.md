# Magic Click Tool - User Guide

## Overview

The Magic Click Tool creates delightful surprise moments for customers by automatically capturing their best photo at one location and displaying it when they're recognized at another location.

## System Components

### 1. Camera A (Capture Station)
- **Location**: Photo-friendly background area
- **Function**: Automatically detects faces and captures multiple frames
- **Process**: Selects the best quality photo and stores it temporarily

### 2. Camera B (Recognition Station)
- **Location**: Exit point, stage, or surprise zone
- **Function**: Recognizes customers and triggers photo display
- **Process**: Matches faces against captured photos in real-time

### 3. Display Screen
- **Location**: Visible to customers at recognition station
- **Function**: Shows captured photos with animations and messages
- **Features**: Customizable themes and surprise messages

### 4. Control Panel
- **Location**: Staff area (computer/tablet)
- **Function**: System management and monitoring
- **Access**: http://localhost:8000/control

## Getting Started

### 1. System Startup
```bash
# Start the Magic Click Tool
python start_magic_click.py

# Or manually start the server
cd src
python main.py
```

### 2. Access Control Panel
1. Open web browser
2. Navigate to: http://localhost:8000/control
3. You'll see the control panel dashboard

### 3. Start a Session
1. Click "Start Session" button
2. System will initialize cameras
3. Monitor camera previews for proper positioning
4. Session statistics will begin tracking

## Control Panel Guide

### Session Control
- **Start Session**: Begin capturing and recognition
- **Stop Session**: End current session (keeps data)
- **Reset Session**: Clear current session data
- **Clear All Data**: Remove all captured photos

### Camera Previews
- **Camera A Preview**: Shows capture camera feed with face detection boxes
- **Camera B Preview**: Shows recognition camera feed
- **Status Indicators**: Green = online, Red = offline

### Display Control
- **Theme Selection**: Choose display appearance (Default, Party, Elegant, Fun)
- **Display Duration**: How long photos are shown (1-30 seconds)
- **Test Display**: Trigger a test photo display
- **Show Fallback**: Display brand content

### Photo Gallery
- **View Captured Photos**: Browse all session photos
- **Quality Filter**: Filter by photo quality rating
- **Photo Details**: Click photos to see details and trigger manual display
- **Download**: Save individual photos or all photos

### System Settings
- **Recognition Threshold**: Adjust face matching sensitivity
- **Min Quality Score**: Set minimum photo quality to save
- **Capture Settings**: Frames per person and capture interval

## Operating the System

### 1. Daily Setup
1. **Power on all equipment**
   - Cameras, display screen, computer
2. **Start the Magic Click Tool**
   - Run startup script
   - Check control panel loads correctly
3. **Test cameras**
   - Verify both camera previews show video
   - Check face detection is working (green boxes around faces)
4. **Test display**
   - Use "Test Display" button
   - Verify display screen shows content correctly
5. **Start session**
   - Click "Start Session"
   - Monitor system status indicators

### 2. During Operation
1. **Monitor the control panel**
   - Check session statistics
   - Watch for any error messages
   - Ensure cameras stay online
2. **Customer flow**
   - Customers pass Camera A (capture area)
   - System automatically captures their best photo
   - Later, when they pass Camera B, their photo displays
3. **Manual intervention**
   - Use photo gallery to manually trigger displays
   - Adjust settings if needed
   - Reset session if problems occur

### 3. End of Day
1. **Stop the session**
   - Click "Stop Session"
   - Download photos if needed
2. **Clear data** (optional)
   - Use "Clear All Data" for privacy
3. **Shutdown system**
   - Close application
   - Power off equipment

## Best Practices

### Camera Positioning

#### Camera A (Capture)
- **Height**: Eye level or slightly above
- **Distance**: 3-6 feet from subjects
- **Angle**: Straight on, avoid extreme angles
- **Background**: Attractive, branded, well-lit
- **Lighting**: Even, avoid harsh shadows or backlighting

#### Camera B (Recognition)
- **Height**: Eye level
- **Distance**: 4-8 feet from walking path
- **Angle**: Perpendicular to customer flow
- **Coverage**: Wide enough to catch all customers
- **Lighting**: Consistent, avoid shadows

### Display Positioning
- **Visibility**: Clearly visible to customers
- **Height**: Eye level when standing
- **Distance**: 6-12 feet from recognition point
- **Angle**: Slight downward tilt for better viewing
- **Lighting**: Avoid glare and reflections

### Lighting Conditions
- **Even lighting**: Avoid harsh shadows
- **Sufficient brightness**: But not overexposed
- **Consistent**: Similar lighting at both camera positions
- **Avoid backlighting**: Don't position cameras facing bright lights

## Troubleshooting

### Common Issues

#### No Photos Being Captured
1. Check Camera A preview shows faces with green boxes
2. Verify session is started
3. Check minimum quality score setting
4. Ensure good lighting conditions

#### No Recognition/Display
1. Check Camera B preview shows faces with red boxes
2. Verify photos were captured first
3. Check recognition threshold setting
4. Ensure same people are being recognized

#### Poor Photo Quality
1. Improve lighting conditions
2. Adjust camera positioning
3. Lower minimum quality score
4. Check camera focus and cleanliness

#### Display Not Working
1. Check display screen connection
2. Test with "Test Display" button
3. Verify display URL: http://localhost:8000/display
4. Check browser compatibility

### System Performance

#### Slow Recognition
- Lower camera resolution
- Reduce number of capture frames
- Use "hog" face detection model
- Close unnecessary applications

#### High CPU Usage
- Reduce camera frame rate
- Lower face detection quality
- Limit maximum faces per frame
- Consider hardware upgrade

## Advanced Features

### Custom Themes
1. Access display interface: http://localhost:8000/display
2. Press Ctrl+Shift+T to show theme selector
3. Choose from available themes
4. Themes can be changed from control panel

### Manual Photo Triggers
1. Open photo gallery in control panel
2. Click on any captured photo
3. Click "Trigger Display" in photo modal
4. Photo will display immediately

### Settings Optimization
- **High Traffic**: Increase capture frames, lower quality threshold
- **High Quality**: Increase quality threshold, better lighting
- **Fast Recognition**: Lower recognition threshold, optimize cameras
- **Privacy Mode**: Enable automatic data clearing

### Multiple Camera Support
The system supports multiple Camera A units feeding into multiple Camera B stations (future enhancement).

## Maintenance

### Daily
- Check system status indicators
- Monitor photo quality
- Clear session data if needed

### Weekly
- Download and backup photos
- Check log files for errors
- Clean camera lenses

### Monthly
- Update system software
- Review and optimize settings
- Check hardware connections

## Privacy and Data

### Data Handling
- Photos are stored temporarily per session
- No personal information is collected
- Face embeddings are anonymous
- Data can be cleared at any time

### Privacy Compliance
- Session-based storage
- No permanent face recognition database
- Automatic data expiration options
- Manual data clearing controls

## Support and Maintenance

### Log Files
- Application logs: `logs/magic_click.log`
- Check for error messages and warnings
- Monitor system performance metrics

### Backup and Recovery
- Configuration files: `config/`
- Photo storage: `data/photos/`
- Database: `data/magic_click.db`

### Updates
- Check for software updates regularly
- Test updates in non-production environment
- Backup configuration before updates

For technical support, refer to the Installation Guide and check log files for specific error messages.
