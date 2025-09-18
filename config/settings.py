"""
Configuration and settings management for Magic Click Tool
Centralized configuration with environment variable support
"""

import os
import json
from typing import Dict, Any, Optional
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings
from loguru import logger


class CameraSettings(BaseSettings):
    """Camera configuration settings"""
    
    # Camera A (Capture) Settings
    camera_a_id: int = Field(0, description="Camera A device ID")
    camera_a_width: int = Field(1280, description="Camera A frame width")
    camera_a_height: int = Field(720, description="Camera A frame height")
    camera_a_fps: int = Field(30, description="Camera A frames per second")
    
    # Camera B (Recognition) Settings
    camera_b_id: int = Field(1, description="Camera B device ID")
    camera_b_width: int = Field(1280, description="Camera B frame width")
    camera_b_height: int = Field(720, description="Camera B frame height")
    camera_b_fps: int = Field(30, description="Camera B frames per second")
    
    class Config:
        env_prefix = "CAMERA_"


class FaceRecognitionSettings(BaseSettings):
    """Face recognition configuration settings"""
    
    # Face Detection
    face_detection_model: str = Field("hog", description="Face detection model: 'hog' or 'cnn'")
    min_face_size: int = Field(50, description="Minimum face size in pixels")
    num_jitters: int = Field(1, description="Number of jitters for face encoding")
    
    # Face Recognition
    recognition_threshold: float = Field(0.6, description="Face matching threshold (lower = more strict)")
    duplicate_threshold: float = Field(0.4, description="Duplicate person detection threshold")
    
    # Performance
    max_faces_per_frame: int = Field(10, description="Maximum faces to process per frame")
    
    class Config:
        env_prefix = "FACE_"


class CaptureSettings(BaseSettings):
    """Photo capture configuration settings"""
    
    # Capture Behavior
    capture_frames: int = Field(5, description="Number of frames to capture per person")
    capture_interval: float = Field(0.2, description="Interval between captures in seconds")
    min_quality_score: float = Field(0.4, description="Minimum quality score to save photo")
    
    # Quality Assessment Weights
    sharpness_weight: float = Field(0.25, description="Weight for sharpness in quality score")
    lighting_weight: float = Field(0.20, description="Weight for lighting in quality score")
    face_size_weight: float = Field(0.20, description="Weight for face size in quality score")
    eyes_open_weight: float = Field(0.15, description="Weight for eyes open in quality score")
    smile_weight: float = Field(0.10, description="Weight for smile in quality score")
    face_position_weight: float = Field(0.10, description="Weight for face position in quality score")
    
    # Photo Storage
    photos_directory: str = Field("data/photos", description="Directory to store captured photos")
    max_photos_per_session: int = Field(1000, description="Maximum photos per session")
    
    class Config:
        env_prefix = "CAPTURE_"


class DisplaySettings(BaseSettings):
    """Display configuration settings"""
    
    # Display Behavior
    display_duration: float = Field(5.0, description="How long to display matched photo in seconds")
    cooldown_period: float = Field(10.0, description="Minimum time between displays for same person")
    
    # Display Themes
    default_theme: str = Field("default", description="Default display theme")
    available_themes: list = Field(["default", "party", "elegant", "fun"], description="Available themes")
    
    # Animation Settings
    photo_animation_duration: float = Field(0.8, description="Photo appearance animation duration")
    message_delay: float = Field(0.5, description="Delay before showing message")
    info_delay: float = Field(0.8, description="Delay before showing photo info")
    
    # Fallback Content
    fallback_display_interval: float = Field(30.0, description="Interval to show fallback content")
    brand_message: str = Field("Magic Click - Creating Magical Moments", description="Brand message")
    welcome_message: str = Field("Step into the magic zone...", description="Welcome message")
    
    class Config:
        env_prefix = "DISPLAY_"


class SystemSettings(BaseSettings):
    """System-wide configuration settings"""
    
    # Server Settings
    host: str = Field("0.0.0.0", description="Server host")
    port: int = Field(8000, description="Server port")
    debug: bool = Field(False, description="Debug mode")
    
    # Database
    database_path: str = Field("data/magic_click.db", description="SQLite database path")
    
    # Logging
    log_level: str = Field("INFO", description="Logging level")
    log_file: str = Field("logs/magic_click.log", description="Log file path")
    log_rotation: str = Field("1 day", description="Log rotation interval")
    log_retention: str = Field("7 days", description="Log retention period")
    
    # Security
    cors_origins: list = Field(["*"], description="CORS allowed origins")
    max_upload_size: int = Field(10 * 1024 * 1024, description="Maximum upload size in bytes")
    
    # Performance
    max_concurrent_sessions: int = Field(1, description="Maximum concurrent sessions")
    cleanup_interval: int = Field(3600, description="Cleanup interval in seconds")
    
    class Config:
        env_prefix = "SYSTEM_"


