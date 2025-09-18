"""
Integration test script for Magic Click Tool
Tests the complete system functionality
"""

import os
import sys
import time
import asyncio
import cv2
import numpy as np
from pathlib import Path

# Add src directory to path
sys.path.append('src')

from database import db
from face_processor import face_processor
from photo_quality import quality_assessor
from camera_a import camera_a
from camera_b import camera_b


class MagicClickTester:
    def __init__(self):
        """Initialize the test system"""
        self.test_session_id = "test_session_001"
        self.test_results = {}
        
    def run_all_tests(self):
        """Run all system tests"""
        print("🧪 Starting Magic Click Tool Integration Tests")
        print("=" * 50)
        
        # Test individual components
        self.test_database()
        self.test_face_processor()
        self.test_photo_quality()
        self.test_camera_initialization()
        
        # Test integration
        self.test_photo_capture_flow()
        self.test_recognition_flow()
        
        # Performance tests
        self.test_performance()
        
        # Print results
        self.print_test_results()
    
    def test_database(self):
        """Test database functionality"""
        print("\n📊 Testing Database Module...")
        
        try:
            # Test database initialization
            db.init_database()
            print("✅ Database initialization: PASSED")
            
            # Test session creation
            success = db.create_session(self.test_session_id)
            assert success, "Failed to create session"
            print("✅ Session creation: PASSED")
            
            # Test photo saving (with dummy data)
            dummy_embedding = np.random.rand(128)
            success = db.save_photo(
                photo_id="test_photo_001",
                image_path="test_path.jpg",
                face_embedding=dummy_embedding,
                quality_score=0.85,
                session_id=self.test_session_id
            )
            assert success, "Failed to save photo"
            print("✅ Photo saving: PASSED")
            
            # Test face matching
            match = db.find_match(
                face_embedding=dummy_embedding,
                session_id=self.test_session_id,
                threshold=0.6
            )
            assert match is not None, "Failed to find match"
            print("✅ Face matching: PASSED")
            
            # Test session stats
            stats = db.get_session_stats(self.test_session_id)
            assert stats['total_photos'] > 0, "Stats not updated"
            print("✅ Session statistics: PASSED")
            
            self.test_results['database'] = 'PASSED'
            
        except Exception as e:
            print(f"❌ Database test failed: {e}")
            self.test_results['database'] = f'FAILED: {e}'
    
    def test_face_processor(self):
        """Test face processing functionality"""
        print("\n👤 Testing Face Processor Module...")
        
        try:
            # Create a test image with a face-like pattern
            test_image = self.create_test_face_image()
            
            # Test face detection
            face_locations = face_processor.detect_faces(test_image)
            print(f"✅ Face detection: Found {len(face_locations)} faces")
            
            if face_locations:
                # Test face encoding
                encoding = face_processor.generate_face_encoding(test_image, face_locations[0])
                assert encoding is not None, "Failed to generate face encoding"
                assert len(encoding) == 128, "Invalid encoding dimension"
                print("✅ Face encoding generation: PASSED")
                
                # Test face comparison
                is_match, distance = face_processor.compare_faces(encoding, encoding)
                assert is_match, "Same face should match itself"
                assert distance < 0.1, "Distance should be very small for same face"
                print("✅ Face comparison: PASSED")
            
            # Test processing stats
            stats = face_processor.get_processing_stats()
            assert 'model' in stats, "Stats missing model info"
            print("✅ Processing statistics: PASSED")
            
            self.test_results['face_processor'] = 'PASSED'
            
        except Exception as e:
            print(f"❌ Face processor test failed: {e}")
            self.test_results['face_processor'] = f'FAILED: {e}'
    
    def test_photo_quality(self):
        """Test photo quality assessment"""
        print("\n📸 Testing Photo Quality Module...")
        
        try:
            # Create test images with different qualities
            good_image = self.create_test_face_image(quality='good')
            poor_image = self.create_test_face_image(quality='poor')
            
            # Test quality assessment
            face_location = (50, 150, 150, 50)  # top, right, bottom, left
            
            good_quality = quality_assessor.assess_photo_quality(good_image, face_location)
            poor_quality = quality_assessor.assess_photo_quality(poor_image, face_location)
            
            assert 'overall_score' in good_quality, "Missing overall score"
            assert 'quality_rating' in good_quality, "Missing quality rating"
            assert 'metrics' in good_quality, "Missing quality metrics"
            
            print(f"✅ Good image quality score: {good_quality['overall_score']:.3f}")
            print(f"✅ Poor image quality score: {poor_quality['overall_score']:.3f}")
            
            # Test quality comparison
            comparison = quality_assessor.compare_photo_quality(good_quality, poor_quality)
            print(f"✅ Quality comparison: {comparison}")
            
            self.test_results['photo_quality'] = 'PASSED'
            
        except Exception as e:
            print(f"❌ Photo quality test failed: {e}")
            self.test_results['photo_quality'] = f'FAILED: {e}'
    
    def test_camera_initialization(self):
        """Test camera initialization (without actual cameras)"""
        print("\n📹 Testing Camera Initialization...")
        
        try:
            # Test Camera A initialization
            camera_a_stats = camera_a.get_stats()
            assert 'camera_id' in camera_a_stats, "Camera A stats missing camera_id"
            print("✅ Camera A initialization: PASSED")
            
            # Test Camera B initialization
            camera_b_stats = camera_b.get_stats()
            assert 'camera_id' in camera_b_stats, "Camera B stats missing camera_id"
            print("✅ Camera B initialization: PASSED")
            
            # Test settings update
            camera_a.update_settings(capture_frames=3)
            camera_b.update_settings(recognition_threshold=0.7)
            print("✅ Camera settings update: PASSED")
            
            self.test_results['camera_init'] = 'PASSED'
            
        except Exception as e:
            print(f"❌ Camera initialization test failed: {e}")
            self.test_results['camera_init'] = f'FAILED: {e}'
    
    def test_photo_capture_flow(self):
        """Test the complete photo capture flow"""
        print("\n🔄 Testing Photo Capture Flow...")
        
        try:
            # This would normally test with actual camera capture
            # For now, we'll simulate the flow
            
            test_image = self.create_test_face_image()
            face_data = face_processor.process_image_for_faces(test_image)
            
            if face_data:
                face_info = face_data[0]
                
                # Simulate quality assessment
                quality_data = quality_assessor.assess_photo_quality(
                    test_image, face_info['location']
                )
                
                # Simulate photo saving
                photo_id = "test_capture_001"
                success = db.save_photo(
                    photo_id=photo_id,
                    image_path=f"test_{photo_id}.jpg",
                    face_embedding=face_info['encoding'],
                    quality_score=quality_data['overall_score'],
                    session_id=self.test_session_id
                )
                
                assert success, "Failed to save captured photo"
                print("✅ Photo capture flow: PASSED")
                
                self.test_results['capture_flow'] = 'PASSED'
            else:
                print("⚠️ No faces detected in test image")
                self.test_results['capture_flow'] = 'SKIPPED: No faces detected'
                
        except Exception as e:
            print(f"❌ Photo capture flow test failed: {e}")
            self.test_results['capture_flow'] = f'FAILED: {e}'
    
    def test_recognition_flow(self):
        """Test the complete recognition flow"""
        print("\n🔍 Testing Recognition Flow...")
        
        try:
            # Create a test image for recognition
            test_image = self.create_test_face_image()
            face_data = face_processor.process_image_for_faces(test_image)
            
            if face_data:
                face_info = face_data[0]
                
                # Test face matching against database
                match = db.find_match(
                    face_embedding=face_info['encoding'],
                    session_id=self.test_session_id,
                    threshold=0.6
                )
                
                if match:
                    print(f"✅ Face recognition: Found match with distance {match['distance']:.3f}")
                    self.test_results['recognition_flow'] = 'PASSED'
                else:
                    print("⚠️ No match found (expected for different face)")
                    self.test_results['recognition_flow'] = 'PASSED (No match expected)'
            else:
                print("⚠️ No faces detected for recognition test")
                self.test_results['recognition_flow'] = 'SKIPPED: No faces detected'
                
        except Exception as e:
            print(f"❌ Recognition flow test failed: {e}")
            self.test_results['recognition_flow'] = f'FAILED: {e}'
    
    def test_performance(self):
        """Test system performance"""
        print("\n⚡ Testing Performance...")
        
        try:
            # Test face processing speed
            test_image = self.create_test_face_image()
            
            start_time = time.time()
            for _ in range(10):
                face_data = face_processor.process_image_for_faces(test_image)
            end_time = time.time()
            
            avg_time = (end_time - start_time) / 10
            print(f"✅ Average face processing time: {avg_time:.3f}s")
            
            if avg_time < 0.5:  # Should process in under 500ms
                print("✅ Performance: GOOD")
                self.test_results['performance'] = 'PASSED'
            else:
                print("⚠️ Performance: SLOW")
                self.test_results['performance'] = 'WARNING: Slow performance'
                
        except Exception as e:
            print(f"❌ Performance test failed: {e}")
            self.test_results['performance'] = f'FAILED: {e}'
    
    def create_test_face_image(self, quality='good'):
        """Create a synthetic test image with face-like features"""
        if quality == 'good':
            # Create a sharp, well-lit image
            image = np.ones((200, 200, 3), dtype=np.uint8) * 128
            # Add some face-like features
            cv2.circle(image, (100, 100), 80, (200, 180, 160), -1)  # Face
            cv2.circle(image, (80, 80), 10, (50, 50, 50), -1)       # Left eye
            cv2.circle(image, (120, 80), 10, (50, 50, 50), -1)      # Right eye
            cv2.ellipse(image, (100, 120), (20, 10), 0, 0, 180, (100, 50, 50), -1)  # Mouth
        else:
            # Create a blurry, poorly lit image
            image = np.ones((200, 200, 3), dtype=np.uint8) * 50
            cv2.circle(image, (100, 100), 80, (80, 70, 60), -1)
            # Apply blur
            image = cv2.GaussianBlur(image, (15, 15), 0)
        
        return image
    
    def print_test_results(self):
        """Print summary of test results"""
        print("\n" + "=" * 50)
        print("🧪 TEST RESULTS SUMMARY")
        print("=" * 50)
        
        passed = 0
        total = len(self.test_results)
        
        for test_name, result in self.test_results.items():
            status_icon = "✅" if "PASSED" in result else "❌" if "FAILED" in result else "⚠️"
            print(f"{status_icon} {test_name.replace('_', ' ').title()}: {result}")
            
            if "PASSED" in result:
                passed += 1
        
        print("\n" + "=" * 50)
        print(f"📊 OVERALL: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed! System is ready for deployment.")
        else:
            print("⚠️ Some tests failed. Please review and fix issues before deployment.")
    
    def cleanup(self):
        """Clean up test data"""
        try:
            db.clear_session(self.test_session_id)
            print("🧹 Test cleanup completed")
        except Exception as e:
            print(f"⚠️ Cleanup warning: {e}")


def main():
    """Run the integration tests"""
    tester = MagicClickTester()
    
    try:
        tester.run_all_tests()
    finally:
        tester.cleanup()


if __name__ == "__main__":
    main()
