import sqlite3
import os

class Store:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.path = path
        with sqlite3.connect(path) as c:
            c.execute("""CREATE TABLE IF NOT EXISTS messages(
                id INTEGER PRIMARY KEY, role TEXT, content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
            c.execute("""CREATE TABLE IF NOT EXISTS notes(
                id INTEGER PRIMARY KEY, note TEXT UNIQUE)""")

    def save_message(self, role, content):
        with sqlite3.connect(self.path) as c:
            c.execute("INSERT INTO messages(role,content) VALUES(?,?)", (role, content))

    def load_recent_messages(self, limit=30):
        with sqlite3.connect(self.path) as c:
            rows = c.execute(
                "SELECT role,content FROM messages ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [{"role": role, "content": content} for role, content in reversed(rows)]

    def save_note(self, note):
        with sqlite3.connect(self.path) as c:
            c.execute("INSERT OR IGNORE INTO notes(note) VALUES(?)", (note,))

    def get_note_rows(self):
        with sqlite3.connect(self.path) as c:
            return c.execute("SELECT id,note FROM notes ORDER BY id DESC").fetchall()

    def update_note(self, note_id, note):
        with sqlite3.connect(self.path) as c:
            c.execute("UPDATE notes SET note=? WHERE id=?", (note, note_id))

    def delete_note(self, note_id):
        with sqlite3.connect(self.path) as c:
            c.execute("DELETE FROM notes WHERE id=?", (note_id,))

    def get_notes(self):
        return "\n".join(note for _, note in self.get_note_rows()[:30])
