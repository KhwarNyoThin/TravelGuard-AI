
import sqlite3
import json

from contextlib import contextmanager
from pathlib import Path
from datetime import datetime
from uuid import uuid4


DB_PATH = (
    Path(__file__).resolve().parent
    / "travelguard.db"
)


@contextmanager
def get_connection():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    try:
        with connection:
            yield connection
    finally:
        connection.close()


# -----------------------------------
# Initialize database
# -----------------------------------

def initialize_database():

    with get_connection() as conn:

        conn.executescript("""
            CREATE TABLE IF NOT EXISTS conversations (
                chat_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,

                FOREIGN KEY (chat_id)
                    REFERENCES conversations(chat_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS travel_states (
                chat_id TEXT PRIMARY KEY,
                travel_request TEXT,
                current_itinerary TEXT,
                proposed_itinerary TEXT,
                proposed_request TEXT,
                itinerary_history TEXT,
                validation TEXT,
                pending_input TEXT,

                FOREIGN KEY (chat_id)
                    REFERENCES conversations(chat_id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_messages_chat
                ON messages(chat_id);
        """)


# -----------------------------------
# Serialization
# -----------------------------------

def serialize(value):

    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")

    if isinstance(value, list):
        return [serialize(item) for item in value]

    return value


def encode(value):

    return json.dumps(
        serialize(value),
        ensure_ascii=False
    )


def decode(value):

    if value is None:
        return None

    return json.loads(value)


# -----------------------------------
# Create conversation ID
# -----------------------------------

def create_chat():

    return str(uuid4())


# -----------------------------------
# Save conversation
# -----------------------------------

def save_chat(chat_id, state):

    messages = state.get("messages", [])

    title = "New Conversation"

    for message in messages:

        if message["role"] == "user":
            title = message["content"][:45]
            break

    now = datetime.now().isoformat()

    with get_connection() as conn:

        # Save conversation metadata
        conn.execute("""
            INSERT INTO conversations (
                chat_id,
                title,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(chat_id) DO UPDATE SET
                title = excluded.title,
                updated_at = excluded.updated_at
        """, (
            chat_id,
            title,
            now,
            now
        ))

        # Save chat messages
        conn.execute("""
            DELETE FROM messages
            WHERE chat_id = ?
        """, (chat_id,))

        conn.executemany("""
            INSERT INTO messages (
                chat_id,
                role,
                content
            )
            VALUES (?, ?, ?)
        """, [
            (
                chat_id,
                message["role"],
                message["content"]
            )
            for message in messages
        ])

        # Save itinerary and application state
        conn.execute("""
            INSERT OR REPLACE INTO travel_states (
                chat_id,
                travel_request,
                current_itinerary,
                proposed_itinerary,
                proposed_request,
                itinerary_history,
                validation,
                pending_input
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            chat_id,
            encode(state.get("travel_request")),
            encode(state.get("current_itinerary")),
            encode(state.get("proposed_itinerary")),
            encode(state.get("proposed_request")),
            encode(state.get("itinerary_history", [])),
            encode(state.get("validation")),
            state.get("pending_input", "")
        ))


# -----------------------------------
# Load conversation
# -----------------------------------

def load_chat(chat_id):

    with get_connection() as conn:

        conversation = conn.execute("""
            SELECT *
            FROM conversations
            WHERE chat_id = ?
        """, (chat_id,)).fetchone()

        if conversation is None:
            return None

        messages = conn.execute("""
            SELECT role, content
            FROM messages
            WHERE chat_id = ?
            ORDER BY message_id
        """, (chat_id,)).fetchall()

        state = conn.execute("""
            SELECT *
            FROM travel_states
            WHERE chat_id = ?
        """, (chat_id,)).fetchone()

        result = dict(conversation)

        result["messages"] = [
            dict(message)
            for message in messages
        ]

        if state is not None:

            for key in [
                "travel_request",
                "current_itinerary",
                "proposed_itinerary",
                "proposed_request",
                "itinerary_history",
                "validation"
            ]:

                result[key] = decode(state[key])

            result["pending_input"] = (
                state["pending_input"] or ""
            )

        return result


# -----------------------------------
# List saved conversations
# -----------------------------------

def list_chats():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT
                chat_id,
                title,
                updated_at
            FROM conversations
            ORDER BY updated_at DESC
        """).fetchall()

        return [dict(row) for row in rows]


# -----------------------------------
# Delete conversation
# -----------------------------------

def delete_chat(chat_id):

    with get_connection() as conn:

        conn.execute("""
            DELETE FROM conversations
            WHERE chat_id = ?
        """, (chat_id,))
