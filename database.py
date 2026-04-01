import sqlite3

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    # User table stores phone, name, and join status
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            full_name TEXT,
            phone_number TEXT,
            joined BOOLEAN DEFAULT 0,
            is_approved BOOLEAN DEFAULT 0
        )
    """)
    # Logs table for message history
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS message_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_user(user_id, name, phone):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("REPLACE INTO users (user_id, full_name, phone_number) VALUES (?, ?, ?)", (user_id, name, phone))
    conn.commit()
    conn.close()

def update_subscription(user_id, joined):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET joined = ? WHERE user_id = ?", (joined, user_id))
    conn.commit()
    conn.close()

def is_registered(user_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT full_name FROM users WHERE user_id = ?", (user_id,))
    res = cursor.fetchone()
    conn.close()
    return res is not None

def approve_user(user_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_approved = 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

def revoke_approval(user_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_approved = 0 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

def check_approval(user_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT is_approved FROM users WHERE user_id = ?", (user_id,))
    res = cursor.fetchone()
    conn.close()
    return res[0] if res else 0

def log_message(user_id, username, message):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO message_logs (user_id, username, message) VALUES (?, ?, ?)", (user_id, username, message))
    conn.commit()
    conn.close()

def get_all_logs():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM message_logs ORDER BY timestamp DESC LIMIT 50")
    logs = cursor.fetchall()
    conn.close()
    return logs

def get_unapproved_users():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, full_name FROM users WHERE is_approved = 0 AND full_name IS NOT NULL LIMIT 10")
    users = cursor.fetchall()
    conn.close()
    return users
