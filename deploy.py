#!/usr/bin/env python3
"""
Magic Click Tool Deployment Script
Prepares the system for production deployment
"""

import os
import sys
import shutil
import zipfile
from pathlib import Path
from datetime import datetime


def create_deployment_package():
    """Create a deployment package"""
    print("📦 Creating Magic Click Tool Deployment Package")
    print("=" * 50)
    
    # Create deployment directory
    deploy_dir = Path("magic-click-deployment")
    if deploy_dir.exists():
        shutil.rmtree(deploy_dir)
    
    deploy_dir.mkdir()
    
    # Files and directories to include
    include_items = [
        # Core application
        "src/",
        "web/",
        "config/",
        
        # Scripts and documentation
        "start_magic_click.py",
        "test_system.py",
        "requirements.txt",
        "README.md",
        "INSTALLATION.md",
        "USER_GUIDE.md",
        
        # Configuration
        "magic-click-ai-prompt.md"
    ]
    
    # Copy files to deployment directory
    for item in include_items:
        src_path = Path(item)
        if src_path.exists():
            if src_path.is_file():
                shutil.copy2(src_path, deploy_dir / src_path.name)
                print(f"✅ Copied {item}")
            else:
                shutil.copytree(src_path, deploy_dir / src_path.name)
                print(f"✅ Copied {item}/")
        else:
            print(f"⚠️ Skipped {item} (not found)")
    
    # Create necessary directories
    directories = [
        "data/photos",
        "data/temp", 
        "logs"
    ]
    
    for directory in directories:
        (deploy_dir / directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created {directory}/")
    
    # Create deployment info file
    create_deployment_info(deploy_dir)
    
    # Create zip package
    create_zip_package(deploy_dir)
    
    print(f"\n🎉 Deployment package created successfully!")
    print(f"📁 Directory: {deploy_dir.absolute()}")
    print(f"📦 Archive: magic-click-tool-{datetime.now().strftime('%Y%m%d')}.zip")


def create_deployment_info(deploy_dir):
    """Create deployment information file"""
    info_content = f"""# Magic Click Tool - Deployment Information

## Package Details
- **Created**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Version**: 1.0.0
- **Python Version**: {sys.version.split()[0]}

## Quick Start
1. Extract this package to your desired location
2. Install Python 3.8+ if not already installed
3. Run: `python start_magic_click.py`
4. Follow the on-screen instructions

## Access URLs
- Control Panel: http://localhost:8000/control
- Display Interface: http://localhost:8000/display
- API Documentation: http://localhost:8000/docs

## Documentation
- **INSTALLATION.md**: Complete setup instructions
- **USER_GUIDE.md**: Detailed operation manual
- **README.md**: Overview and quick start

## Support
- Check log files in `logs/` directory
- Run `python test_system.py` for diagnostics
- Review documentation for troubleshooting

## System Requirements
- Python 3.8+
- 8GB RAM (16GB recommended)
- 2x USB cameras
- Large display screen
- 10GB free disk space

Enjoy creating magical moments! ✨
"""
    
    with open(deploy_dir / "DEPLOYMENT_INFO.md", "w") as f:
        f.write(info_content)
    
    print("✅ Created DEPLOYMENT_INFO.md")


def create_zip_package(deploy_dir):
    """Create zip archive of deployment package"""
    zip_name = f"magic-click-tool-{datetime.now().strftime('%Y%m%d')}.zip"
    
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(deploy_dir):
            for file in files:
                file_path = Path(root) / file
                arc_path = file_path.relative_to(deploy_dir.parent)
                zipf.write(file_path, arc_path)
    
    print(f"✅ Created {zip_name}")


def create_installer_script():
    """Create platform-specific installer scripts"""
    print("\n🔧 Creating installer scripts...")
    
    # Windows batch installer
    windows_installer = """@echo off
echo Magic Click Tool - Windows Installer
echo =====================================

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo Starting Magic Click Tool...
python start_magic_click.py

pause
"""
    
    with open("install_windows.bat", "w") as f:
        f.write(windows_installer)
    
    # Linux/macOS installer
    unix_installer = """#!/bin/bash
echo "Magic Click Tool - Unix Installer"
echo "================================="

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ using your package manager"
    exit 1
fi

echo "Installing dependencies..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo "Starting Magic Click Tool..."
python3 start_magic_click.py
"""
    
    with open("install_unix.sh", "w") as f:
        f.write(unix_installer)
    
    # Make Unix installer executable
    os.chmod("install_unix.sh", 0o755)
    
    print("✅ Created install_windows.bat")
    print("✅ Created install_unix.sh")


def validate_deployment():
    """Validate the deployment package"""
    print("\n🔍 Validating deployment package...")
    
    required_files = [
        "src/main.py",
        "src/database.py",
        "src/face_processor.py",
        "web/display/index.html",
        "web/control/index.html",
        "requirements.txt",
        "README.md"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ Missing required files:")
        for file_path in missing_files:
            print(f"   - {file_path}")
        return False
    else:
        print("✅ All required files present")
        return True


def main():
    """Main deployment function"""
    print("🎭 Magic Click Tool - Deployment Preparation")
    print("=" * 50)
    
    # Validate current setup
    if not validate_deployment():
        print("\n❌ Deployment validation failed")
        print("Please ensure all required files are present")
        return False
    
    # Create deployment package
    create_deployment_package()
    
    # Create installer scripts
    create_installer_script()
    
    print("\n" + "=" * 50)
    print("🎉 Deployment preparation complete!")
    print("\nNext steps:")
    print("1. Test the deployment package on a clean system")
    print("2. Distribute the zip file to target systems")
    print("3. Use installer scripts for easy setup")
    print("4. Refer to INSTALLATION.md for detailed instructions")
    
    return True


if __name__ == "__main__":
    try:
        success = main()
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Deployment cancelled by user")
    except Exception as e:
        print(f"\n💥 Deployment error: {e}")
        sys.exit(1)
