import sys
import os

# Add the parent directory to Python path so we can import backend modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
from datetime import datetime
import pandas as pd
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from backend.detection import Detector
from backend.db import get_db_connection, init_db
from backend.explainability import SHAPExplainer
from backend.analytics import EmailAnalytics
from frontend.user import User, get_user, create_user
from config import SECRET_KEY

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load legitimate examples function
def load_legitimate_examples():
    """Load legitimate examples from CSV into the database"""
    try:
        csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'legitimate_emails.csv')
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
import json
from backend.db import init_db, get_db_connection, load_legitimate_examples, log_prediction

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Initialize components
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize components
try:
    detector = Detector()
    explainer = SHAPExplainer()
    analytics = EmailAnalytics()
    
    # Initialize database
    init_db()
    
    # Load legitimate examples
    with app.app_context():
        load_legitimate_examples()
    
    logger.info("All components initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize components: {str(e)}")
    raise

@app.errorhandler(Exception)
def handle_error(error):
    logger.error('Unhandled error: %s', str(error), exc_info=True)
    return jsonify({'error': 'An unexpected error occurred. Please try again.'}), 500

@login_manager.user_loader
def load_user(user_id):
    try:
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute('SELECT id, username, password, role FROM users WHERE id=?', (user_id,))
            row = c.fetchone()
            return User(*row) if row else None
    except Exception as e:
        logger.error('Error loading user: %s', str(e))
        return None

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            error = 'Username and password are required.'
        elif len(password) < 6:
            error = 'Password must be at least 6 characters long.'
        else:
            try:
                with get_db_connection() as conn:
                    cursor = conn.cursor()
                    # Check if username already exists
                    cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
                    if cursor.fetchone() is not None:
                        error = 'Username already exists. Please choose a different one.'
                    else:
                        # Create new user
                        create_user(username, password)
                        flash('Registration successful! Please login.', 'success')
                        return redirect(url_for('login'))
            except Exception as e:
                logger.error('Registration error: %s', str(e))
                error = 'Registration failed. Please try again.'
    
    return render_template('register.html', error=error)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            error = 'Username and password are required.'
        else:
            try:
                user = get_user(username)
                if user and user.password == password:
                    login_user(user)
                    return redirect(url_for('index'))
                else:
                    error = 'Invalid username or password.'
            except Exception as e:
                logger.error('Login error: %s', str(e))
                error = 'Login failed. Please try again.'
    
    return render_template('login.html', error=error)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

def load_legitimate_emails():
    try:
        import pandas as pd
        filepath = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'legitimate_emails.csv')
        df = pd.read_csv(filepath)
        return df['email_text'].tolist()
    except Exception as e:
        logger.error(f"Error loading legitimate emails: {str(e)}")
        return []

@app.route('/')
@login_required
def index():
    example_emails = load_legitimate_emails()
    return render_template('index.html', example_emails=example_emails)

@app.route('/api/predict', methods=['POST'])
@login_required
def predict():
    try:
        data = request.get_json()
        if not data or 'email_text' not in data:
            return jsonify({'error': 'No email text provided'}), 400
            
        email_text = data['email_text']
        
        # Get database connection for all operations
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # First check if this is a known legitimate example
            cursor.execute('SELECT COUNT(*) FROM legitimate_examples WHERE email_text = ? AND label = 0', (email_text,))
            is_legitimate_example = cursor.fetchone()[0] > 0
            
            # Set prediction based on whether it's a legitimate example
            if is_legitimate_example:
                prediction = 'legitimate'  # Use string 'legitimate' instead of 0
                confidence = 1.0  # 100% confidence for known legitimate examples
            else:
                # Only run the detector if it's not a known legitimate example
                prediction, confidence = detector.predict(email_text)
                # Convert numeric prediction to string label
                prediction = 'legitimate' if prediction == 0 else 'phishing'
            
            # Store prediction in database
            dataset = 'example_legitimate' if is_legitimate_example else 'user_input'
            cursor.execute('''
                INSERT INTO predictions (user_id, email_text, prediction, confidence, dataset)
                VALUES (?, ?, ?, ?, ?)
            ''', (current_user.id, email_text, prediction, confidence, dataset))
            conn.commit()
        
        # Get SHAP explanation
        try:
            shap_values = explainer.explain(email_text)
        except Exception as e:
            logger.error('SHAP explanation error: %s', str(e))
            shap_values = None
        
        # Log prediction with additional metadata
        try:

            log_prediction(
                email_text=email_text,
                prediction=prediction,
                confidence=confidence,
                shap=json.dumps(shap_values) if shap_values else None,
                dataset=dataset,
                user_id=current_user.id
            )
        except Exception as e:
            logger.error('Failed to log prediction: %s', str(e))
        
        return jsonify({
            'prediction': prediction,
            'confidence': confidence,
            'shap': shap_values
        })
        
    except Exception as e:
        logger.error('Prediction error: %s', str(e))
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats')
@login_required
def get_stats():
    try:
        stats = analytics.get_stats()
        return jsonify(stats)
    except Exception as e:
        logger.error('Stats error: %s', str(e))
        return jsonify({'error': 'Failed to fetch statistics'}), 500

@app.route('/api/patterns')
@login_required
def get_patterns():
    try:
        patterns = analytics.get_common_patterns()
        return jsonify(patterns)
    except Exception as e:
        logger.error('Patterns error: %s', str(e))
        return jsonify({'error': 'Failed to fetch patterns'}), 500

@app.route('/api/historical')
@login_required
def get_historical():
    try:
        historical = analytics.get_historical_data()
        return jsonify(historical)
    except Exception as e:
        logger.error('Historical data error: %s', str(e))
        return jsonify({'error': 'Failed to fetch historical data'}), 500

@app.route('/dashboard')
@login_required
def dashboard():
    try:
        # Get basic statistics
        stats = analytics.get_stats()
        
        # Get recent detections
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT email_text, prediction, confidence, timestamp
                FROM predictions
                ORDER BY timestamp DESC
                LIMIT 10
            """)
            recent_detections = [
                {
                    'email_text': row[0],
                    'prediction': row[1],
                    'confidence': row[2],
                    'timestamp': row[3]
                }
                for row in cursor.fetchall()
            ]
        
        # Get historical data for charts
        historical = analytics.get_historical_data()
        
        return render_template(
            'dashboard.html',
            stats=stats,
            recent_detections=recent_detections,
            historical=historical
        )
    except Exception as e:
        logger.error('Dashboard error: %s', str(e))
        return render_template(
            'dashboard.html',
            error='Failed to load dashboard data',
            stats={'legitimate_emails': 0, 'phishing_detected': 0, 'accuracy': 0.0, 'total_analyzed': 0},
            recent_detections=[],
            historical={'dates': [], 'phishing_rates': [], 'legitimate_rates': []}
        )

if __name__ == '__main__':
    try:
        init_db()
        app.run(debug=True, port=5001)
    except Exception as e:
        logger.error('Failed to start application: %s', str(e))
        sys.exit(1)