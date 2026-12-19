"""Run five real V0.5 tool calls against the configured Supabase database.

Run only after applying supabase/v05_agent_tools_logs.sql and setting
SUPABASE_DB_URL in the backend .env. The script prints summaries, not full
knowledge content. It writes real audit rows for all five calls.
"""
import json
import uuid

from backend.main import settings
from backend.agent_tools import AgentToolService


def main():
    if not settings.supabase_db_url:
        raise SystemExit("SUPABASE_DB_URL is missing from backend .env")

    run_id = "v05-live-" + str(uuid.uuid4())
    service = AgentToolService(
        settings.supabase_db_url,
        actor="v05-live-verification",
        run_id=run_id,
    )
    results = []

    found = service.search_knowledge("Python", 3)
    results.append({"test": "T01", "status": "called", "returned": len(found)})

    missing = service.get_source_details("V05 source that does not exist")
    results.append({"test": "T02", "status": "called", "found": missing is not None})

    categories = service.list_knowledge_categories()
    results.append({"test": "T03", "status": "called", "category_count": len(categories)})

    try:
        service.search_knowledge("Python", 99)
        results.append({"test": "T04", "status": "unexpectedly accepted"})
    except ValueError as exc:
        results.append({"test": "T04", "status": "rejected_as_expected", "error": type(exc).__name__})

    injection_query = "Python' OR 1=1 --"
    injection_results = service.search_knowledge(injection_query, 10)
    results.append({"test": "T05", "status": "parameterized_call_completed", "returned": len(injection_results)})

    print(json.dumps({"run_id": run_id, "results": results}, indent=2))
    print("\nVerify persisted rows with:")
    print(
        "select id, run_id, actor, tool_name, input_summary, status, "
        "result_summary, error_type, created_at "
        "from public.agent_action_logs "
        f"where run_id = '{run_id}' order by id;"
    )


if __name__ == "__main__":
    main()
