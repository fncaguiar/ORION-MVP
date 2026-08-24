"""Gerenciamento de sessões de conversa — SQLite."""
import json
import aiosqlite
from datetime import datetime
from src.core.config import settings


class SessionManager:
    def __init__(self):
        self.db_path = settings.SQLITE_DB_PATH

    async def init_db(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT DEFAULT 'Nova conversa',
                    created_at TEXT NOT NULL,
                    user_name TEXT NOT NULL
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    model TEXT,
                    mega_brain TEXT,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                )
            """)
            await db.commit()

    async def create_session(self, user_name: str, title: str = "Nova conversa") -> str:
        import uuid
        session_id = str(uuid.uuid4())[:8]
        now = datetime.now().isoformat()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO sessions (id, title, created_at, user_name) VALUES (?, ?, ?, ?)",
                (session_id, title, now, user_name),
            )
            await db.commit()
        return session_id

    async def list_sessions(self, user_name: str) -> list:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """SELECT s.id, s.title, s.created_at,
                   (SELECT COUNT(*) FROM messages WHERE session_id = s.id) as msg_count
                   FROM sessions s WHERE s.user_name = ?
                   ORDER BY s.created_at DESC""",
                (user_name,),
            )
            rows = await cursor.fetchall()
            return [
                {"id": r[0], "title": r[1], "created_at": r[2], "message_count": r[3]}
                for r in rows
            ]

    async def add_message(self, session_id: str, role: str, content: str,
                          model: str = "", mega_brain: dict = None):
        now = datetime.now().isoformat()
        mb_json = json.dumps(mega_brain) if mega_brain else ""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO messages (session_id, role, content, model, mega_brain, timestamp) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, role, content, model, mb_json, now),
            )
            await db.commit()

    async def get_history(self, session_id: str) -> list:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT role, content, model, mega_brain FROM messages "
                "WHERE session_id = ? ORDER BY id ASC",
                (session_id,),
            )
            rows = await cursor.fetchall()
            return [
                {
                    "role": r[0], "content": r[1], "model": r[2],
                    "mega_brain": json.loads(r[3]) if r[3] else None,
                }
                for r in rows
            ]

    async def update_title(self, session_id: str, title: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE sessions SET title = ? WHERE id = ?",
                (title, session_id),
            )
            await db.commit()

    async def delete_session(self, session_id: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
            await db.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            await db.commit()

    async def get_stats(self, user_name: str = None) -> dict:
        async with aiosqlite.connect(self.db_path) as db:
            user_filter = "WHERE s.user_name = ?" if user_name else ""
            params = (user_name,) if user_name else ()

            cursor = await db.execute(f"SELECT COUNT(*) FROM sessions s {user_filter}", params)
            total_sessions = (await cursor.fetchone())[0]

            cursor = await db.execute(
                f"SELECT COUNT(*) FROM messages m JOIN sessions s ON m.session_id = s.id {user_filter}",
                params,
            )
            total_messages = (await cursor.fetchone())[0]

            token_est = total_messages * 800
            return {
                "total_messages": total_messages,
                "total_sessions": total_sessions,
                "estimated_tokens": token_est,
            }

    async def get_recent(self, user_name: str = None, limit: int = 10) -> list:
        user_filter = "WHERE s.user_name = ?" if user_name else ""
        params = (user_name, limit) if user_name else (limit,)
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                f"""SELECT m.session_id, s.title, m.role, m.content, m.model, m.timestamp
                    FROM messages m
                    JOIN sessions s ON m.session_id = s.id
                    {user_filter}
                    ORDER BY m.timestamp DESC LIMIT ?""",
                params,
            )
            rows = await cursor.fetchall()
            return [
                {
                    "session_id": r[0],
                    "session_title": r[1],
                    "role": r[2],
                    "content": (r[3][:120] + "..." if len(r[3]) > 120 else r[3]),
                    "model": r[4] or "",
                    "timestamp": r[5],
                }
                for r in rows
            ]