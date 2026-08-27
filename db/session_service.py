import json
import uuid
from db.connection import get_cursor
from utils.logger_handler import logger


class SessionService:

    def create_session(self, title: str = "新会话") -> str:
        session_id = uuid.uuid4().hex
        with get_cursor() as cur:
            cur.execute(
                "INSERT INTO sessions (id, title) VALUES (%s, %s)",
                (session_id, title)
            )
        logger.info(f"创建会话: {session_id[:8]}... ({title})")
        return session_id

    def get_all_sessions(self) -> list[dict]:
        with get_cursor() as cur:
            cur.execute(
                "SELECT id, title, created_at, updated_at, message_count "
                "FROM sessions ORDER BY updated_at DESC"
            )
            return list(cur.fetchall())

    def get_session(self, session_id: str) -> dict | None:
        with get_cursor() as cur:
            cur.execute(
                "SELECT id, title, created_at, updated_at, message_count "
                "FROM sessions WHERE id = %s",
                (session_id,)
            )
            return cur.fetchone()

    def delete_session(self, session_id: str) -> None:
        with get_cursor() as cur:
            cur.execute("DELETE FROM sessions WHERE id = %s", (session_id,))
        logger.info(f"删除会话: {session_id[:8]}...")

    def rename_session(self, session_id: str, new_title: str) -> None:
        with get_cursor() as cur:
            cur.execute(
                "UPDATE sessions SET title = %s WHERE id = %s",
                (new_title, session_id)
            )

    def add_message(self, session_id: str, role: str, content: str,
                    tool_calls: list | None = None) -> int:
        tool_calls_json = json.dumps(tool_calls, ensure_ascii=False) if tool_calls else None
        with get_cursor() as cur:
            cur.execute(
                "INSERT INTO messages (session_id, role, content, tool_calls) "
                "VALUES (%s, %s, %s, %s)",
                (session_id, role, content, tool_calls_json)
            )
            cur.execute(
                "UPDATE sessions SET message_count = message_count + 1 "
                "WHERE id = %s",
                (session_id,)
            )
            return cur.lastrowid

    def get_messages(self, session_id: str) -> list[dict]:
        with get_cursor() as cur:
            cur.execute(
                "SELECT id, session_id, role, content, tool_calls, created_at "
                "FROM messages WHERE session_id = %s ORDER BY created_at ASC",
                (session_id,)
            )
            rows = list(cur.fetchall())
            for row in rows:
                if row.get("tool_calls") and isinstance(row["tool_calls"], str):
                    row["tool_calls"] = json.loads(row["tool_calls"])
            return rows

    def clear_messages(self, session_id: str) -> None:
        with get_cursor() as cur:
            cur.execute("DELETE FROM messages WHERE session_id = %s", (session_id,))
            cur.execute(
                "UPDATE sessions SET message_count = 0 WHERE id = %s",
                (session_id,)
            )
        logger.info(f"清空会话消息: {session_id[:8]}...")
