
import sqlite3
from pathlib import Path

# Database file location
DATABASE_FILE = Path(__file__).resolve().parent / "messages.db"


# Create the table
def create_table():

    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS offline_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient_id TEXT NOT NULL,
            sender_id TEXT NOT NULL,
            message_id TEXT NOT NULL,
            message_text TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


# Save an offline message
def save_message(recipient_id, sender_id, message_id, message_text):

    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO offline_messages
        (recipient_id, sender_id, message_id, message_text)
        VALUES (?, ?, ?, ?)
    """, (recipient_id, sender_id, message_id, message_text))

    connection.commit()
    connection.close()


# Get messages waiting for a client
def get_messages(recipient_id):

    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT sender_id, message_id, message_text
        FROM offline_messages
        WHERE recipient_id = ?
        ORDER BY id
    """, (recipient_id,))

    rows = cursor.fetchall()
    connection.close()

    messages = []

    for row in rows:
        messages.append({
            "sender": row[0],
            "id": row[1],
            "text": row[2]
        })

    return messages


# Delete a message after delivery confirmation
def delete_message(recipient_id, message_id):

    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM offline_messages
        WHERE recipient_id = ? AND message_id = ?
    """, (recipient_id, message_id))

    connection.commit()
    connection.close()
