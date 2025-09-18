"""
Camera A module for Magic Click Tool
Handles automatic photo capture and best shot selection
"""

import cv2
import numpy as np
import os
import time
import uuid
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from threading import Thread, Lock
from loguru import logger

from face_processor import face_processor
from photo_quality import quality_assessor
from database import db


class CameraACapture:
    def __init__(self, 
                 camera_id: int = 0,
                 capture_frames: int = 5,
                 capture_interval: float = 0.2,
                 min_quality_score: float = 0.4,
                 duplicate_threshold: float = 0.4):
        """
        Initialize Camera A capture system
        
        Args:
            camera_id: Camera device ID
            capture_frames: Number of frames to capture per person
            capture_interval: Interval between captures in seconds
            min_quality_score: Minimum quality score to save photo
            duplicate_threshold: Threshold for duplicate person detection
        """
        self.camera_id = camera_id
        self.capture_frames = capture_frames
        self.capture_interval = capture_interval
        self.min_quality_score = min_quality_score
        self.duplicate_threshold = duplicate_threshold
        
        self.cap = None
        self.is_running = False
        self.session_id = None
        self.captured_encodings = []  # Store encodings to avoid duplicates
        self.capture_lock = Lock()
        
        # Statistics
        self.stats = {
            'total_detections': 0,
            'photos_captured': 0,
            'duplicates_avoided': 0,
            'low_quality_rejected': 0
        }
        
        logger.info(f"CameraACapture initialized for camera {camera_id}")
    
    def start_capture(self, session_id: str) -> bool:
        """Start the capture process"""
        try:
            self.session_id = session_id
            self.cap = cv2.VideoCapture(self.camera_id)
            
            if not self.cap.isOpened():
                logger.error(f"Failed to open camera {self.camera_id}")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_running = True
            self.captured_encodings = []
            
            # Start capture thread
            self.capture_thread = Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            
            logger.info(f"Camera A capture started for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting Camera A capture: {e}")
            return False
    
    def stop_capture(self):
        """Stop the capture process"""
        self.is_running = False
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        logger.info("Camera A capture stopped")
    
    def _capture_loop(self):
        """Main capture loop running in separate thread"""
        logger.info("Camera A capture loop started")
        
        while self.is_running:
            try:
                ret, frame = self.cap.read()
                if not ret:
                    logger.warning("Failed to read frame from camera")
                    time.sleep(0.1)
                    continue
                
                # Process frame for faces
                self._process_frame(frame)
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.05)
                
            except Exception as e:
                logger.error(f"Error in capture loop: {e}")
                time.sleep(1)
        
        logger.info("Camera A capture loop ended")
    
    def _process_frame(self, frame: np.ndarray):
        """Process a single frame for face detection and capture"""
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
                
                # Check if this person was already captured (duplicate detection)
                if self._is_duplicate_person(face_info['encoding']):
                    self.stats['duplicates_avoided'] += 1
                    logger.debug("Duplicate person detected, skipping capture")
                    continue
                
                # Capture multiple frames for this person
                self._capture_person_photos(frame, face_info)
                
        except Exception as e:
            logger.error(f"Error processing frame: {e}")
    
    def _is_duplicate_person(self, face_encoding: np.ndarray) -> bool:
        """Check if this person was already captured"""
        try:
            for captured_encoding in self.captured_encodings:
                distance = np.linalg.norm(face_encoding - captured_encoding)
                if distance < self.duplicate_threshold:
                    return True
            return False
        except Exception as e:
            logger.error(f"Error checking duplicate person: {e}")
            return False
    
    def _capture_person_photos(self, initial_frame: np.ndarray, face_info: Dict):
        """Capture multiple photos of a person and select the best one"""
        try:
            with self.capture_lock:
                logger.info(f"Starting photo capture sequence for person")
                
                captured_photos = []
                face_encoding = face_info['encoding']
                
                # Capture multiple frames
                for i in range(self.capture_frames):
                    if not self.is_running:
                        break
                    
                    # Read current frame
                    ret, frame = self.cap.read()
                    if not ret:
                        logger.warning(f"Failed to capture frame {i+1}")
                        continue
                    
                    # Re-detect faces in current frame
                    current_faces = face_processor.process_image_for_faces(frame)
                    
                    # Find the matching face in current frame
                    best_match = self._find_matching_face(face_encoding, current_faces)
                    
                    if best_match:
                        # Get face landmarks for quality assessment
                        face_landmarks = face_processor.get_face_landmarks(
                            frame, best_match['location']
                        )
                        
                        # Assess photo quality
                        quality_data = quality_assessor.assess_photo_quality(
                            frame, best_match['location'], face_landmarks
                        )
                        
                        captured_photos.append({
                            'frame': frame.copy(),
                            'face_info': best_match,
                            'quality_data': quality_data,
                            'landmarks': face_landmarks
                        })
                        
                        logger.debug(f"Captured frame {i+1} with quality score: {quality_data['overall_score']}")
                    
                    # Wait before next capture
                    if i < self.capture_frames - 1:
                        time.sleep(self.capture_interval)
                
                # Select and save the best photo
                if captured_photos:
                    self._save_best_photo(captured_photos, face_encoding)
                
        except Exception as e:
            logger.error(f"Error capturing person photos: {e}")
    
    def _find_matching_face(self, target_encoding: np.ndarray, 
                          current_faces: List[Dict]) -> Optional[Dict]:
        """Find the matching face in current frame"""
        try:
            if not current_faces:
                return None
            
            best_match = None
            best_distance = float('inf')
            
            for face_info in current_faces:
                distance = np.linalg.norm(target_encoding - face_info['encoding'])
                
                if distance < 0.6 and distance < best_distance:  # Face recognition threshold
                    best_distance = distance
                    best_match = face_info
            
            return best_match
            
        except Exception as e:
            logger.error(f"Error finding matching face: {e}")
            return None
    
    def _save_best_photo(self, captured_photos: List[Dict], face_encoding: np.ndarray):
        """Select and save the best quality photo"""
        try:
            if not captured_photos:
                return
            
            # Find the photo with highest quality score
            best_photo = max(captured_photos, 
                           key=lambda x: x['quality_data']['overall_score'])
            
            quality_score = best_photo['quality_data']['overall_score']
            
            # Check if quality meets minimum requirements
            if quality_score < self.min_quality_score:
                self.stats['low_quality_rejected'] += 1
                logger.info(f"Photo rejected due to low quality: {quality_score}")
                return
            
            # Generate unique photo ID and filename
            photo_id = str(uuid.uuid4())
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"photo_{timestamp}_{photo_id[:8]}.jpg"
            
            # Ensure photos directory exists
            photos_dir = "data/photos"
            os.makedirs(photos_dir, exist_ok=True)
            
            image_path = os.path.join(photos_dir, filename)
            
            # Save the image
            cv2.imwrite(image_path, best_photo['frame'])
            
            # Save to database
            success = db.save_photo(
                photo_id=photo_id,
                image_path=image_path,
                face_embedding=face_encoding,
                quality_score=quality_score,
                session_id=self.session_id,
                camera_id='camera_a'
            )
            
            if success:
                # Add to captured encodings to avoid duplicates
                self.captured_encodings.append(face_encoding)
                self.stats['photos_captured'] += 1
                
                logger.info(f"Best photo saved: {filename} (quality: {quality_score:.3f})")
            else:
                logger.error(f"Failed to save photo to database: {photo_id}")
                # Clean up the image file if database save failed
                try:
                    os.remove(image_path)
                except:
                    pass
            
        except Exception as e:
            logger.error(f"Error saving best photo: {e}")
    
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
                    frame = face_processor.draw_face_boxes(frame, face_locations)
                
                return frame
            
        except Exception as e:
            logger.error(f"Error getting preview frame: {e}")
        
        return None
    
    def get_stats(self) -> Dict:
        """Get capture statistics"""
        return {
            'session_id': self.session_id,
            'is_running': self.is_running,
            'camera_id': self.camera_id,
            **self.stats
        }
    
    def reset_stats(self):
        """Reset capture statistics"""
        self.stats = {
            'total_detections': 0,
            'photos_captured': 0,
            'duplicates_avoided': 0,
            'low_quality_rejected': 0
        }
        logger.info("Camera A statistics reset")
    
    def update_settings(self, **kwargs):
        """Update capture settings"""
        if 'capture_frames' in kwargs:
            self.capture_frames = kwargs['capture_frames']
        if 'capture_interval' in kwargs:
            self.capture_interval = kwargs['capture_interval']
        if 'min_quality_score' in kwargs:
            self.min_quality_score = kwargs['min_quality_score']
        if 'duplicate_threshold' in kwargs:
            self.duplicate_threshold = kwargs['duplicate_threshold']
        
        logger.info(f"Camera A settings updated: {kwargs}")


# Global Camera A instance
camera_a = CameraACapture()
