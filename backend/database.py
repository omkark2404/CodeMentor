import sqlite3
import json
import threading
import time
import logging
from contextlib import contextmanager
from datetime import datetime
import os

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path='codementor.db', max_connections=20):
        self.db_path = db_path
        self.max_connections = max_connections
        self._local = threading.local()
        self._lock = threading.Lock()
        self._connections = []
        self._initialize_db()
        
    def _get_connection(self):
        if not hasattr(self._local, 'connection'):
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute('PRAGMA foreign_keys = ON')
            conn.execute('PRAGMA journal_mode = WAL')
            self._local.connection = conn
        return self._local.connection
    
    @contextmanager
    def get_db_connection(self):
        conn = self._get_connection()
        try:
            yield conn
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        else:
            conn.commit()
    
    def _initialize_db(self):
        """Initialize database with proper schema and indexes"""
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Users table with enhanced fields
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    email TEXT UNIQUE,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    last_login DATETIME,
                    is_active BOOLEAN DEFAULT 1,
                    preferences TEXT DEFAULT '{}'
                )
            ''')
            
            # Analyses table with enhanced metadata
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    code TEXT NOT NULL,
                    language TEXT NOT NULL,
                    results TEXT NOT NULL,
                    execution_time REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    code_hash TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            ''')
            
            # Feedback table with enhanced fields
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    analysis_id INTEGER NOT NULL,
                    feedback TEXT,
                    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                    FOREIGN KEY (analysis_id) REFERENCES analyses (id) ON DELETE CASCADE
                )
            ''')
            
            # Analytics table for usage tracking
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    event_type TEXT NOT NULL,
                    event_data TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
                )
            ''')
            
            # Create indexes for better performance
            indexes = [
                'CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)',
                'CREATE INDEX IF NOT EXISTS idx_analyses_user_id ON analyses(user_id)',
                'CREATE INDEX IF NOT EXISTS idx_analyses_created_at ON analyses(created_at)',
                'CREATE INDEX IF NOT EXISTS idx_feedback_analysis_id ON feedback(analysis_id)',
                'CREATE INDEX IF NOT EXISTS idx_analytics_user_id ON analytics(user_id)',
                'CREATE INDEX IF NOT EXISTS idx_analytics_event_type ON analytics(event_type)'
            ]
            
            for index_sql in indexes:
                cursor.execute(index_sql)

    def check_connection(self):
        """Health check for database connection"""
        try:
            with self.get_db_connection() as conn:
                conn.execute('SELECT 1')
                return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
    
    def create_user(self, username, hashed_password, email=None):
        """Create a new user with enhanced validation"""
        try:
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'INSERT INTO users (username, password, email) VALUES (?, ?, ?)',
                    (username, hashed_password, email)
                )
                user_id = cursor.lastrowid
                
                # Log user creation
                self.log_analytics(user_id, 'user_created', {'username': username})
                return user_id
                
        except sqlite3.IntegrityError as e:
            if 'username' in str(e):
                raise ValueError("Username already exists")
            elif 'email' in str(e):
                raise ValueError("Email already exists")
            else:
                raise ValueError("User creation failed")
    
    def get_user(self, username):
        """Get user by username with enhanced data"""
        try:
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'SELECT * FROM users WHERE username = ? AND is_active = 1',
                    (username,)
                )
                row = cursor.fetchone()
                
                if row:
                    # Update last login
                    cursor.execute(
                        'UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?',
                        (row['id'],)
                    )
                    
                    return dict(row)
                return None
                
        except Exception as e:
            logger.error(f"Error getting user {username}: {e}")
            return None
    
    def save_analysis(self, user_id, code, language, results, execution_time=None):
        """Save code analysis with enhanced metadata"""
        try:
            import hashlib
            code_hash = hashlib.md5(code.encode()).hexdigest()
            
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    '''INSERT INTO analyses 
                       (user_id, code, language, results, execution_time, code_hash) 
                       VALUES (?, ?, ?, ?, ?, ?)''',
                    (user_id, code, language, json.dumps(results), execution_time, code_hash)
                )
                analysis_id = cursor.lastrowid
                
                # Log analytics
                self.log_analytics(user_id, 'code_analyzed', {
                    'language': language,
                    'code_length': len(code),
                    'analysis_id': analysis_id
                })
                
                return analysis_id
                
        except Exception as e:
            logger.error(f"Error saving analysis: {e}")
            raise
    
    def get_history_paginated(self, user_id, page=1, limit=10):
        """Get user's analysis history with pagination"""
        try:
            offset = (page - 1) * limit
            
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Get total count
                cursor.execute(
                    'SELECT COUNT(*) as total FROM analyses WHERE user_id = ?',
                    (user_id,)
                )
                total = cursor.fetchone()['total']
                
                # Get paginated results
                cursor.execute(
                    '''SELECT id, code, language, results, created_at, execution_time 
                       FROM analyses WHERE user_id = ? 
                       ORDER BY created_at DESC LIMIT ? OFFSET ?''',
                    (user_id, limit, offset)
                )
                
                analyses = []
                for row in cursor.fetchall():
                    analysis = dict(row)
                    analysis['results'] = json.loads(analysis['results'])
                    analyses.append(analysis)
                
                return {
                    'analyses': analyses,
                    'pagination': {
                        'page': page,
                        'limit': limit,
                        'total': total,
                        'pages': (total + limit - 1) // limit
                    }
                }
                
        except Exception as e:
            logger.error(f"Error getting history for user {user_id}: {e}")
            return {'analyses': [], 'pagination': {'page': 1, 'limit': limit, 'total': 0, 'pages': 0}}
    
    def save_feedback(self, user_id, analysis_id, feedback_text, rating):
        """Save user feedback with validation"""
        try:
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Check if analysis exists and belongs to user
                cursor.execute(
                    'SELECT id FROM analyses WHERE id = ? AND user_id = ?',
                    (analysis_id, user_id)
                )
                
                if not cursor.fetchone():
                    raise ValueError("Analysis not found or unauthorized")
                
                cursor.execute(
                    '''INSERT OR REPLACE INTO feedback 
                       (user_id, analysis_id, feedback, rating) 
                       VALUES (?, ?, ?, ?)''',
                    (user_id, analysis_id, feedback_text, rating)
                )
                
                # Log analytics
                self.log_analytics(user_id, 'feedback_given', {
                    'analysis_id': analysis_id,
                    'rating': rating
                })
                
        except Exception as e:
            logger.error(f"Error saving feedback: {e}")
            raise
    
    def log_analytics(self, user_id, event_type, event_data=None):
        """Log analytics events"""
        try:
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'INSERT INTO analytics (user_id, event_type, event_data) VALUES (?, ?, ?)',
                    (user_id, event_type, json.dumps(event_data) if event_data else None)
                )
        except Exception as e:
            logger.error(f"Error logging analytics: {e}")
    
    def get_user_stats(self, user_id):
        """Get user statistics"""
        try:
            with self.get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Get analysis count by language
                cursor.execute(
                    '''SELECT language, COUNT(*) as count 
                       FROM analyses WHERE user_id = ? 
                       GROUP BY language''',
                    (user_id,)
                )
                language_stats = dict(cursor.fetchall())
                
                # Get total analyses
                cursor.execute(
                    'SELECT COUNT(*) as total FROM analyses WHERE user_id = ?',
                    (user_id,)
                )
                total_analyses = cursor.fetchone()['total']
                
                # Get average rating
                cursor.execute(
                    '''SELECT AVG(rating) as avg_rating 
                       FROM feedback WHERE user_id = ? AND rating IS NOT NULL''',
                    (user_id,)
                )
                avg_rating = cursor.fetchone()['avg_rating'] or 0
                
                return {
                    'total_analyses': total_analyses,
                    'language_distribution': language_stats,
                    'average_rating': round(avg_rating, 2)
                }
                
        except Exception as e:
            logger.error(f"Error getting user stats: {e}")
            return {}

# Global database manager instance
db_manager = DatabaseManager()

# Legacy function wrappers for compatibility
def create_user(username, hashed_password):
    return db_manager.create_user(username, hashed_password)

def get_user(username):
    return db_manager.get_user(username)

def save_analysis(user_id, code, language, results):
    return db_manager.save_analysis(user_id, code, language, results)

def get_history(user_id):
    return db_manager.get_history_paginated(user_id, limit=50)['analyses']

def get_history_paginated(user_id, page=1, limit=10):
    return db_manager.get_history_paginated(user_id, page, limit)

def save_feedback(user_id, analysis_id, feedback, rating):
    return db_manager.save_feedback(user_id, analysis_id, feedback, rating)

def check_connection():
    return db_manager.check_connection()


