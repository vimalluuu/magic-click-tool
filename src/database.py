"""
Database module for Magic Click Tool
Handles SQLite operations for storing photos and face embeddings
"""

import sqlite3
import numpy as np
import json
import os
from datetime import datetime
from typing import Optional, List, Tuple
from loguru import logger
import pickle


class MagicClickDatabase:
    def __init__(self, db_path: str = "data/magic_click.db"):
        """Initialize database connection and create tables if needed"""
        self.db_path = db_path
        self.ensure_data_directory()
        self.init_database()
    
    def ensure_data_directory(self):
        """Ensure the data directory exists"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def init_database(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create photos table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS photos (
                    photo_id TEXT PRIMARY KEY,
                    image_path TEXT NOT NULL,
                    face_embedding BLOB NOT NULL,
                    capture_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    quality_score REAL NOT NULL,
                    session_id TEXT NOT NULL,
                    camera_id TEXT DEFAULT 'camera_a',
                    is_displayed BOOLEAN DEFAULT FALSE,
                    display_count INTEGER DEFAULT 0
                )
            ''')
            
            # Create sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    end_time DATETIME,
                    status TEXT DEFAULT 'active',
                    photos_count INTEGER DEFAULT 0
                )
            ''')
            
            # Create index for faster face matching
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_session_active
                ON photos(session_id)
            ''')

            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_sessions_status
                ON sessions(status)
            ''')
            
            conn.commit()
            logger.info("Database initialized successfully")
    
    def save_photo(self, photo_id: str, image_path: str, face_embedding: np.ndarray, 
                   quality_score: float, session_id: str, camera_id: str = 'camera_a') -> bool:
        """Save a photo with its face embedding to the database"""
        try:
            # Serialize the face embedding
            embedding_blob = pickle.dumps(face_embedding)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO photos (photo_id, image_path, face_embedding, 
                                      quality_score, session_id, camera_id)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (photo_id, image_path, embedding_blob, quality_score, session_id, camera_id))
                
                # Update session photo count
                cursor.execute('''
                    UPDATE sessions 
                    SET photos_count = photos_count + 1 
                    WHERE session_id = ?
                ''', (session_id,))
                
                conn.commit()
                logger.info(f"Photo saved: {photo_id} with quality score {quality_score}")
                return True
                
        except Exception as e:
            logger.error(f"Error saving photo {photo_id}: {e}")
            return False
    
    def find_match(self, face_embedding: np.ndarray, session_id: str, 
                   threshold: float = 0.6) -> Optional[dict]:
        """Find matching face in the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT photo_id, image_path, face_embedding, quality_score, 
                           capture_timestamp, display_count
                    FROM photos 
                    WHERE session_id = ?
                    ORDER BY quality_score DESC
                ''', (session_id,))
                
                results = cursor.fetchall()
                
                best_match = None
                best_distance = float('inf')
                
                for row in results:
                    photo_id, image_path, embedding_blob, quality_score, timestamp, display_count = row
                    
                    # Deserialize the stored embedding
                    stored_embedding = pickle.loads(embedding_blob)
                    
                    # Calculate face distance (lower is better)
                    distance = np.linalg.norm(face_embedding - stored_embedding)
                    
                    if distance < threshold and distance < best_distance:
                        best_distance = distance
                        best_match = {
                            'photo_id': photo_id,
                            'image_path': image_path,
                            'quality_score': quality_score,
                            'capture_timestamp': timestamp,
                            'distance': distance,
                            'display_count': display_count
                        }
                
                if best_match:
                    # Update display count
                    self.update_display_count(best_match['photo_id'])
                    logger.info(f"Match found: {best_match['photo_id']} with distance {best_distance}")
                
                return best_match
                
        except Exception as e:
            logger.error(f"Error finding match: {e}")
            return None
    
    def update_display_count(self, photo_id: str):
        """Update the display count for a photo"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE photos 
                    SET display_count = display_count + 1, is_displayed = TRUE
                    WHERE photo_id = ?
                ''', (photo_id,))
                conn.commit()
        except Exception as e:
            logger.error(f"Error updating display count for {photo_id}: {e}")
    
    def create_session(self, session_id: str) -> bool:
        """Create a new session"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO sessions (session_id, status)
                    VALUES (?, 'active')
                ''', (session_id,))
                conn.commit()
                logger.info(f"Session created: {session_id}")
                return True
        except Exception as e:
            logger.error(f"Error creating session {session_id}: {e}")
            return False
    
    def end_session(self, session_id: str) -> bool:
        """End a session"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE sessions 
                    SET status = 'ended', end_time = CURRENT_TIMESTAMP
                    WHERE session_id = ?
                ''', (session_id,))
                conn.commit()
                logger.info(f"Session ended: {session_id}")
                return True
        except Exception as e:
            logger.error(f"Error ending session {session_id}: {e}")
            return False
    
    def clear_session(self, session_id: str) -> bool:
        """Clear all photos from a session"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get image paths to delete files
                cursor.execute('SELECT image_path FROM photos WHERE session_id = ?', (session_id,))
                image_paths = cursor.fetchall()
                
                # Delete photo records
                cursor.execute('DELETE FROM photos WHERE session_id = ?', (session_id,))
                
                # Delete session record
                cursor.execute('DELETE FROM sessions WHERE session_id = ?', (session_id,))
                
                conn.commit()
                
                # Delete image files
                for (image_path,) in image_paths:
                    try:
                        if os.path.exists(image_path):
                            os.remove(image_path)
                    except Exception as e:
                        logger.warning(f"Could not delete image file {image_path}: {e}")
                
                logger.info(f"Session cleared: {session_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error clearing session {session_id}: {e}")
            return False
    
    def get_session_stats(self, session_id: str) -> dict:
        """Get statistics for a session"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT COUNT(*) as total_photos,
                           AVG(quality_score) as avg_quality,
                           SUM(display_count) as total_displays,
                           COUNT(CASE WHEN is_displayed = TRUE THEN 1 END) as displayed_photos
                    FROM photos 
                    WHERE session_id = ?
                ''', (session_id,))
                
                result = cursor.fetchone()
                
                return {
                    'session_id': session_id,
                    'total_photos': result[0] or 0,
                    'avg_quality': round(result[1] or 0, 2),
                    'total_displays': result[2] or 0,
                    'displayed_photos': result[3] or 0
                }
                
        except Exception as e:
            logger.error(f"Error getting session stats for {session_id}: {e}")
            return {}
    
    def get_active_sessions(self) -> List[str]:
        """Get list of active session IDs"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT session_id FROM sessions WHERE status = "active"')
                return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error getting active sessions: {e}")
            return []
    
    def close(self):
        """Close database connection"""
        logger.info("Database connection closed")


# Singleton instance
db = MagicClickDatabase()
