import asyncio
import os
import sqlite3
import threading
from typing import NamedTuple


class Prefs(NamedTuple):
    no_reply: bool = False  # /dont-reply-me: sin BotReplyM para este usuario
    message_size: str | None = None  # /message-size: instruccion de tamano de los mensajes


class Storage:
    """Preferencias por usuario en SQLite. La conexion es unica y se usa desde hilos (to_thread), de ahi el lock."""

    def __init__(self, path: str):
        if path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock, self._db:
            self._db.execute(
                "CREATE TABLE IF NOT EXISTS user_prefs ("
                "user_id INTEGER PRIMARY KEY,"
                "no_reply INTEGER NOT NULL DEFAULT 0,"
                "message_size TEXT)"
            )

    def _get(self, user_id: int) -> Prefs:
        with self._lock:
            row = self._db.execute(
                "SELECT no_reply, message_size FROM user_prefs WHERE user_id = ?", (user_id,)
            ).fetchone()
        return Prefs(bool(row[0]), row[1]) if row else Prefs()

    def _toggle_no_reply(self, user_id: int) -> bool:
        with self._lock, self._db:
            self._db.execute(
                "INSERT INTO user_prefs (user_id, no_reply) VALUES (?, 1) "
                "ON CONFLICT(user_id) DO UPDATE SET no_reply = 1 - no_reply",
                (user_id,),
            )
            return bool(
                self._db.execute("SELECT no_reply FROM user_prefs WHERE user_id = ?", (user_id,)).fetchone()[0]
            )

    def _set_message_size(self, user_id: int, text: str | None) -> None:
        with self._lock, self._db:
            self._db.execute(
                "INSERT INTO user_prefs (user_id, message_size) VALUES (?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET message_size = excluded.message_size",
                (user_id, text),
            )

    async def get_prefs(self, user_id: int) -> Prefs:
        return await asyncio.to_thread(self._get, user_id)

    async def toggle_no_reply(self, user_id: int) -> bool:
        """Devuelve True si tras el cambio el usuario quedo con las respuestas desactivadas."""
        return await asyncio.to_thread(self._toggle_no_reply, user_id)

    async def set_message_size(self, user_id: int, text: str | None) -> None:
        await asyncio.to_thread(self._set_message_size, user_id, text)
