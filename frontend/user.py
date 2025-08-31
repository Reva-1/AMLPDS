from flask_login import UserMixin
import sqlite3

class User(UserMixin):
    def __init__(self, id_, username, password, role):
        self.id = id_
        self.username = username
        self.password = password
        self.role = role

def get_user(username):
    conn = sqlite3.connect('backend/phishing.sqlite3')
    c = conn.cursor()
    c.execute('SELECT id, username, password, role FROM users WHERE username=?', (username,))
    row = c.fetchone()
    conn.close()
    if row:
        return User(*row)
    return None

def create_user(username, password, role='user'):
    print(f'Attempting to create user: {username}')
    try:
        conn = sqlite3.connect('backend/phishing.sqlite3')
        c = conn.cursor()
        c.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', (username, password, role))
        conn.commit()
        print('User created successfully')
    except Exception as e:
        print('Error in create_user:', e)
        raise
    finally:
        conn.close()