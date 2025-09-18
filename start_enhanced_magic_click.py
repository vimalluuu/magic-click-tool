#!/usr/bin/env python3
"""
Enhanced Magic Click Tool Startup
Now with lively animations and better performance!
"""

import os
import sys
import time
import subprocess
from pathlib import Path

def show_enhanced_banner():
    """Show enhanced startup banner"""
    print("🎭✨ MAGIC CLICK TOOL - ENHANCED EDITION ✨🎭")
    print("=" * 60)
    print("🎉 NEW FEATURES:")
    print("   ✨ Magical entrance animations")
    print("   🎆 Floating particle effects")
    print("   🌈 Rainbow color transitions")
    print("   🔊 Sound effects (when available)")
    print("   💫 Enhanced visual themes")
    print("   ⚡ Improved responsiveness")
    print("=" * 60)
    print("🚀 Starting enhanced system...")
    time.sleep(3)

def main():
    """Enhanced startup"""
    show_enhanced_banner()
    
    try:
        # Change to src directory and start
        os.chdir('src')
        print("🎭 Magic Click Tool Enhanced Edition is starting...")
        subprocess.run([sys.executable, 'main.py'])
    except KeyboardInterrupt:
        print("\n\n🛑 Enhanced Magic Click Tool stopped")
        print("✨ Thanks for creating magical moments! ✨")
    except Exception as e:
        print(f"\n💥 Error: {e}")
        print("💡 Try running: python start_magic_click.py")

if __name__ == "__main__":
    main()
