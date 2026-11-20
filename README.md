# SmartCareer Role-Based RAG — individual Phase II project

## Status: first runnable local milestone
FastAPI, Streamlit, LangChain documents/chunking, permission filtering, local TF-IDF retrieval and optional Gemini answer generation are implemented. Local mode is explicitly extractive and uses fictional identities. It is NOT a completed production submission.

No credentials are bundled. No changes were made to the group app or live Supabase database.

## Windows / VS Code setup (Python 3.11 recommended)
Extract this folder, open it in VS Code, then run in PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
If activation is blocked, use `.\.venv\Scripts\python.exe` instead of `python` without changing system policy.

In a SECOND terminal in the same folder:
```powershell
.\.venv\Scripts\python.exe -m streamlit run frontend.py
```
Open http://localhost:8501 for the interface and http://127.0.0.1:8000/docs for API documentation. Keep demo mode bound to localhost only. Demo credentials are public strings, not secure authentication.

## First demonstration
1. Student A: ask `Aster private Python SQL study plan` — fictional own context can be retrieved.
2. Student B: ask the same — Aster context is excluded before retrieval.
3. Mentor: ask the same — the fixture explicitly assigns this mentor.
4. Admin: private profile text remains excluded; GET /admin/sources shows catalogue metadata.
5. Ask `volcanology submarine zirconium` — no supporting evidence is returned.

Switching account clears displayed history. Chat history is not sent to the backend in this milestone.

## Enable real generated answers
In .env set LLM_MODE=gemini, GOOGLE_API_KEY to your private key and GEMINI_MODEL to a model ID available in your account. Restart the backend. No provider account was created or tested here. Authorized retrieved snippets and the question are sent to Google when this mode is enabled; use fictional demo data until your data-sharing requirements are established.

## Sources and limitations
knowledge.json includes short original editorial summaries pointing to official documentation, plus clearly labelled fictional role fixtures. These are not scraped/verified copies of the linked pages. Only initial Python, SQL and data-analysis guidance is included. Six-domain / 23-role coverage remains to be built with reviewed sources, retrieval dates and provenance. TF-IDF is a transparent keyword baseline, not semantic embedding retrieval. The next milestone replaces it with persistent pgvector embeddings and evaluates relevance. LLM citations are prompted but not yet automatically verified. No grades, eligibility or career-fit predictions are calculated.

## Supabase integration
AUTH_MODE=supabase uses server-side /auth/v1/user verification and reads user_roles with the caller token (RLS applies). Configure SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY, matching your existing app schema. No service-role key is used. Role documents use those trusted roles. Private fixtures deliberately use fictional IDs and cannot become real profile access just by enabling Supabase. Production private retrieval requires user-scoped profile queries and server-verified mentor_assignments, not static fixture metadata. That work and tests against live RLS are pending.

## Deployment preparation
The Dockerfile starts FastAPI in production/Supabase mode and never embeds .env. Set secrets through the host. Do not deploy this milestone as a finished public service: rate limiting, real private record retrieval, semantic index, full source collection, operational limits and integration tests are outstanding. Configure HTTPS and approved frontend origins if adding direct browser API calls. Streamlit uses server-to-server HTTP. The current mentor/admin showcase is evidence access plus an admin catalogue API, not a complete management dashboard.

## CSV validation
```powershell
python scripts_validate_data.py "PATH_TO_YOUR_CSV"
```
Original stays untouched. Output removes exact duplicates only, flags missing/out-of-range values and is explicitly named unvalidated. Confirm score scales and dataset provenance before importing. Never embed all student CSV rows into the public knowledge base.

## Tests
```powershell
python -m pytest -q
```
Tests use fictional local accounts, require no credentials, and exercise authorization boundaries, role injection, assigned mentor retrieval and no-evidence behavior. Provider calls and live Supabase are not covered.

## Remaining one-week milestones
- Reviewed career documents across six domains, metadata and source evaluation.
- Persistent semantic embeddings / pgvector and reproducible ingestion.
- Real account login UI, own profile / assigned student retrieval under RLS.
- Quality/security evaluation, request limits and deployment.
- Explicit adapter change in the existing SmartCareer application; preserve its quota/history flow. Existing external source contract uses `type`, not `kind`, and sends only approved terms. It cannot carry private profile retrieval unchanged.
