#!/usr/bin/env python3
"""
Magic Click Tool Startup Script
Handles system initialization and startup
"""

import os
import sys
import subprocess
import time
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True


def check_dependencies():
    """Check if required dependencies are installed"""
    print("\n📦 Checking dependencies...")
    
    required_packages = [
        ('fastapi', 'fastapi'),
        ('uvicorn', 'uvicorn'),
        ('opencv-python', 'cv2'),
        ('numpy', 'numpy'),
        ('pillow', 'PIL'),
        ('loguru', 'loguru'),
        ('pydantic', 'pydantic')
    ]
    
    missing_packages = []

    for package_name, import_name in required_packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            print(f"❌ {package_name} - MISSING")
            missing_packages.append(package_name)
    
    if missing_packages:
        print(f"\n⚠️ Missing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True


def setup_directories():
    """Create necessary directories"""
    print("\n📁 Setting up directories...")
    
    directories = [
        'data/photos',
        'data/temp',
        'logs',
        'config'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ {directory}")


def check_cameras():
    """Check if cameras are available (optional)"""
    print("\n📹 Checking cameras...")
    
    try:
        import cv2
        
        # Try to open default cameras
        for camera_id in [0, 1]:
            cap = cv2.VideoCapture(camera_id)
            if cap.isOpened():
                print(f"✅ Camera {camera_id} available")
                cap.release()
            else:
                print(f"⚠️ Camera {camera_id} not available")
        
        print("ℹ️ Note: Cameras are optional for testing. System will work without them.")
        
    except ImportError:
        print("⚠️ OpenCV not available for camera check")


def run_basic_tests():
    """Run basic system tests"""
    print("\n🧪 Running basic tests...")
    
    try:
        # Add src to path
        sys.path.insert(0, 'src')
        
        # Test database
        from database import db
        db.init_database()
        print("✅ Database initialization")
        
        # Test configuration
        from config.settings import config
        print("✅ Configuration loading")
        
        print("✅ Basic tests passed")
        return True
        
    except Exception as e:
        print(f"❌ Basic tests failed: {e}")
        return False


def start_server():
    """Start the Magic Click server"""
    print("\n🚀 Starting Magic Click Tool...")
    print("=" * 50)
    
    try:
        # Change to src directory
        os.chdir('src')
        
        # Start the server
        subprocess.run([
            sys.executable, 'main.py'
        ])
        
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Server error: {e}")


def main():
    """Main startup function"""
    print("🎭 Magic Click Tool - Startup")
    print("=" * 50)
    
    # Check system requirements
    if not check_python_version():
        return False
    
    if not check_dependencies():
        print("\n💡 To install dependencies, run:")
        print("   pip install -r requirements.txt")
        return False
    
    # Setup system
    setup_directories()
    check_cameras()
    
    # Run tests
    if not run_basic_tests():
        print("\n⚠️ Basic tests failed. System may not work correctly.")
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            return False
    
    print("\n✅ System ready!")
    print("\n📋 Access URLs:")
    print("   Control Panel: http://localhost:8000/control")
    print("   Display Interface: http://localhost:8000/display")
    print("   API Documentation: http://localhost:8000/docs")
    
    print("\n🎯 Press Ctrl+C to stop the server")
    
    # Start the server
    start_server()
    
    return True


if __name__ == "__main__":
    try:
        success = main()
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)
