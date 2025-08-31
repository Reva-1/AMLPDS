import sqlite3
import logging
from contextlib import contextmanager
from config import DB_PATH

logger = logging.getLogger(__name__)

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        yield conn
    except sqlite3.Error as e:
        logger.error('Database error: %s', str(e))
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

def init_db():
    """Initialize the database with required tables"""
    try:
        with get_db_connection() as conn:
            c = conn.cursor()
            
            # Create predictions table
            c.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_text TEXT NOT NULL,
                    prediction TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    shap TEXT,
                    dataset TEXT,
                    user_id INTEGER,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            # Create users table
            c.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    password TEXT,
                    role TEXT
                )
            ''')
            
            # Create legitimate examples table
            c.execute('''
                CREATE TABLE IF NOT EXISTS legitimate_examples (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_text TEXT NOT NULL,
                    label INTEGER NOT NULL,
                    category TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Add indexes for better performance
            c.execute('CREATE INDEX IF NOT EXISTS idx_predictions_user ON predictions(user_id)')
            c.execute('CREATE INDEX IF NOT EXISTS idx_predictions_timestamp ON predictions(timestamp)')
            c.execute('CREATE INDEX IF NOT EXISTS idx_legitimate_examples_label ON legitimate_examples(label)')
            
            conn.commit()
            logger.info('Database initialized successfully')
            
    except sqlite3.Error as e:
        logger.error('Failed to initialize database: %s', str(e))
        raise

def log_prediction(email_text, prediction, confidence, shap, dataset, user_id):
    """Log a prediction to the database"""
    try:
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute('''
                INSERT INTO predictions 
                (email_text, prediction, confidence, shap, dataset, user_id) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (email_text, prediction, confidence, shap, dataset, user_id))
            conn.commit()
            logger.debug('Prediction logged successfully')
    except sqlite3.Error as e:
        logger.error('Failed to log prediction: %s', str(e))
        raise

def load_legitimate_examples():
    """Load legitimate examples from CSV into the database"""
    try:
        import pandas as pd
        import os
        
        csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'legitimate_emails.csv')
        df = pd.read_csv(csv_path)
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Clear existing examples
            cursor.execute('DELETE FROM legitimate_examples')
            
            # Insert new examples
            for _, row in df.iterrows():
                cursor.execute(
                    'INSERT INTO legitimate_examples (email_text, label) VALUES (?, ?)',
                    (row['email_text'], row['label'])
                )
            
            conn.commit()
            logger.info(f'Loaded {len(df)} legitimate examples into database')
            
    except Exception as e:
        logger.error(f'Error loading legitimate examples: {str(e)}')
        raise