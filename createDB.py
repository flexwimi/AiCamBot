import sqlite3

# Database file name
DB_NAME = 'users.db'

def init_db():
    """Initializes the SQLite database and creates necessary tables."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Enable Write-Ahead Logging for better concurrency
    conn.execute("PRAGMA journal_mode=WAL")
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS users
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      user_id INTEGER UNIQUE,
                      chat_id INTEGER UNIQUE,
                      username TEXT)''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS photos (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               photo_data BLOB NOT NULL,
               timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
               species TEXT
           )
       ''')
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()