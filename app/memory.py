"""Conversational memory: one chat history per session_id.

Kept in-process for simplicity. In production this would move to Redis or
DynamoDB so multiple containers share it (LangChain has drop-in classes).
History is trimmed to the last N messages to control token usage.
"""
from __future__ import annotations

from langchain_core.chat_history import InMemoryChatMessageHistory

from app.config import MAX_HISTORY_MESSAGES

_sessions: dict[str, InMemoryChatMessageHistory] = {}


def get_session_history(session_id: str) -> InMemoryChatMessageHistory:
    history = _sessions.setdefault(session_id, InMemoryChatMessageHistory())
    if len(history.messages) > MAX_HISTORY_MESSAGES:
        history.messages = history.messages[-MAX_HISTORY_MESSAGES:]
    return history


def clear_session(session_id: str) -> bool:
    return _sessions.pop(session_id, None) is not None
