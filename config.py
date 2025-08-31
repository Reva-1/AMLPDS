import os

# Base directory of the project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Absolute paths
MODEL_PATH = os.path.join(BASE_DIR, 'backend/saved_model')
DB_PATH = os.path.join(BASE_DIR, 'backend/phishing.sqlite3')
DATA_PATH = os.path.join(BASE_DIR, 'data/phishing_legitimate_sample.csv')
SECRET_KEY = 'your-secret-key'  # TODO: Change this in production!