import sqlite3


def get_connection():
    conn = sqlite3.connect("movies.db")   
    conn.row_factory = sqlite3.Row        
    return conn


def create_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            movie_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            director TEXT NOT NULL,
            genre TEXT NOT NULL,
            duration INTEGER NOT NULL,
            rating REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()