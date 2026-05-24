import json
import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "DB.db"))


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            content TEXT,
            source TEXT,
            created_at TEXT
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS embeddings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER,
            chunk_id INTEGER,
            chunk_text TEXT,
            vector TEXT,
            FOREIGN KEY(document_id) REFERENCES documents(id)
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            answer TEXT,
            created_at TEXT
        )
        """
    )

    conn.commit()
    conn.close()


def store_document(title: str, content: str, source: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    created_at = datetime.utcnow().isoformat()
    cursor.execute(
        "INSERT INTO documents (title, content, source, created_at) VALUES (?, ?, ?, ?)",
        (title, content, source, created_at),
    )
    doc_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return doc_id


def store_embedding(document_id: int, chunk_id: int, chunk_text: str, vector: list) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO embeddings (document_id, chunk_id, chunk_text, vector) VALUES (?, ?, ?, ?)",
        (document_id, chunk_id, chunk_text, json.dumps(vector)),
    )
    conn.commit()
    conn.close()


def save_chat_history(question: str, answer: str) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    created_at = datetime.utcnow().isoformat()
    cursor.execute(
        "INSERT INTO chat_history (question, answer, created_at) VALUES (?, ?, ?)",
        (question, answer, created_at),
    )
    conn.commit()
    conn.close()


def load_history(limit: int = 100) -> list:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, question, answer, created_at FROM chat_history ORDER BY id DESC LIMIT ?",
        (limit,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows][::-1]


def fetch_all_embeddings() -> list:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, document_id, chunk_id, chunk_text, vector FROM embeddings")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
