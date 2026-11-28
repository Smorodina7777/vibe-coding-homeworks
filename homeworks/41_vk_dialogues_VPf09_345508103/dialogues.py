import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).with_name("dialogues.db")
MODES = {
    "Обычный": "Отвечай кратко и понятно.",
    "Деловой": "Отвечай по-деловому; выделяй конкретные следующие шаги.",
    "Творческий": "Предложи до трех необычных, но практичных вариантов.",
}


class Dialogues:
    def __init__(self, path=DB):
        self.path = path
        with self.connect() as conn, conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS dialogs(id INTEGER PRIMARY KEY, user_id INTEGER, mode TEXT);
                CREATE TABLE IF NOT EXISTS active(user_id INTEGER PRIMARY KEY, dialog_id INTEGER);
                CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, dialog_id INTEGER, role TEXT, text TEXT);
            """)

    def connect(self):
        return closing(sqlite3.connect(self.path))

    def new(self, user, mode):
        if mode not in MODES:
            raise ValueError("Неизвестный режим")
        with self.connect() as conn, conn:
            dialog = conn.execute("INSERT INTO dialogs(user_id,mode) VALUES(?,?)", (user, mode)).lastrowid
            self._set(conn, user, dialog)
        return dialog

    def _set(self, conn, user, dialog):
        conn.execute("INSERT OR REPLACE INTO active VALUES(?,?)", (user, dialog))

    def select(self, user, dialog):
        with self.connect() as conn, conn:
            if not conn.execute("SELECT 1 FROM dialogs WHERE id=? AND user_id=?", (dialog, user)).fetchone():
                return False
            self._set(conn, user, dialog)
            return True

    def active(self, user):
        with self.connect() as conn:
            return conn.execute(
                "SELECT d.id,d.mode FROM active a JOIN dialogs d ON a.dialog_id=d.id WHERE a.user_id=? AND d.user_id=?",
                (user, user),
            ).fetchone()

    def list(self, user):
        with self.connect() as conn:
            return conn.execute("SELECT id,mode FROM dialogs WHERE user_id=? ORDER BY id DESC LIMIT 15", (user,)).fetchall()

    def history(self, user, dialog):
        with self.connect() as conn:
            rows = conn.execute("""SELECT m.role,m.text FROM messages m JOIN dialogs d ON d.id=m.dialog_id
                WHERE d.user_id=? AND d.id=? ORDER BY m.id DESC LIMIT 12""", (user, dialog)).fetchall()
        return [{"role": role, "content": text} for role, text in reversed(rows)]

    def append(self, user, dialog, question, answer):
        with self.connect() as conn, conn:
            if not conn.execute("SELECT 1 FROM dialogs WHERE user_id=? AND id=?", (user, dialog)).fetchone():
                raise ValueError("Диалог не найден")
            conn.executemany("INSERT INTO messages(dialog_id,role,text) VALUES(?,?,?)",
                             [(dialog, "user", question), (dialog, "assistant", answer)])
