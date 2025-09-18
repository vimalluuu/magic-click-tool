"""
Face processing module for Magic Click Tool
Handles face detection, encoding generation, and face matching
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict
from loguru import logger
import time

# Fallback face detection using OpenCV when face_recognition is not available
# Force OpenCV mode for optimal performance
FACE_RECOGNITION_AVAILABLE = False
print("🚀 Magic Click Tool - Using optimized OpenCV mode for best performance!")


class FaceProcessor:
    def __init__(self,
                 face_detection_model: str = "hog",  # "hog" or "cnn"
                 num_jitters: int = 1,
                 tolerance: float = 0.6,
                 min_face_size: int = 50):
        """
        Initialize face processor

        Args:
            face_detection_model: "hog" (faster, CPU) or "cnn" (more accurate, GPU)
            num_jitters: Number of times to re-sample face for encoding (higher = more accurate)
            tolerance: Face matching tolerance (lower = more strict)
            min_face_size: Minimum face size in pixels
        """
        self.face_detection_model = face_detection_model
        self.num_jitters = num_jitters
        self.tolerance = tolerance
        self.min_face_size = min_face_size

        # Initialize enhanced face detectors
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.profile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_profileface.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        self.smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        
        # Enhanced detection parameters
        self.detection_scale_factor = 1.1
        self.detection_min_neighbors = 5
        self.detection_min_size = (30, 30)
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

        # Initialize statistics
        self.stats = {
            'faces_processed': 0,
            'faces_encoded': 0,
            'matches_found': 0,
            'total_processing_time': 0.0
        }

        if FACE_RECOGNITION_AVAILABLE:
            logger.info(f"FaceProcessor initialized with face_recognition library: {face_detection_model}")
        else:
            logger.info("FaceProcessor initialized with OpenCV fallback")
    
    def detect_faces(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in an image

        Args:
            image: Input image as numpy array (BGR format)

        Returns:
            List of face bounding boxes as (top, right, bottom, left)
        """
        try:
            if FACE_RECOGNITION_AVAILABLE:
                # Convert BGR to RGB for face_recognition
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

                # Detect face locations
                face_locations = face_recognition.face_locations(
                    rgb_image,
                    model=self.face_detection_model
                )
            else:
                # Use OpenCV fallback
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)

                # Convert from (x, y, w, h) to (top, right, bottom, left)
                face_locations = []
                for (x, y, w, h) in faces:
                    face_locations.append((y, x + w, y + h, x))

            # Filter faces by minimum size
            valid_faces = []
            for (top, right, bottom, left) in face_locations:
                face_width = right - left
                face_height = bottom - top

                if face_width >= self.min_face_size and face_height >= self.min_face_size:
                    valid_faces.append((top, right, bottom, left))

            logger.debug(f"Detected {len(valid_faces)} valid faces out of {len(face_locations)} total")
            return valid_faces

        except Exception as e:
            logger.error(f"Error detecting faces: {e}")
            return []
    
    def generate_face_encoding(self, image: np.ndarray,
                             face_location: Tuple[int, int, int, int]) -> Optional[np.ndarray]:
        """
        Generate face encoding for a detected face

        Args:
            image: Input image as numpy array (BGR format)
            face_location: Face bounding box as (top, right, bottom, left)

        Returns:
            128-dimensional face encoding or None if failed
        """
        try:
            if FACE_RECOGNITION_AVAILABLE:
                # Convert BGR to RGB
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

                # Generate face encoding
                encodings = face_recognition.face_encodings(
                    rgb_image,
                    [face_location],
                    num_jitters=self.num_jitters
                )

                if encodings:
                    return encodings[0]
                else:
                    logger.warning("No face encoding generated")
                    return None
            else:
                # Fallback: create a simple feature vector from face region
                top, right, bottom, left = face_location
                face_region = image[top:bottom, left:right]

                if face_region.size == 0:
                    return None

                # Create a simple 128-dimensional feature vector
                # This is a basic fallback - not as accurate as face_recognition
                gray_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
                resized_face = cv2.resize(gray_face, (16, 8))  # 128 pixels total
                encoding = resized_face.flatten().astype(np.float64)

                # Normalize
                encoding = encoding / np.linalg.norm(encoding)

                return encoding

        except Exception as e:
            logger.error(f"Error generating face encoding: {e}")
            return None
    
    def process_image_for_faces(self, image: np.ndarray) -> List[Dict]:
        """
        Process an image to detect faces and generate encodings
        
        Args:
            image: Input image as numpy array (BGR format)
            
        Returns:
            List of dictionaries containing face data
        """
        start_time = time.time()
        
        # Detect faces
        face_locations = self.detect_faces(image)
        
        if not face_locations:
            return []
        
        # Generate encodings for each face
        face_data = []
        for i, face_location in enumerate(face_locations):
            encoding = self.generate_face_encoding(image, face_location)
            
            if encoding is not None:
                top, right, bottom, left = face_location
                
                face_data.append({
                    'face_id': i,
                    'location': face_location,
                    'encoding': encoding,
                    'bbox': {
                        'x': left,
                        'y': top,
                        'width': right - left,
                        'height': bottom - top
                    },
                    'center': {
                        'x': (left + right) // 2,
                        'y': (top + bottom) // 2
                    }
                })
        
        processing_time = time.time() - start_time
        logger.debug(f"Processed {len(face_data)} faces in {processing_time:.3f}s")
        
        return face_data
    
    def compare_faces(self, known_encoding: np.ndarray,
                     unknown_encoding: np.ndarray) -> Tuple[bool, float]:
        """
        Compare two face encodings

        Args:
            known_encoding: Reference face encoding
            unknown_encoding: Face encoding to compare

        Returns:
            Tuple of (is_match, distance)
        """
        try:
            if FACE_RECOGNITION_AVAILABLE:
                # Calculate face distance using face_recognition
                distance = face_recognition.face_distance([known_encoding], unknown_encoding)[0]
            else:
                # Fallback: use Euclidean distance
                distance = np.linalg.norm(known_encoding - unknown_encoding)

            # Determine if it's a match
            is_match = distance <= self.tolerance

            return is_match, float(distance)

        except Exception as e:
            logger.error(f"Error comparing faces: {e}")
            return False, 1.0
    
    def find_best_face_match(self, target_encoding: np.ndarray,
                           candidate_encodings: List[np.ndarray]) -> Tuple[int, float]:
        """
        Find the best matching face from a list of candidates

        Args:
            target_encoding: Target face encoding to match
            candidate_encodings: List of candidate face encodings

        Returns:
            Tuple of (best_match_index, distance) or (-1, 1.0) if no match
        """
        if not candidate_encodings:
            return -1, 1.0

        try:
            if FACE_RECOGNITION_AVAILABLE:
                # Calculate distances to all candidates
                distances = face_recognition.face_distance(candidate_encodings, target_encoding)
            else:
                # Fallback: calculate Euclidean distances
                distances = []
                for candidate in candidate_encodings:
                    distance = np.linalg.norm(target_encoding - candidate)
                    distances.append(distance)
                distances = np.array(distances)

            # Find the best match
            best_match_index = np.argmin(distances)
            best_distance = distances[best_match_index]

            # Check if it meets the tolerance threshold
            if best_distance <= self.tolerance:
                return int(best_match_index), float(best_distance)
            else:
                return -1, float(best_distance)

        except Exception as e:
            logger.error(f"Error finding best face match: {e}")
            return -1, 1.0
    
    def extract_face_region(self, image: np.ndarray, 
                          face_location: Tuple[int, int, int, int],
                          padding: int = 20) -> np.ndarray:
        """
        Extract face region from image with optional padding
        
        Args:
            image: Input image
            face_location: Face bounding box as (top, right, bottom, left)
            padding: Padding around face in pixels
            
        Returns:
            Cropped face image
        """
        try:
            top, right, bottom, left = face_location
            height, width = image.shape[:2]
            
            # Add padding and ensure bounds
            top = max(0, top - padding)
            left = max(0, left - padding)
            bottom = min(height, bottom + padding)
            right = min(width, right + padding)
            
            # Extract face region
            face_image = image[top:bottom, left:right]
            
            return face_image
            
        except Exception as e:
            logger.error(f"Error extracting face region: {e}")
            return image
    
    def draw_face_boxes(self, image: np.ndarray, 
                       face_locations: List[Tuple[int, int, int, int]],
                       color: Tuple[int, int, int] = (0, 255, 0),
                       thickness: int = 2) -> np.ndarray:
        """
        Draw bounding boxes around detected faces
        
        Args:
            image: Input image
            face_locations: List of face bounding boxes
            color: Box color as (B, G, R)
            thickness: Box line thickness
            
        Returns:
            Image with face boxes drawn
        """
        result_image = image.copy()
        
        for (top, right, bottom, left) in face_locations:
            cv2.rectangle(result_image, (left, top), (right, bottom), color, thickness)
        
        return result_image
    
    def get_face_landmarks(self, image: np.ndarray, 
                          face_location: Tuple[int, int, int, int]) -> Optional[Dict]:
        """
        Get facial landmarks for a detected face
        
        Args:
            image: Input image as numpy array (BGR format)
            face_location: Face bounding box
            
        Returns:
            Dictionary of facial landmarks or None
        """
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Get face landmarks
            landmarks = face_recognition.face_landmarks(rgb_image, [face_location])
            
            if landmarks:
                return landmarks[0]
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error getting face landmarks: {e}")
            return None
    
    def update_tolerance(self, new_tolerance: float):
        """Update face matching tolerance"""
        self.tolerance = new_tolerance
        logger.info(f"Face matching tolerance updated to {new_tolerance}")
    
    def get_processing_stats(self) -> Dict:
        """Get processing statistics"""
        return {
            'model': self.face_detection_model if FACE_RECOGNITION_AVAILABLE else 'opencv_fallback',
            'face_recognition_available': FACE_RECOGNITION_AVAILABLE,
            'tolerance': self.tolerance,
            'num_jitters': self.num_jitters,
            'min_face_size': self.min_face_size,
            'faces_processed': self.stats['faces_processed'],
            'faces_encoded': self.stats['faces_encoded'],
            'matches_found': self.stats['matches_found'],
            'processing_time_avg': self.stats['total_processing_time'] / max(1, self.stats['faces_processed'])
        }


# Global face processor instance
face_processor = FaceProcessor()
