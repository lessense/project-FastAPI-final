# src/infrastructure/sqlite/repositories/base.py
from typing import Optional
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.database import SessionLocal
from src.core.exceptions import DatabaseError


class BaseRepository:
    """Базовый репозиторий с управлением сессией."""

    def __init__(self, db: Optional[Session] = None):
        self._session: Optional[Session] = db

    @property
    def session(self) -> Session:
        """Ленивое получение сессии БД."""
        if self._session is None:
            self._session = SessionLocal()
        return self._session

    def close(self):
        """Закрыть сессию."""
        if self._session:
            self._session.close()
            self._session = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()