import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

# Always saves db in the same folder as db.py — no more "where is the file?" confusion
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME  = os.path.join(BASE_DIR, "goal_system.db")
# ==============================
# CONNECT
# ==============================
def connect():
    return sqlite3.connect(DB_NAME)


# ==============================
# INIT DATABASE
# ==============================
def init_db():
    conn = connect()
    cur = conn.cursor()

    # USERS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    # GOALS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS goals (
            goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            target REAL,
            months INTEGER,
            saved REAL DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        )
    """)

    # INVESTMENTS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS investments (
            inv_id INTEGER PRIMARY KEY AUTOINCREMENT,
            goal_id INTEGER,
            type TEXT,
            amount REAL,
            months INTEGER,
            rate REAL,
            total_invested REAL,
            final_amount REAL,
            profit REAL,
            FOREIGN KEY(goal_id) REFERENCES goals(goal_id)
        )
    """)

    conn.commit()
    conn.close()


# ==============================
# USER AUTH (FLASK)
# ==============================
def register_user(name, email, password):
    conn = connect()
    cur = conn.cursor()

    hashed_password = generate_password_hash(password)

    try:
        cur.execute("""
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?)
        """, (name, email, hashed_password))

        conn.commit()
        return cur.lastrowid

    except sqlite3.IntegrityError:
        return None

    finally:
        conn.close()


def login_user(email, password):
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        SELECT * FROM users WHERE email=?
    """, (email,))

    user = cur.fetchone()
    conn.close()

    if user and check_password_hash(user[3], password):
        return user

    return None


# ==============================
# GOALS
# ==============================
def add_goal_db(user_id, name, target, months):
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO goals (user_id, name, target, months)
        VALUES (?, ?, ?, ?)
    """, (user_id, name, target, months))

    conn.commit()
    goal_id = cur.lastrowid
    conn.close()

    return goal_id


def get_goals(user_id):
    conn = connect()
    cur = conn.cursor()

    cur.execute("SELECT * FROM goals WHERE user_id=?", (user_id,))
    data = cur.fetchall()

    conn.close()
    return data


def update_savings(goal_id, amount):
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        UPDATE goals
        SET saved = saved + ?
        WHERE goal_id=?
    """, (amount, goal_id))

    conn.commit()
    conn.close()


# ==============================
# INVESTMENTS
# ==============================
def add_investment(goal_id, inv_type, amount, months, rate,
                   total_invested, final_amount, profit):

    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO investments 
        (goal_id, type, amount, months, rate,
         total_invested, final_amount, profit)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (goal_id, inv_type, amount, months, rate,
          total_invested, final_amount, profit))

    conn.commit()
    conn.close()


def get_investments(goal_id):
    conn = connect()
    cur = conn.cursor()

    cur.execute("SELECT * FROM investments WHERE goal_id=?", (goal_id,))
    data = cur.fetchall()

    conn.close()
    return data