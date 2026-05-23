import sqlite3
import os
from encryption import encrypt_to_bytes, decrypt_from_bytes

class NoteStack:
    def __init__(self, db_path):
        self.db_path = db_path
        self._bootstrap()

    def _bootstrap(self):
        create_new = not os.path.exists(self.db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

        if create_new:
            self.cursor.execute("""
                CREATE TABLE notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    note_id TEXT NOT NULL UNIQUE,
                    note_blob BLOB NOT NULL
                )
            """)
            self.conn.commit()

    def _to_bin(self, text):
        return text.encode("utf-8")

    def _from_bin(self, blob):
        try:
            return blob.decode("utf-8")
        except UnicodeDecodeError:
            return blob.decode("latin1")

    def add_note(self, note_id, text):
        binary_data = self._to_bin(text)
        self.cursor.execute(
            """
            INSERT INTO notes (note_id, note_blob)
            VALUES (?, ?)
            ON CONFLICT(note_id)
            DO UPDATE SET note_blob = excluded.note_blob
            """,
            (note_id, binary_data)
        )
        self.conn.commit()

    def get_note(self, note_id):
        self.cursor.execute(
            "SELECT note_blob FROM notes WHERE note_id = ?",
            (note_id,)
        )
        row = self.cursor.fetchone()
        if row:
            return str(self._from_bin(row[0]))
        return None


    def add_note_secure(self, note_id: str, text: str, password: str):
        encrypted_blob = encrypt_to_bytes(text, password)
        self.cursor.execute(
            """
            INSERT INTO notes (note_id, note_blob)
            VALUES (?, ?)
            ON CONFLICT(note_id)
            DO UPDATE SET note_blob = excluded.note_blob
            """,
            (note_id, encrypted_blob)
        )
        self.conn.commit()
        print(f"Note with ID {note_id} has been added/updated securely.")


    def get_note_decrypt(self, note_id: str, password: str):
        try:
            self.cursor.execute(
                "SELECT note_blob FROM notes WHERE note_id = ?",
                (note_id,)
            )
            row = self.cursor.fetchone()
            if row:
                try:
                    return decrypt_from_bytes(bytes(row[0]), password)
                except ValueError as e:
                    if "Padding is incorrect" in str(e):
                        print(f"Decryption failed due to incorrect padding: {e}")
                        return str(note_id)
                    raise
                except Exception as e:
                    print(f"An error occurred while decrypting: {e}")
                    return str(note_id)
            return None
        except Exception as db_err:
            print("Note retrieval pipeline failure:", db_err)
            return str(note_id)
        
    def delete_note(self, note_id: str, password: str):
        # First, try to decrypt the note using get_note_decrypt
        decrypted_note = self.get_note_decrypt(note_id, password)
        print("Decrypted::  ", decrypted_note)
        
        # If the note can't be decrypted, do nothing and print a message
        if decrypted_note == note_id:
            print("Cannot delete the note")
            return "failed"

        # If the note is decrypted successfully, proceed to delete it
        try:
            self.cursor.execute(
                "DELETE FROM notes WHERE note_id = ?",
                (note_id,)
            )
            self.conn.commit()
            print(f"Note with ID {note_id} has been deleted successfully.")
            return note_id
        except Exception as e:
            print(f"Error deleting note: {e}")
            return note_id