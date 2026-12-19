import json

import pytest

from backend.agent_tools import AgentToolService, LOG_SQL


class FakeResult:
    def __init__(self, rows):
        self.rows = rows

    def fetchall(self):
        return self.rows


class FakeConnection:
    def __init__(self, rows):
        self.rows = rows
        self.statements = []
        self.committed = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=()):
        self.statements.append((sql, params))
        if "INSERT INTO public.agent_action_logs" in sql:
            return FakeResult([])
        return FakeResult(self.rows)

    def commit(self):
        self.committed = True


def service_with(rows):
    connections = []

    def fake_connect(*args, **kwargs):
        conn = FakeConnection(rows)
        connections.append(conn)
        return conn

    service = AgentToolService(
        "postgresql://test",
        actor="test-student",
        run_id="test-run-001",
        connect_fn=fake_connect,
    )
    return service, connections


def test_search_returns_knowledge_and_logs_success():
    service, connections = service_with([
        ("Python variables and functions", {
            "title": "Python learning foundations",
            "category": "learning",
            "source": "Python docs",
            "date": "2026-12-19",
            "status": "review_required",
        })
    ])
    result = service.search_knowledge("Python", 3)
    assert result[0]["title"] == "Python learning foundations"
    assert connections[0].committed
    log_sql, log_params = connections[0].statements[-1]
    assert log_sql == LOG_SQL
    assert log_params[0:3] == ("test-run-001", "test-student", "search_knowledge")
    assert log_params[4] == "success"


def test_source_details_returns_none_when_title_missing():
    service, connections = service_with([])
    assert service.get_source_details("Missing source") is None
    assert connections[0].committed
    assert connections[0].statements[-1][1][4] == "success"


def test_categories_returns_distinct_category_rows():
    service, _ = service_with([("learning",), ("career",)])
    assert service.list_knowledge_categories() == ["learning", "career"]


def test_search_rejects_invalid_limit_and_logs_rejection():
    service, connections = service_with([])
    with pytest.raises(ValueError, match="limit"):
        service.search_knowledge("Python", 99)
    assert len(connections) == 1
    assert connections[0].committed
    log_sql, log_params = connections[0].statements[-1]
    assert log_sql == LOG_SQL
    assert log_params[4] == "rejected"
    assert log_params[6] == "ValueError"


def test_search_uses_parameterized_query_and_caps_result_limit():
    service, connections = service_with([])
    service.search_knowledge("Python' OR 1=1 --", 10)
    sql, params = connections[0].statements[0]
    assert "%s" in sql
    assert "Python' OR 1=1 --" not in sql
    assert params[2] == 10
    log_sql, log_params = connections[0].statements[-1]
    assert log_sql == LOG_SQL
    assert log_params[4] == "success"
    assert "Python' OR 1=1 --" in log_params[3]