class MagicClickConfig:
    """Main configuration manager"""
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize configuration"""
        self.config_file = config_file or "config/config.json"
        self.config_dir = Path(self.config_file).parent
        
        # Ensure config directory exists
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize settings
        self.camera = CameraSettings()
        self.face_recognition = FaceRecognitionSettings()
        self.capture = CaptureSettings()
        self.display = DisplaySettings()
        self.system = SystemSettings()
        
        # Load custom configuration if exists
        self.load_config()
        
        logger.info("Configuration initialized")
    
    def load_config(self):
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                
                # Update settings with loaded data
                self._update_settings(config_data)
                logger.info(f"Configuration loaded from {self.config_file}")
            else:
                logger.info("No configuration file found, using defaults")
                
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
    
    def save_config(self):
        """Save current configuration to file"""
        try:
            config_data = {
                "camera": self.camera.dict(),
                "face_recognition": self.face_recognition.dict(),
                "capture": self.capture.dict(),
                "display": self.display.dict(),
                "system": self.system.dict()
            }
            
            with open(self.config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            logger.info(f"Configuration saved to {self.config_file}")
            
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
    
    def _update_settings(self, config_data: Dict[str, Any]):
        """Update settings with loaded configuration data"""
        try:
            if "camera" in config_data:
                self.camera = CameraSettings(**config_data["camera"])
            
            if "face_recognition" in config_data:
                self.face_recognition = FaceRecognitionSettings(**config_data["face_recognition"])
            
            if "capture" in config_data:
                self.capture = CaptureSettings(**config_data["capture"])
            
            if "display" in config_data:
                self.display = DisplaySettings(**config_data["display"])
            
            if "system" in config_data:
                self.system = SystemSettings(**config_data["system"])
                
        except Exception as e:
            logger.error(f"Error updating settings: {e}")
    
    def update_setting(self, category: str, key: str, value: Any):
        """Update a specific setting"""
        try:
            if category == "camera":
                setattr(self.camera, key, value)
            elif category == "face_recognition":
                setattr(self.face_recognition, key, value)
            elif category == "capture":
                setattr(self.capture, key, value)
            elif category == "display":
                setattr(self.display, key, value)
            elif category == "system":
                setattr(self.system, key, value)
            else:
                raise ValueError(f"Unknown configuration category: {category}")
            
            logger.info(f"Setting updated: {category}.{key} = {value}")
            
        except Exception as e:
            logger.error(f"Error updating setting {category}.{key}: {e}")
    
    def get_setting(self, category: str, key: str) -> Any:
        """Get a specific setting value"""
        try:
            if category == "camera":
                return getattr(self.camera, key)
            elif category == "face_recognition":
                return getattr(self.face_recognition, key)
            elif category == "capture":
                return getattr(self.capture, key)
            elif category == "display":
                return getattr(self.display, key)
            elif category == "system":
                return getattr(self.system, key)
            else:
                raise ValueError(f"Unknown configuration category: {category}")
                
        except Exception as e:
            logger.error(f"Error getting setting {category}.{key}: {e}")
            return None
    
    def reset_to_defaults(self):
        """Reset all settings to defaults"""
        try:
            self.camera = CameraSettings()
            self.face_recognition = FaceRecognitionSettings()
            self.capture = CaptureSettings()
            self.display = DisplaySettings()
            self.system = SystemSettings()
            
            logger.info("Configuration reset to defaults")
            
        except Exception as e:
            logger.error(f"Error resetting configuration: {e}")
    
    def get_all_settings(self) -> Dict[str, Any]:
        """Get all settings as dictionary"""
        return {
            "camera": self.camera.dict(),
            "face_recognition": self.face_recognition.dict(),
            "capture": self.capture.dict(),
            "display": self.display.dict(),
            "system": self.system.dict()
        }
    
    def validate_settings(self) -> Dict[str, list]:
        """Validate all settings and return any errors"""
        errors = {
            "camera": [],
            "face_recognition": [],
            "capture": [],
            "display": [],
            "system": []
        }
        
        # Camera validation
        if self.camera.camera_a_id == self.camera.camera_b_id:
            errors["camera"].append("Camera A and B cannot use the same device ID")
        
        # Face recognition validation
        if not 0.1 <= self.face_recognition.recognition_threshold <= 1.0:
            errors["face_recognition"].append("Recognition threshold must be between 0.1 and 1.0")
        
        # Capture validation
        if self.capture.capture_frames < 1:
            errors["capture"].append("Capture frames must be at least 1")
        
        if not 0.1 <= self.capture.min_quality_score <= 1.0:
            errors["capture"].append("Minimum quality score must be between 0.1 and 1.0")
        
        # Display validation
        if self.display.display_duration < 1.0:
            errors["display"].append("Display duration must be at least 1 second")
        
        # System validation
        if not 1000 <= self.system.port <= 65535:
            errors["system"].append("Port must be between 1000 and 65535")
        
        return {k: v for k, v in errors.items() if v}  # Return only categories with errors
    
    def create_sample_config(self):
        """Create a sample configuration file"""
        sample_config = {
            "camera": {
                "camera_a_id": 0,
                "camera_b_id": 1,
                "camera_a_width": 1280,
                "camera_a_height": 720
            },
            "face_recognition": {
                "recognition_threshold": 0.6,
                "face_detection_model": "hog"
            },
            "capture": {
                "capture_frames": 5,
                "min_quality_score": 0.4
            },
            "display": {
                "display_duration": 5.0,
                "default_theme": "default"
            },
            "system": {
                "host": "0.0.0.0",
                "port": 8000,
                "debug": false
            }
        }
        
        sample_file = self.config_dir / "config.sample.json"
        with open(sample_file, 'w') as f:
            json.dump(sample_config, f, indent=2)
        
        logger.info(f"Sample configuration created: {sample_file}")


# Global configuration instance
config = MagicClickConfig()


# Convenience functions
def get_camera_settings() -> CameraSettings:
    """Get camera settings"""
    return config.camera

def get_face_recognition_settings() -> FaceRecognitionSettings:
    """Get face recognition settings"""
    return config.face_recognition

def get_capture_settings() -> CaptureSettings:
    """Get capture settings"""
    return config.capture

def get_display_settings() -> DisplaySettings:
    """Get display settings"""
    return config.display

def get_system_settings() -> SystemSettings:
    """Get system settings"""
    return config.system

def save_config():
    """Save configuration to file"""
    config.save_config()

def reload_config():
    """Reload configuration from file"""
    config.load_config()


if __name__ == "__main__":
    # Create sample configuration when run directly
    config.create_sample_config()
    print("Sample configuration created in config/config.sample.json")
