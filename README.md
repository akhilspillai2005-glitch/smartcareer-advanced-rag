# SmartCareer Advanced Intent-Based RAG

**Individual Phase II internship submission · Akhil S Pillai**

SmartCareer is an intent-based career guidance chatbot. It routes general questions to Gemini and career/technical knowledge questions to evidence retrieval. The retrieval layer reads authorized passages from Supabase PostgreSQL and uses pgvector cosine distance. The Streamlit interface displays retrieved source passages.

## What was built since Week 3

- Built a standalone SmartCareer RAG application with a Streamlit chat interface and FastAPI backend.
- Added intent routing for greetings, general knowledge, career/knowledge retrieval, current-information requests and exact-dataset questions.
- Connected Gemini for general responses and source-grounded answers, with an extractive mode for local testing.
- Added a Supabase PostgreSQL knowledge catalogue and a separate pgvector chunk/embedding table.
- Added 384-dimensional MiniLM embeddings and cosine-distance retrieval through pgvector.
- Added student, mentor and admin demo identities with application-level passage visibility filtering; included a fictional private student fixture for access demonstrations.
- Added a repeatable 10-question retrieval evaluation script and committed the CSV output with real top-result scores.

These are the features represented by the current repository and database evidence. The local demo is not a publicly deployed service.

## Data and retrieval evidence

See [DATA_AND_EVALUATION.md](DATA_AND_EVALUATION.md) for the 15-document inventory, reference sources and provenance; JSONB metadata fields and live sample rows (source, date, category); cleaning/validation procedure and its evidence limitations; chunking and embedding settings; all 10 evaluation questions and actual results; and proposed follow-up robustness tests.

**Verified evaluation path:** evaluate_retrieval.py imports and calls backend.semantic_search.search() directly. That function connects to Supabase PostgreSQL and executes the pgvector <=> cosine-distance operator against smartcareer_chunks.embedding. It calculates similarity as 1 - distance, filters to distance <= 0.70, and returns up to four matches. The evaluation records the first three. This is a direct pgvector-path evaluation, not the TF-IDF fallback.

The current 10-question set achieved 10/10 Hit@1 and 10/10 Hit@3. This is a small hand-authored test set, not a claim of general chatbot accuracy. Paraphrase and out-of-scope questions listed in the evidence document are proposed follow-up tests and have not yet been scored.

## Run locally on Windows

Use PowerShell from the repository root. Install requirements in an active virtual environment and create a local .env if needed.

    python -m pip install -r requirements.txt
    if (-not (Test-Path .env)) { Copy-Item .env.example .env }

Run supabase/advanced_rag.sql in your Supabase project's SQL Editor. Configure these settings in .env:

| Setting | Local demo value |
| --- | --- |
| APP_ENV | local |
| AUTH_MODE | demo |
| SUPABASE_DB_URL | PostgreSQL Session pooler URI |
| LLM_MODE | gemini |
| GOOGLE_API_KEY | Your Gemini API key |
| GEMINI_MODEL | gemini-3.1-flash-lite or a supported available model |
| RETRIEVAL_MODE | pgvector |
| API_URL | http://127.0.0.1:8004 |

Keep the filled .env private. Set LLM_MODE=extractive to show retrieved passages without Gemini generation.

Import knowledge and build/rebuild the vector index after source documents change:

    python .\import_knowledge.py
    python .\index_knowledge.py
    python -m uvicorn backend.main:app --host 127.0.0.1 --port 8004

In a second terminal:

    $env:API_URL = "http://127.0.0.1:8004"
    python -m streamlit run .\frontend.py --server.address 127.0.0.1 --server.port 8504

Open http://127.0.0.1:8504. This localhost address is accessible only on the machine running the app.

## Mentor demo checks

| Ask | Expected behavior |
| --- | --- |
| What causes a rainbow? | General answer without SmartCareer source cards |
| What Python and SQL skills should I learn for data analysis? | Knowledge retrieval with source passages |
| What does Aster's private Python and SQL study plan recommend? | Student A can access the fictional fixture; Student B should not |

## V0.5 — Agent Tools + Logs

See [V0.5_AGENT_TOOLS_AND_LOGS.md](V0.5_AGENT_TOOLS_AND_LOGS.md) for the V0.5 implementation and [V0.5_TEST_EXECUTION_REPORT.md](V0.5_TEST_EXECUTION_REPORT.md) for per-test results, corrections, the action-log DDL, a tool-function excerpt, test-captured audit payloads, live database verification, and the exact logging scope. Added three allow-listed, read-only LangChain tools over `smartcareer_knowledge`, a Supabase `agent_action_logs` migration, and five reproducible pytest cases covering successful search/logging, missing-source handling, category listing, input validation, and parameterized SQL. Apply `supabase/v05_agent_tools_logs.sql` before invoking the tools against Supabase. The tests use a fake database and are not evidence of a live Supabase run. The tools are callable LangChain tools; an autonomous LangGraph workflow and integration into the existing chat route are not claimed.

Run the V0.5 unit tests:

    python -m pytest tests/test_agent_tools.py -q

**Security note:** The current demo uses application-level filtering in the backend. Do not interpret this demo fixture as proof that production Supabase RLS policies for individual student records are configured. The private student plan is fictional.
