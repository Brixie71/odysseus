"""Regression coverage for aggressive auto-sort session cleanup."""

import asyncio
import sys
import types
from datetime import datetime, timedelta
from types import SimpleNamespace

import src.session_actions as session_actions


class _FakeColumn:
    def __init__(self, name):
        self.name = name

    def __eq__(self, value):
        return ("eq", self.name, value)


class _FakeDbSessionModel:
    archived = _FakeColumn("archived")
    owner = _FakeColumn("owner")


class _FakeDbMsgModel:
    id = _FakeColumn("id")
    session_id = _FakeColumn("session_id")
    role = _FakeColumn("role")
    content = _FakeColumn("content")
    timestamp = _FakeColumn("timestamp")


class _FakeQuery:
    def __init__(self, rows, output_field=None):
        self.rows = list(rows)
        self.output_field = output_field
        self._limit = None

    def filter(self, *conditions):
        for condition in conditions:
            if isinstance(condition, tuple) and condition[0] == "eq":
                _, field, value = condition
                self.rows = [row for row in self.rows if getattr(row, field) == value]
        return self

    def limit(self, n):
        self._limit = n
        return self

    def order_by(self, *args, **kwargs):
        return self

    def _limited_rows(self):
        if self._limit is None:
            return list(self.rows)
        return list(self.rows[:self._limit])

    def all(self):
        rows = self._limited_rows()
        if self.output_field:
            return [(getattr(row, self.output_field),) for row in rows]
        return rows

    def first(self):
        rows = self._limited_rows()
        if not rows:
            return None
        row = rows[0]
        if self.output_field:
            return (getattr(row, self.output_field),)
        return row

    def count(self):
        return len(self._limited_rows())


class _FakeDb:
    def __init__(self, sessions, messages):
        self.sessions = sessions
        self.messages = messages

    def query(self, model):
        if model is _FakeDbSessionModel:
            return _FakeQuery(self.sessions)
        field = getattr(model, "name", None)
        if field in {"id", "session_id", "role", "content"}:
            return _FakeQuery(self.messages, output_field=field)
        raise AssertionError(f"Unexpected query target: {model!r}")

    def delete(self, row):
        if row in self.sessions:
            self.sessions.remove(row)

    def commit(self):
        pass

    def close(self):
        pass


def _install_auto_sort_import_stubs(monkeypatch, fake_db):
    import core.database as core_db

    monkeypatch.setattr(core_db, "SessionLocal", lambda: fake_db)
    monkeypatch.setattr(core_db, "Session", _FakeDbSessionModel)
    monkeypatch.setattr(core_db, "ChatMessage", _FakeDbMsgModel)

    llm_stub = types.ModuleType("src.llm_core")

    async def _unused_llm_call_async(*args, **kwargs):
        raise AssertionError("LLM path should not run when skip_llm=True")

    llm_stub.llm_call_async = _unused_llm_call_async
    monkeypatch.setitem(sys.modules, "src.llm_core", llm_stub)

    task_ep_stub = types.ModuleType("src.task_endpoint")
    task_ep_stub.resolve_task_endpoint = lambda: ("", "", {})
    monkeypatch.setitem(sys.modules, "src.task_endpoint", task_ep_stub)


def _run_auto_sort(monkeypatch, sessions, messages):
    fake_db = _FakeDb(sessions, messages)
    _install_auto_sort_import_stubs(monkeypatch, fake_db)
    return asyncio.run(session_actions.run_auto_sort("brixie71", skip_llm=True))


def test_recently_active_helper_accepts_fresh_completed_first_turn():
    now = datetime.utcnow()
    session = SimpleNamespace(
        created_at=now,
        updated_at=now,
        last_accessed=now,
        last_message_at=now,
    )

    assert session_actions.is_session_recently_active(session)


def test_recently_active_helper_accepts_fresh_pending_first_turn():
    now = datetime.utcnow()
    session = SimpleNamespace(
        created_at=now,
        updated_at=now,
        last_accessed=now,
        last_message_at=None,
    )

    assert session_actions.is_session_recently_active(session)


def test_auto_sort_keeps_recently_active_short_chat(monkeypatch):
    now = datetime.utcnow()
    session = SimpleNamespace(
        id="sid-recent",
        archived=False,
        owner="brixie71",
        is_important=False,
        name="Chat: hi",
        folder=None,
        created_at=now,
        updated_at=now,
        last_accessed=now,
        last_message_at=now,
    )
    messages = [
        SimpleNamespace(session_id="sid-recent", role="user", content="hi"),
        SimpleNamespace(session_id="sid-recent", role="assistant", content="Hello! How can I assist you today?"),
    ]

    summary = _run_auto_sort(monkeypatch, [session], messages)

    assert "Cleaned 0 sessions" in summary


def test_auto_sort_deletes_old_trivial_throwaway(monkeypatch):
    old = datetime.utcnow() - timedelta(minutes=30)
    session = SimpleNamespace(
        id="sid-old",
        archived=False,
        owner="brixie71",
        is_important=False,
        name="Chat: hi",
        folder=None,
        created_at=old,
        updated_at=old,
        last_accessed=old,
        last_message_at=old,
    )
    sessions = [session]
    messages = [
        SimpleNamespace(session_id="sid-old", role="user", content="hi"),
        SimpleNamespace(session_id="sid-old", role="assistant", content="Hello!"),
    ]

    summary = _run_auto_sort(monkeypatch, sessions, messages)

    assert "Cleaned 1 sessions" in summary
    assert sessions == []
