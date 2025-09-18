"""
Camera B module for Magic Click Tool
Handles real-time face recognition and display triggering
"""

import cv2
import numpy as np
import time
import asyncio
from datetime import datetime
from typing import List, Dict, Optional, Callable
from threading import Thread, Lock
from loguru import logger

from face_processor import face_processor
from database import db


class CameraBRecognition:
    def __init__(self, 
                 camera_id: int = 1,
                 recognition_threshold: float = 0.6,
                 display_duration: float = 5.0,
                 cooldown_period: float = 10.0):
        """
        Initialize Camera B recognition system
        
        Args:
            camera_id: Camera device ID
            recognition_threshold: Face matching threshold
            display_duration: How long to display matched photo
            cooldown_period: Minimum time between displays for same person
        """
        self.camera_id = camera_id
        self.recognition_threshold = recognition_threshold
        self.display_duration = display_duration
        self.cooldown_period = cooldown_period
        
        self.cap = None
        self.is_running = False
        self.session_id = None
        self.display_callback = None
        self.recognition_lock = Lock()
        
        # Track recent displays to avoid spam
        self.recent_displays = {}  # photo_id -> timestamp
        
        # Statistics
        self.stats = {
            'total_detections': 0,
            'successful_matches': 0,
            'failed_matches': 0,
            'displays_triggered': 0
        }
        
        logger.info(f"CameraBRecognition initialized for camera {camera_id}")
    
    def start_recognition(self, session_id: str, display_callback: Callable = None) -> bool:
        """Start the recognition process"""
        try:
            self.session_id = session_id
            self.display_callback = display_callback
            self.cap = cv2.VideoCapture(self.camera_id)
            
            if not self.cap.isOpened():
                logger.error(f"Failed to open camera {self.camera_id}")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_running = True
            self.recent_displays = {}
            
            # Start recognition thread
            self.recognition_thread = Thread(target=self._recognition_loop, daemon=True)
            self.recognition_thread.start()
            
            logger.info(f"Camera B recognition started for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting Camera B recognition: {e}")
            return False
    
    def stop_recognition(self):
        """Stop the recognition process"""
        self.is_running = False
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        logger.info("Camera B recognition stopped")
    
    def _recognition_loop(self):
        """Main recognition loop running in separate thread"""
        logger.info("Camera B recognition loop started")
        
        while self.is_running:
            try:
                ret, frame = self.cap.read()
                if not ret:
                    logger.warning("Failed to read frame from camera")
                    time.sleep(0.1)
                    continue
                
                # Process frame for face recognition
                self._process_frame_for_recognition(frame)
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Error in recognition loop: {e}")
                time.sleep(1)
        
        logger.info("Camera B recognition loop ended")
    
    def _process_frame_for_recognition(self, frame: np.ndarray):
        """Process frame for face recognition and matching"""
        try:
            # Detect faces in the frame
            face_data = face_processor.process_image_for_faces(frame)
            
            if not face_data:
                return
            
            self.stats['total_detections'] += len(face_data)
            
            # Process each detected face
            for face_info in face_data:
                if not self.is_running:
                    break
                
                # Try to match face against database
                self._attempt_face_match(face_info)
                
        except Exception as e:
            logger.error(f"Error processing frame for recognition: {e}")
    
    def _attempt_face_match(self, face_info: Dict):
        """Attempt to match a detected face against the database"""
        try:
            with self.recognition_lock:
                # Search for match in database
                match_result = db.find_match(
                    face_embedding=face_info['encoding'],
                    session_id=self.session_id,
                    threshold=self.recognition_threshold
                )
                
                if match_result:
                    self.stats['successful_matches'] += 1
                    
                    # Check cooldown period
                    photo_id = match_result['photo_id']
                    current_time = time.time()
                    
                    if photo_id in self.recent_displays:
                        time_since_last = current_time - self.recent_displays[photo_id]
                        if time_since_last < self.cooldown_period:
                            logger.debug(f"Cooldown active for photo {photo_id}, skipping display")
                            return
                    
                    # Trigger display
                    self._trigger_display(match_result)
                    self.recent_displays[photo_id] = current_time
                    
                    logger.info(f"Face matched and display triggered: {photo_id} "
                              f"(distance: {match_result['distance']:.3f})")
                else:
                    self.stats['failed_matches'] += 1
                    logger.debug("No face match found")
                
        except Exception as e:
            logger.error(f"Error attempting face match: {e}")
    
    def _trigger_display(self, match_result: Dict):
        """Trigger the display of a matched photo"""
        try:
            display_data = {
                'type': 'photo_match',
                'photo_id': match_result['photo_id'],
                'image_path': match_result['image_path'],
                'quality_score': match_result['quality_score'],
                'capture_timestamp': match_result['capture_timestamp'],
                'match_distance': match_result['distance'],
                'display_count': match_result['display_count'] + 1,
                'display_duration': self.display_duration,
                'timestamp': datetime.now().isoformat()
            }
            
            # Call display callback if provided
            if self.display_callback:
                try:
                    self.display_callback(display_data)
                except Exception as e:
                    logger.error(f"Error in display callback: {e}")
            
            self.stats['displays_triggered'] += 1
            
            logger.info(f"Display triggered for photo {match_result['photo_id']}")
            
        except Exception as e:
            logger.error(f"Error triggering display: {e}")
    
    def trigger_fallback_display(self):
        """Trigger fallback content display when no matches found"""
        try:
            fallback_data = {
                'type': 'fallback',
                'content': 'brand_animation',
                'display_duration': 3.0,
                'timestamp': datetime.now().isoformat()
            }
            
            if self.display_callback:
                try:
                    self.display_callback(fallback_data)
                except Exception as e:
                    logger.error(f"Error in fallback display callback: {e}")
            
            logger.debug("Fallback display triggered")
            
        except Exception as e:
            logger.error(f"Error triggering fallback display: {e}")
    
    def get_preview_frame(self) -> Optional[np.ndarray]:
        """Get current frame for preview (non-blocking)"""
        try:
            if not self.cap or not self.cap.isOpened():
                return None
            
            ret, frame = self.cap.read()
            if ret:
                # Draw face detection boxes for preview
                face_data = face_processor.process_image_for_faces(frame)
                if face_data:
                    face_locations = [face['location'] for face in face_data]
                    frame = face_processor.draw_face_boxes(
                        frame, face_locations, color=(0, 0, 255)  # Red for Camera B
                    )
                
                return frame
            
        except Exception as e:
            logger.error(f"Error getting preview frame: {e}")
        
        return None
    
    def manual_trigger_display(self, photo_id: str) -> bool:
        """Manually trigger display of a specific photo"""
        try:
            # Get photo data from database
            with self.recognition_lock:
                # This is a simplified version - in a real implementation,
                # you'd need a method to get photo by ID from database
                logger.info(f"Manual display trigger requested for photo {photo_id}")
                
                # For now, we'll create a mock display trigger
                display_data = {
                    'type': 'manual_trigger',
                    'photo_id': photo_id,
                    'display_duration': self.display_duration,
                    'timestamp': datetime.now().isoformat()
                }
                
                if self.display_callback:
                    self.display_callback(display_data)
                    return True
                
        except Exception as e:
            logger.error(f"Error in manual display trigger: {e}")
        
        return False
    
    def get_stats(self) -> Dict:
        """Get recognition statistics"""
        return {
            'session_id': self.session_id,
            'is_running': self.is_running,
            'camera_id': self.camera_id,
            'recognition_threshold': self.recognition_threshold,
            'active_cooldowns': len(self.recent_displays),
            **self.stats
        }
    
    def reset_stats(self):
        """Reset recognition statistics"""
        self.stats = {
            'total_detections': 0,
            'successful_matches': 0,
            'failed_matches': 0,
            'displays_triggered': 0
        }
        self.recent_displays = {}
        logger.info("Camera B statistics reset")
    
    def update_settings(self, **kwargs):
        """Update recognition settings"""
        if 'recognition_threshold' in kwargs:
            self.recognition_threshold = kwargs['recognition_threshold']
            face_processor.update_tolerance(self.recognition_threshold)
        if 'display_duration' in kwargs:
            self.display_duration = kwargs['display_duration']
        if 'cooldown_period' in kwargs:
            self.cooldown_period = kwargs['cooldown_period']
        
        logger.info(f"Camera B settings updated: {kwargs}")
    
    def clear_cooldowns(self):
        """Clear all display cooldowns"""
        self.recent_displays = {}
        logger.info("Display cooldowns cleared")
    
    def set_display_callback(self, callback: Callable):
        """Set the display callback function"""
        self.display_callback = callback
        logger.info("Display callback updated")
    
    def test_recognition(self, test_image_path: str) -> Dict:
        """Test recognition with a static image"""
        try:
            # Load test image
            test_image = cv2.imread(test_image_path)
            if test_image is None:
                return {'error': 'Could not load test image'}
            
            # Process for faces
            face_data = face_processor.process_image_for_faces(test_image)
            
            if not face_data:
                return {'result': 'no_faces_detected'}
            
            results = []
            for face_info in face_data:
                # Try to match against database
                match_result = db.find_match(
                    face_embedding=face_info['encoding'],
                    session_id=self.session_id,
                    threshold=self.recognition_threshold
                )
                
                results.append({
                    'face_location': face_info['location'],
                    'match_found': match_result is not None,
                    'match_data': match_result if match_result else None
                })
            
            return {
                'result': 'success',
                'faces_detected': len(face_data),
                'matches': results
            }
            
        except Exception as e:
            logger.error(f"Error in test recognition: {e}")
            return {'error': str(e)}


# Global Camera B instance
camera_b = CameraBRecognition()
