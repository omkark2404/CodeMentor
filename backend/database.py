import sqlite3
import json

conn = sqlite3.connect('codementor.db', check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)''')
cursor.execute('''CREATE TABLE IF NOT EXISTS analyses (id INTEGER PRIMARY KEY, user_id INTEGER, code TEXT, language TEXT, results TEXT)''')
cursor.execute('''CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY, user_id INTEGER, analysis_id INTEGER, feedback TEXT, rating INTEGER)''')
conn.commit()

def create_user(username, hashed_pw):
    try:
        cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_pw))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def get_user(username):
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    row = cursor.fetchone()
    if row:
        return {'id': row[0], 'username': row[1], 'password': row[2]}
    return None

def save_analysis(user_id, code, language, results):
    cursor.execute('INSERT INTO analyses (user_id, code, language, results) VALUES (?, ?, ?, ?)', (user_id, code, language, json.dumps(results)))
    conn.commit()
    return cursor.lastrowid

def get_history(user_id):
    cursor.execute('SELECT * FROM analyses WHERE user_id = ? ORDER BY id DESC', (user_id,))
    return [{"id": row[0], "code": row[2], "language": row[3], "results": json.loads(row[4])} for row in cursor.fetchall()]

def save_feedback(user_id, analysis_id, feedback, rating):
    cursor.execute('INSERT INTO feedback (user_id, analysis_id, feedback, rating) VALUES (?, ?, ?, ?)', (user_id, analysis_id, feedback, rating))
    conn.commit()


