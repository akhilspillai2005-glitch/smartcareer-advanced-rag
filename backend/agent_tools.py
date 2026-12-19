"""Safe, auditable LangChain tools backed by the SmartCareer knowledge catalogue.

These tools intentionally read only the reviewed knowledge catalogue. They do not
query individual student records or execute arbitrary SQL supplied by the model.
"""
from __future__ import annotations

import json
import uuid
from typing import Any, Callable

import psycopg
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field


SEARCH_SQL = """
SELECT content, metadata
FROM public.smartcareer_knowledge
WHERE content ILIKE %s OR COALESCE(metadata->>'title', '') ILIKE %s
ORDER BY id
LIMIT %s
"""
DETAIL_SQL = """
SELECT content, metadata
FROM public.smartcareer_knowledge
WHERE metadata->>'title' = %s
ORDER BY id
LIMIT 1
"""
CATEGORY_SQL = """
SELECT DISTINCT metadata->>'category' AS category
FROM public.smartcareer_knowledge
WHERE NULLIF(metadata->>'category', '') IS NOT NULL
ORDER BY category
"""
LOG_SQL = """
INSERT INTO public.agent_action_logs
(run_id, actor, tool_name, input_summary, status, result_summary, error_type)
VALUES (%s, %s, %s, %s::jsonb, %s, %s, %s)
"""


class SearchKnowledgeInput(BaseModel):
    query: str = Field(min_length=2, max_length=300)
    limit: int = Field(default=5, ge=1, le=10)


class SourceTitleInput(BaseModel):
    title: str = Field(min_length=2, max_length=200)


class AgentToolService:
    """Executes allow-listed read tools and records each call in the audit table."""

    def __init__(
        self,
        db_url: str,
        actor: str = "agent",
        run_id: str | None = None,
        connect_fn: Callable[..., Any] = psycopg.connect,
    ):
        if not db_url:
            raise ValueError("A database URL is required.")
        self.db_url = db_url
        self.actor = actor[:120]
        self.run_id = run_id or str(uuid.uuid4())
        self.connect_fn = connect_fn

    def _execute_and_log(
        self,
        tool_name: str,
        input_summary: dict,
        sql: str,
        params: tuple,
        result_builder: Callable[[list], Any],
    ):
        try:
            with self.connect_fn(self.db_url, sslmode="require", connect_timeout=10) as conn:
                rows = conn.execute(sql, params).fetchall()
                result = result_builder(rows)
                summary = {"returned": len(rows)}
                conn.execute(
                    LOG_SQL,
                    (
                        self.run_id, self.actor, tool_name,
                        json.dumps(input_summary, ensure_ascii=False),
                        "success", json.dumps(summary), None,
                    ),
                )
                conn.commit()
                return result
        except Exception as exc:
            # Use a separate connection so a failed read transaction does not
            # prevent the failure event from being recorded.
            try:
                with self.connect_fn(self.db_url, sslmode="require", connect_timeout=10) as log_conn:
                    log_conn.execute(
                        LOG_SQL,
                        (
                            self.run_id, self.actor, tool_name,
                            json.dumps(input_summary, ensure_ascii=False),
                            "error", json.dumps({"returned": 0}),
                            type(exc).__name__,
                        ),
                    )
                    log_conn.commit()
            except Exception:
                # Preserve the original tool error; operational logging failure
                # must not leak credentials or mask the underlying exception.
                pass
            raise

    @staticmethod
    def _public_record(row):
        content, metadata = row
        metadata = metadata or {}
        return {
            "title": metadata.get("title", "Untitled source"),
            "category": metadata.get("category"),
            "source": metadata.get("source"),
            "date": metadata.get("date"),
            "status": metadata.get("status", "Unreviewed"),
            "content": content,
        }

    def _log_rejected_input(self, tool_name: str, input_summary: dict, error: Exception):
        """Persist validation failures without executing the requested data query."""
        with self.connect_fn(self.db_url, sslmode="require", connect_timeout=10) as conn:
            conn.execute(
                LOG_SQL,
                (
                    self.run_id, self.actor, tool_name,
                    json.dumps(input_summary, ensure_ascii=False),
                    "rejected", json.dumps({"returned": 0}),
                    type(error).__name__,
                ),
            )
            conn.commit()

    def search_knowledge(self, query: str, limit: int = 5):
        raw_query = str(query)
        query = raw_query.strip()
        try:
            if len(query) < 2 or len(query) > 300:
                raise ValueError("query must contain 2 to 300 characters")
            if not 1 <= limit <= 10:
                raise ValueError("limit must be between 1 and 10")
        except (ValueError, TypeError) as exc:
            # Keep only a bounded input sample in the audit trail.
            self._log_rejected_input(
                "search_knowledge",
                {"query": raw_query[:100], "limit": str(limit)[:20]},
                exc,
            )
            raise
        pattern = f"%{query}%"
        return self._execute_and_log(
            "search_knowledge",
            {"query": query[:100], "limit": limit},
            SEARCH_SQL,
            (pattern, pattern, limit),
            lambda rows: [self._public_record(row) for row in rows],
        )

    def get_source_details(self, title: str):
        raw_title = str(title)
        title = raw_title.strip()
        if len(title) < 2 or len(title) > 200:
            exc = ValueError("title must contain 2 to 200 characters")
            self._log_rejected_input(
                "get_source_details",
                {"title": raw_title[:100]},
                exc,
            )
            raise exc
        return self._execute_and_log(
            "get_source_details",
            {"title": title[:100]},
            DETAIL_SQL,
            (title,),
            lambda rows: self._public_record(rows[0]) if rows else None,
        )

    def list_knowledge_categories(self):
        return self._execute_and_log(
            "list_knowledge_categories",
            {},
            CATEGORY_SQL,
            (),
            lambda rows: [row[0] for row in rows],
        )


def build_agent_tools(db_url: str, actor: str = "agent", run_id: str | None = None):
    """Return the three allow-listed tools in LangChain-compatible form."""
    service = AgentToolService(db_url=db_url, actor=actor, run_id=run_id)
    return [
        StructuredTool.from_function(
            func=service.search_knowledge,
            name="search_career_knowledge",
            description="Search approved SmartCareer knowledge passages by keyword. Returns title, category, source, date, review status and passage content.",
            args_schema=SearchKnowledgeInput,
        ),
        StructuredTool.from_function(
            func=service.get_source_details,
            name="get_knowledge_source_details",
            description="Retrieve one approved knowledge record by its exact title.",
            args_schema=SourceTitleInput,
        ),
        StructuredTool.from_function(
            func=service.list_knowledge_categories,
            name="list_knowledge_categories",
            description="List categories present in the SmartCareer knowledge catalogue.",
        ),
    ]
