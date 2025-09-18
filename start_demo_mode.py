#!/usr/bin/env python3
"""
Magic Click Tool - Demo Mode
Perfect for testing and demonstrations
"""

import os
import sys
import time
import threading
import random
from pathlib import Path

# Add src to path
sys.path.insert(0, 'src')

def simulate_photo_capture():
    """Simulate photo capture for demo"""
    from database import db
    import numpy as np
    
    # Create demo session
    session_id = "demo_session_001"
    db.create_session(session_id)
    
    # Simulate capturing photos
    demo_photos = [
        {"name": "Happy Customer 1", "quality": 0.85},
        {"name": "Smiling Family", "quality": 0.92},
        {"name": "Excited Kids", "quality": 0.78},
        {"name": "Surprised Visitor", "quality": 0.88}
    ]
    
    for i, photo in enumerate(demo_photos):
        # Create dummy face embedding
        face_embedding = np.random.rand(128)
        
        # Save photo to database
        photo_id = f"demo_photo_{i+1:03d}"
        db.save_photo(
            photo_id=photo_id,
            image_path=f"demo/{photo['name'].lower().replace(' ', '_')}.jpg",
            face_embedding=face_embedding,
            quality_score=photo['quality'],
            session_id=session_id
        )
        
        print(f"📸 Captured: {photo['name']} (Quality: {photo['quality']:.2f})")
        time.sleep(2)
    
    print("✅ Demo photos captured!")
    return session_id

def start_demo_server():
    """Start the server in demo mode"""
    print("🚀 Starting Magic Click Tool in Demo Mode...")
    
    # Start photo simulation in background
    threading.Thread(target=simulate_photo_capture, daemon=True).start()
    
    # Start the main server
    os.chdir('src')
    os.system(f"{sys.executable} main.py")

def main():
    """Demo mode main function"""
    print("🎭✨ MAGIC CLICK TOOL - DEMO MODE ✨🎭")
    print("=" * 60)
    print("🎬 Perfect for testing and demonstrations!")
    print("📸 Simulates photo capture and recognition")
    print("🌐 Full web interface available")
    print("✨ All enhanced animations included")
    print("=" * 60)
    
    try:
        start_demo_server()
    except KeyboardInterrupt:
        print("\n\n🛑 Demo stopped")
        print("✨ Thanks for trying Magic Click Tool! ✨")

if __name__ == "__main__":
    main()
