import sqlite3
from pathlib import Path

DB_PATH = Path("agent_memory.db")

def init_db():
    """Crée la base SQLite et la table des messages si elles n'existent pas."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

def save_message(role: str, content: str):
    """Enregistre un message dans SQLite."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO conversations (role, content) VALUES (?, ?)",
            (role, content),
        )
        conn.commit()

def load_history(limit: int = 20):
    """Charge les derniers messages sauvegardés."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT role, content FROM conversations ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        rows = cursor.fetchall()
    # Remettre dans l'ordre chronologique
    return [{"role": role, "content": content} for role, content in reversed(rows)]

def clear_history():
    """Vide l'historique sauvegardé."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM conversations")
        conn.commit()

def count_messages() -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM conversations")
        return cursor.fetchone()[0]
