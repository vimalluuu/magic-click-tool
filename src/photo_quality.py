"""
Photo quality assessment module for Magic Click Tool
Evaluates photo quality based on multiple criteria
"""

import cv2
import numpy as np
from typing import Dict, Tuple, Optional, List
from loguru import logger

# Fallback when face_recognition is not available
try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False
    logger.warning("face_recognition library not available, using OpenCV fallback for photo quality")
import math


class PhotoQualityAssessor:
    def __init__(self):
        """Initialize photo quality assessor with default thresholds"""
        self.min_sharpness = 100.0
        self.min_face_size = 80
        self.max_face_size = 400
        self.optimal_face_size = 150
        self.eye_aspect_ratio_threshold = 0.25
        self.smile_threshold = 0.3
        
        # Weights for different quality factors
        self.weights = {
            'sharpness': 0.25,
            'lighting': 0.20,
            'face_size': 0.20,
            'eyes_open': 0.15,
            'smile': 0.10,
            'face_position': 0.10
        }
        
        logger.info("PhotoQualityAssessor initialized")
    
    def assess_photo_quality(self, image: np.ndarray, 
                           face_location: Tuple[int, int, int, int],
                           face_landmarks: Optional[Dict] = None) -> Dict:
        """
        Assess overall photo quality for a detected face
        
        Args:
            image: Input image as numpy array (BGR format)
            face_location: Face bounding box as (top, right, bottom, left)
            face_landmarks: Optional facial landmarks
            
        Returns:
            Dictionary with quality scores and overall rating
        """
        try:
            top, right, bottom, left = face_location
            face_width = right - left
            face_height = bottom - top
            
            # Extract face region for detailed analysis
            face_image = image[top:bottom, left:right]
            
            # Calculate individual quality metrics
            sharpness_score = self.calculate_sharpness(face_image)
            lighting_score = self.calculate_lighting_quality(face_image)
            face_size_score = self.calculate_face_size_score(face_width, face_height)
            position_score = self.calculate_face_position_score(image, face_location)
            
            # Eye and smile detection (requires landmarks)
            eyes_open_score = 0.5  # Default neutral score
            smile_score = 0.5      # Default neutral score
            
            if face_landmarks:
                eyes_open_score = self.detect_eyes_open(face_landmarks)
                smile_score = self.detect_smile(face_landmarks)
            
            # Calculate weighted overall score
            overall_score = (
                self.weights['sharpness'] * sharpness_score +
                self.weights['lighting'] * lighting_score +
                self.weights['face_size'] * face_size_score +
                self.weights['eyes_open'] * eyes_open_score +
                self.weights['smile'] * smile_score +
                self.weights['face_position'] * position_score
            )
            
            # Determine quality rating
            if overall_score >= 0.8:
                quality_rating = "excellent"
            elif overall_score >= 0.6:
                quality_rating = "good"
            elif overall_score >= 0.4:
                quality_rating = "fair"
            else:
                quality_rating = "poor"
            
            quality_data = {
                'overall_score': round(overall_score, 3),
                'quality_rating': quality_rating,
                'metrics': {
                    'sharpness': round(sharpness_score, 3),
                    'lighting': round(lighting_score, 3),
                    'face_size': round(face_size_score, 3),
                    'eyes_open': round(eyes_open_score, 3),
                    'smile': round(smile_score, 3),
                    'face_position': round(position_score, 3)
                },
                'face_dimensions': {
                    'width': face_width,
                    'height': face_height
                }
            }
            
            logger.debug(f"Photo quality assessed: {quality_rating} ({overall_score:.3f})")
            return quality_data
            
        except Exception as e:
            logger.error(f"Error assessing photo quality: {e}")
            return {
                'overall_score': 0.0,
                'quality_rating': 'error',
                'metrics': {},
                'face_dimensions': {}
            }
    
    def calculate_sharpness(self, image: np.ndarray) -> float:
        """
        Calculate image sharpness using Laplacian variance
        
        Args:
            image: Input image (face region)
            
        Returns:
            Normalized sharpness score (0-1)
        """
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Calculate Laplacian variance
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # Normalize to 0-1 scale (adjust based on typical values)
            normalized_score = min(1.0, laplacian_var / 500.0)
            
            return normalized_score
            
        except Exception as e:
            logger.error(f"Error calculating sharpness: {e}")
            return 0.0
    
    def calculate_lighting_quality(self, image: np.ndarray) -> float:
        """
        Assess lighting quality based on histogram analysis
        
        Args:
            image: Input image (face region)
            
        Returns:
            Normalized lighting score (0-1)
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Calculate histogram
            hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
            hist = hist.flatten() / hist.sum()  # Normalize
            
            # Calculate mean brightness
            mean_brightness = np.mean(gray)
            
            # Calculate contrast (standard deviation)
            contrast = np.std(gray)
            
            # Optimal brightness range (avoiding too dark or too bright)
            brightness_score = 1.0 - abs(mean_brightness - 128) / 128
            
            # Contrast score (higher contrast is generally better, up to a point)
            contrast_score = min(1.0, contrast / 50.0)
            
            # Check for overexposure (too many bright pixels)
            overexposed_ratio = np.sum(gray > 240) / gray.size
            overexposure_penalty = max(0, overexposed_ratio - 0.05) * 2
            
            # Check for underexposure (too many dark pixels)
            underexposed_ratio = np.sum(gray < 20) / gray.size
            underexposure_penalty = max(0, underexposed_ratio - 0.05) * 2
            
            # Combined lighting score
            lighting_score = (brightness_score * 0.4 + contrast_score * 0.6) - overexposure_penalty - underexposure_penalty
            lighting_score = max(0.0, min(1.0, lighting_score))
            
            return lighting_score
            
        except Exception as e:
            logger.error(f"Error calculating lighting quality: {e}")
            return 0.0
    
    def calculate_face_size_score(self, face_width: int, face_height: int) -> float:
        """
        Calculate face size score based on optimal size range
        
        Args:
            face_width: Width of face bounding box
            face_height: Height of face bounding box
            
        Returns:
            Normalized face size score (0-1)
        """
        try:
            # Use average of width and height
            avg_face_size = (face_width + face_height) / 2
            
            # Too small penalty
            if avg_face_size < self.min_face_size:
                return 0.0
            
            # Too large penalty
            if avg_face_size > self.max_face_size:
                return max(0.0, 1.0 - (avg_face_size - self.max_face_size) / 200)
            
            # Optimal size scoring
            if avg_face_size <= self.optimal_face_size:
                # Linear increase up to optimal size
                return avg_face_size / self.optimal_face_size
            else:
                # Gradual decrease after optimal size
                excess = avg_face_size - self.optimal_face_size
                max_excess = self.max_face_size - self.optimal_face_size
                return 1.0 - (excess / max_excess) * 0.3
            
        except Exception as e:
            logger.error(f"Error calculating face size score: {e}")
            return 0.0
    
    def calculate_face_position_score(self, image: np.ndarray, 
                                    face_location: Tuple[int, int, int, int]) -> float:
        """
        Calculate score based on face position in frame
        
        Args:
            image: Full image
            face_location: Face bounding box
            
        Returns:
            Position score (0-1)
        """
        try:
            height, width = image.shape[:2]
            top, right, bottom, left = face_location
            
            # Calculate face center
            face_center_x = (left + right) / 2
            face_center_y = (top + bottom) / 2
            
            # Calculate image center
            img_center_x = width / 2
            img_center_y = height / 2
            
            # Distance from center (normalized)
            distance_x = abs(face_center_x - img_center_x) / (width / 2)
            distance_y = abs(face_center_y - img_center_y) / (height / 2)
            
            # Combined distance score (closer to center is better)
            distance_score = 1.0 - math.sqrt(distance_x**2 + distance_y**2) / math.sqrt(2)
            
            # Ensure face is not too close to edges
            edge_margin = 0.1  # 10% margin from edges
            left_margin = left / width
            right_margin = (width - right) / width
            top_margin = top / height
            bottom_margin = (height - bottom) / height
            
            min_margin = min(left_margin, right_margin, top_margin, bottom_margin)
            edge_penalty = max(0, edge_margin - min_margin) * 2
            
            position_score = max(0.0, distance_score - edge_penalty)
            
            return position_score
            
        except Exception as e:
            logger.error(f"Error calculating face position score: {e}")
            return 0.5
    
    def detect_eyes_open(self, face_landmarks: Dict) -> float:
        """
        Detect if eyes are open using eye aspect ratio

        Args:
            face_landmarks: Facial landmarks dictionary

        Returns:
            Eyes open score (0-1)
        """
        try:
            if not FACE_RECOGNITION_AVAILABLE:
                return 0.7  # Default assumption when face_recognition not available

            if 'left_eye' not in face_landmarks or 'right_eye' not in face_landmarks:
                return 0.5  # Default if landmarks not available
            
            def eye_aspect_ratio(eye_points):
                # Calculate eye aspect ratio
                # Vertical distances
                A = np.linalg.norm(np.array(eye_points[1]) - np.array(eye_points[5]))
                B = np.linalg.norm(np.array(eye_points[2]) - np.array(eye_points[4]))
                # Horizontal distance
                C = np.linalg.norm(np.array(eye_points[0]) - np.array(eye_points[3]))
                
                return (A + B) / (2.0 * C)
            
            # Calculate EAR for both eyes
            left_ear = eye_aspect_ratio(face_landmarks['left_eye'])
            right_ear = eye_aspect_ratio(face_landmarks['right_eye'])
            
            # Average EAR
            avg_ear = (left_ear + right_ear) / 2.0
            
            # Convert to score (higher EAR = more open eyes)
            if avg_ear >= self.eye_aspect_ratio_threshold:
                return min(1.0, avg_ear / 0.35)  # Normalize to reasonable range
            else:
                return avg_ear / self.eye_aspect_ratio_threshold * 0.5
            
        except Exception as e:
            logger.error(f"Error detecting eyes open: {e}")
            return 0.5
    
    def detect_smile(self, face_landmarks: Dict) -> float:
        """
        Detect smile using mouth landmarks

        Args:
            face_landmarks: Facial landmarks dictionary

        Returns:
            Smile score (0-1)
        """
        try:
            if not FACE_RECOGNITION_AVAILABLE:
                return 0.6  # Default assumption when face_recognition not available

            if 'top_lip' not in face_landmarks or 'bottom_lip' not in face_landmarks:
                return 0.5  # Default if landmarks not available
            
            # Get mouth corner points
            mouth_left = face_landmarks['top_lip'][0]
            mouth_right = face_landmarks['top_lip'][6]
            mouth_top = face_landmarks['top_lip'][3]
            mouth_bottom = face_landmarks['bottom_lip'][9]
            
            # Calculate mouth width and height
            mouth_width = np.linalg.norm(np.array(mouth_right) - np.array(mouth_left))
            mouth_height = np.linalg.norm(np.array(mouth_bottom) - np.array(mouth_top))
            
            # Mouth aspect ratio (wider mouth often indicates smile)
            mouth_ratio = mouth_width / mouth_height if mouth_height > 0 else 0
            
            # Normalize to score
            smile_score = min(1.0, max(0.0, (mouth_ratio - 2.0) / 3.0))
            
            return smile_score
            
        except Exception as e:
            logger.error(f"Error detecting smile: {e}")
            return 0.5
    
    def compare_photo_quality(self, photo1_quality: Dict, photo2_quality: Dict) -> int:
        """
        Compare two photos and return which one is better
        
        Args:
            photo1_quality: Quality data for first photo
            photo2_quality: Quality data for second photo
            
        Returns:
            1 if photo1 is better, 2 if photo2 is better, 0 if equal
        """
        score1 = photo1_quality.get('overall_score', 0)
        score2 = photo2_quality.get('overall_score', 0)
        
        if score1 > score2:
            return 1
        elif score2 > score1:
            return 2
        else:
            return 0
    
    def is_acceptable_quality(self, quality_data: Dict, min_score: float = 0.4) -> bool:
        """
        Check if photo meets minimum quality requirements
        
        Args:
            quality_data: Quality assessment data
            min_score: Minimum acceptable overall score
            
        Returns:
            True if photo meets requirements
        """
        overall_score = quality_data.get('overall_score', 0)
        return overall_score >= min_score


# Global quality assessor instance
quality_assessor = PhotoQualityAssessor()
