# SmartCareer Advanced Intent-Based RAG

**Individual Phase II internship submission · Akhil S Pillai**

SmartCareer answers general questions with Gemini and grounds career guidance in documents retrieved from Supabase. The Streamlit interface shows the passages used for career questions. Demo accounts let a reviewer check that Student A's fictional private study plan is available to Student A and excluded for Student B.

## How it works

| Question | Backend behavior |
| --- | --- |
| General knowledge | The intent router selects the Gemini general-answer path. |
| Career guidance | FastAPI checks passage permissions, Supabase pgvector ranks the permitted passages, and Gemini answers using the retrieved evidence. |
| Current information or exact student statistics | The app explains which data source would be needed. |

Supabase stores the original documents and a separate index of 384-dimensional passage embeddings. The indexer and question search use the same local MiniLM embedding model. Set `RETRIEVAL_MODE=pgvector` to enable cosine search in PostgreSQL. For a quick database-only check, `RETRIEVAL_MODE=tfidf` reads the source table and ranks passages in Python.

## Run locally on Windows

Use PowerShell from the repository root. Install the requirements in an active virtual environment and create a local `.env` if needed.

```powershell
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Run [supabase/advanced_rag.sql](supabase/advanced_rag.sql) in your own Supabase project's SQL Editor. Set the following in the local `.env`:

| Setting | Local demo value |
| --- | --- |
| `APP_ENV` | `local` |
| `AUTH_MODE` | `demo` |
| `SUPABASE_DB_URL` | The project's PostgreSQL Session pooler URI |
| `LLM_MODE` | `gemini` |
| `GOOGLE_API_KEY` | Your Gemini API key |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite`, or an available model supporting structured output |
| `RETRIEVAL_MODE` | `pgvector` |
| `API_URL` | `http://127.0.0.1:8004` |

Keep the filled `.env` private. Set `LLM_MODE=extractive` to display retrieved passages without calling Gemini.

Import the seed documents, build the vector index, and start FastAPI. The first indexing run downloads the MiniLM model. Run the indexer again when the source documents change.

```powershell
python .\import_knowledge.py
python .\index_knowledge.py
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8004
```

From a second terminal with the same environment active:

```powershell
$env:API_URL = "http://127.0.0.1:8004"
python -m streamlit run .\frontend.py --server.address 127.0.0.1 --server.port 8504
```

Open [Streamlit](http://127.0.0.1:8504) and check that the sidebar reports Gemini and Supabase pgvector.

## Mentor demo

| Ask | What to check |
| --- | --- |
| What causes a rainbow? | A general answer without SmartCareer source cards |
| What Python and SQL skills should I learn for data analysis? | A career answer with retrieved source cards |
| What does Aster's private Python and SQL study plan recommend? | Student A can see the fictional plan. Student B cannot. |

The earlier Supabase + TF-IDF demo returned HTTP 200 for both fictional accounts and excluded Student A's private plan for Student B. The pgvector path should be verified against your Supabase project using the steps above. This repository is a local internship demo using fictional fixtures.
