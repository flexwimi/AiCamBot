import config
import time
import logging
import sqlite3
import os
from pathlib import Path
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackContext, ContextTypes
from createDB import init_db

load_dotenv()

TOKEN = config.TOKEN

# Database file name
DB_NAME = 'users.db'

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()
conn.execute("PRAGMA journal_mode=WAL")  # Enable WAL mode




# Logging configuration
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.CRITICAL
)
logger = logging.getLogger(__name__)

LAST_PHOTO_ID = 0
last_sent_species = None

DB_NAME = 'users.db'
conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()
conn.execute("PRAGMA journal_mode=WAL")  # Enable WAL mode

def clear_photos_table():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        # Delete all records from the photos table
        cursor.execute("DELETE FROM photos;")
        # Reset autoincrement counter (optional)
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='photos';")
        conn.commit()
        print("Photos table cleared!")
    except sqlite3.Error as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()


def add_user(user_id: int, username: str):
    """Adding a user to the database"""
    # Insert the user, ignoring duplicates
    cursor.execute('''INSERT OR IGNORE INTO users (user_id, username) 
                     VALUES (?, ?)''', (user_id, username))
    conn.commit()


def insert_test_photo():
    # Database connection
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print("Tables in the database:", tables)  # Should output [('photos',), ...]

    try:
        # Read photo in binary mode
        with open('/home/prom/PycharmProjects/pythonProject1/camerabot/Без названия.jpeg', "rb") as f:
            photo_data = f.read()

        # Insert data into the table
        cursor.execute('''
            INSERT INTO photos (photo_data)
            VALUES (?)
        ''', (photo_data,))
        conn.commit()
        print("Photo successfully added to the database!")

    except FileNotFoundError:
        print(f"Error: file Elephant_near_ndutu.jpg not found!")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()


def get_users():
    """Getting a list of all users"""
    cursor.execute('SELECT user_id FROM users')
    users = [row[0] for row in cursor.fetchall()]
    conn.close()
    return users


async def start(update: Update, context):
    """Handler for the /start command"""
    user = update.effective_user
    add_user(user.id, user.username)
    cursor.execute('''
            INSERT OR IGNORE INTO users (user_id, chat_id, username)
            VALUES (?, ?, ?)
        ''', (user.id, update.message.chat_id, user.username))
    conn.commit()
    chat_id = update.effective_chat.id
    await update.message.reply_text(f'Hello, {user.first_name}! You have been registered in the database and for the mailing list.')
    context.job_queue.run_repeating(scheduled_last_photo, interval=5.0, first=0.0, data={'chat_id': chat_id})


async def send_last_photo(chat_id, context: ContextTypes.DEFAULT_TYPE):
    global last_sent_species  # Use a global variable

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT photo_data, species
        FROM photos
        ORDER BY timestamp DESC
        LIMIT 1
    ''')

    result = cursor.fetchone()
    if result:
        photo_data, species = result

        # If current recognition matches previous one, don't send
        if species == last_sent_species:
            print(f"Repeated detection of {species}, notification not sent.")
        else:
            caption = f"{species}"
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=bytes(photo_data),
                caption=caption
            )
            last_sent_species = species  # Update the last sent

    clear_photos_table()  # Clear the database
    cursor.close()
    conn.close()

async def get_last_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manual request for the last photo"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT photo_data 
        FROM photos 
        ORDER BY timestamp DESC 
        LIMIT 1
    ''')

    chat_id = update.effective_chat.id
    await send_last_photo(chat_id, context)

    cursor.close()
    conn.close()


async def scheduled_last_photo(context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    chat_id = context.job.data['chat_id']
    print(f"Task executing for chat_id: {chat_id}")
    await send_last_photo(chat_id, context)

    cursor.close()
    conn.close()


def main():
    """Starting the bot"""
    # Database initialization
    init_db()
    # Get the dispatcher to register handlers
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("get_last_photo", get_last_photo))
    app.run_polling()
    conn.close()


if __name__ == '__main__':
    main()
