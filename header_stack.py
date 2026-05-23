import sqlite3
import os

class HeaderStack:
    def __init__(self, db_path):
        self.db_path = db_path
        self._bootstrap()
        self.position = 0

    def _bootstrap(self):
        create_new = not os.path.exists(self.db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

        if create_new:
            self.cursor.execute("""
                CREATE TABLE headers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    header TEXT NOT NULL,
                    note_id TEXT NOT NULL UNIQUE
                )
            """)
            self.conn.commit()

    def add_header(self, header, note_id):
        # Insert-or-update upsert workflow
        self.cursor.execute(
            """
            INSERT INTO headers (header, note_id)
            VALUES (?, ?)
            ON CONFLICT(note_id)
            DO UPDATE SET header = excluded.header
            """,
            (header, note_id)
        )
        self.conn.commit()

    def reset(self):
        self.position = 0

    def get_next(self, stack):
        self.cursor.execute(
            "SELECT header, note_id FROM headers ORDER BY id LIMIT ? OFFSET ?",
            (stack, self.position)
        )
        batch = self.cursor.fetchall()
        self.position += len(batch)
        return batch
    
    def delete_header(self, note_id: str):
        try:
            self.cursor.execute(
                "DELETE FROM headers WHERE note_id = ?",
                (note_id,)
            )
            self.conn.commit()
            print(f"Header with note_id {note_id} has been deleted successfully.")
        except Exception as e:
            print(f"Error deleting header: {e}")
    def reset(self):
        self.position = 0

    def search_by_header(self, search_term):
        search_term = f"%{search_term}%"  # Make the search case-insensitive
        self.cursor.execute(
            "SELECT header, note_id FROM headers WHERE header LIKE ?",
            (search_term,)
        )
        return self.cursor.fetchall()

