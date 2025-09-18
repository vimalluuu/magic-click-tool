# Magic Click Tool 🎭📸

An automated photo experience system for amusement parks, malls, events and parties that creates delightful surprise moments for customers by capturing candid photos and displaying them with magical timing.

## ✨ How It Works

1. **Camera A (Capture Station)**: Automatically detects faces and captures the best candid photo without customer awareness
2. **Smart Database**: Temporarily stores photos with anonymous face embeddings for the current session
3. **Camera B (Recognition Station)**: Recognizes customers in real-time and displays their photo on a big screen
4. **Control Panel**: Comprehensive web interface for event staff to manage the entire system

## 🚀 Key Features

- **Real-time Face Detection & Recognition**: Advanced AI-powered face processing
- **Intelligent Photo Quality Assessment**: Automatically selects the best shot based on sharpness, lighting, smile detection, and more
- **Privacy-First Design**: Session-based temporary storage with no personal data collection
- **Customizable Display Themes**: Multiple beautiful themes (Default, Party, Elegant, Fun)
- **Professional Control Panel**: Web-based interface with live camera previews and system monitoring
- **Multi-Camera Support**: Scalable architecture supporting multiple capture and recognition stations
- **Real-time Statistics**: Live monitoring of captures, recognitions, and displays
- **Responsive Web Interface**: Works on desktop, tablet, and mobile devices

## 🎯 Perfect For

- **Amusement Parks**: Create magical moments on rides and attractions
- **Shopping Malls**: Engage customers with surprise photo experiences
- **Events & Parties**: Add interactive entertainment to any gathering
- **Trade Shows**: Attract visitors with innovative photo experiences
- **Retail Stores**: Enhance customer engagement and social sharing

## ⚡ Quick Start

1. **Install Python 3.8+** and ensure pip is available
2. **Clone or download** this repository
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Start the system**:
   ```bash
   python start_magic_click.py
   ```
5. **Access the control panel**: http://localhost:8000/control
6. **View the display interface**: http://localhost:8000/display

## 🖥️ System Requirements

### Minimum Requirements
- **OS**: Windows 10, macOS 10.15+, or Ubuntu 18.04+
- **CPU**: Intel i5 or AMD Ryzen 5
- **RAM**: 8GB
- **Storage**: 10GB free space
- **Cameras**: 2x USB cameras (720p minimum)
- **Display**: Any screen or projector
- **Python**: 3.8 or higher

### Recommended Setup
- **CPU**: Intel i7 or AMD Ryzen 7
- **RAM**: 16GB
- **GPU**: NVIDIA GPU with CUDA support
- **Cameras**: 2x 1080p USB 3.0 cameras
- **Display**: Large screen (32"+ TV or projector)
- **Network**: Gigabit Ethernet for multiple stations

## 📁 Project Structure

```
magic-click-tool/
├── 🚀 start_magic_click.py    # Easy startup script
├── 🧪 test_system.py          # System integration tests
├── 📋 requirements.txt        # Python dependencies
├── 📖 INSTALLATION.md         # Detailed setup guide
├── 📘 USER_GUIDE.md          # Complete user manual
├──
├── src/                       # 🧠 Core application modules
│   ├── main.py               # FastAPI server & coordination
│   ├── camera_a.py           # Photo capture & quality selection
│   ├── camera_b.py           # Face recognition & display triggers
│   ├── database.py           # SQLite data management
│   ├── face_processor.py     # AI face detection & encoding
│   └── photo_quality.py      # Intelligent quality assessment
├──
├── web/                       # 🌐 Web interfaces
│   ├── display/              # ✨ Big screen display interface
│   ├── control/              # 🎛️ Staff control panel
│   └── static/               # 🎨 CSS, JavaScript, images
├──
├── config/                    # ⚙️ Configuration management
│   └── settings.py           # Centralized settings
├──
└── data/                      # 💾 Session data storage
    ├── photos/               # Captured photos
    └── temp/                 # Temporary files
```

## 🎮 How to Use

### For Event Staff
1. **Start the system**: Run `python start_magic_click.py`
2. **Open control panel**: Navigate to http://localhost:8000/control
3. **Start a session**: Click "Start Session" button
4. **Monitor operation**: Watch camera previews and statistics
5. **Manage photos**: View gallery, trigger manual displays
6. **End session**: Stop and optionally clear data

### For Customers
1. **Walk past Camera A**: System automatically captures your best photo
2. **Continue to Camera B area**: System recognizes you in real-time
3. **Enjoy the surprise**: Your photo appears on the big screen with animations!
4. **Share the moment**: Take photos of the display to share on social media

## ⚙️ Configuration Options

The system is highly configurable through `config/settings.py`:

- **Camera Settings**: Resolution, frame rate, device IDs
- **Face Recognition**: Accuracy thresholds, detection models
- **Photo Quality**: Assessment criteria and weights
- **Display Options**: Themes, animations, timing
- **System Behavior**: Performance, privacy, logging

## 🔒 Privacy & Security

- **No Personal Data**: Only anonymous face embeddings stored
- **Session-Based**: All data automatically expires
- **Manual Control**: Staff can clear data anytime
- **Local Processing**: No cloud services or external APIs
- **GDPR Compliant**: Privacy-by-design architecture

## 📚 Documentation

- **[INSTALLATION.md](INSTALLATION.md)**: Complete setup instructions
- **[USER_GUIDE.md](USER_GUIDE.md)**: Detailed operation manual
- **API Documentation**: http://localhost:8000/docs (when running)

## 🛠️ Development & Testing

```bash
# Run system tests
python test_system.py

# Start development server
cd src && python main.py

# Access development tools
# Control Panel: http://localhost:8000/control
# Display Interface: http://localhost:8000/display
# API Docs: http://localhost:8000/docs
```

## 🤝 Support & Troubleshooting

1. **Check the logs**: `logs/magic_click.log`
2. **Run diagnostics**: `python test_system.py`
3. **Review documentation**: Installation and User guides
4. **Verify hardware**: Cameras and display connections

## 🎉 Success Stories

Perfect for creating memorable experiences that customers love to share:
- **Theme Parks**: "Caught you having fun!" moments
- **Retail**: Surprise shoppers with their perfect candid shots
- **Events**: Interactive entertainment that gets people talking
- **Marketing**: Engaging brand experiences that drive social sharing

---

**Ready to create magical moments?** Start with `python start_magic_click.py` and watch the smiles appear! ✨
