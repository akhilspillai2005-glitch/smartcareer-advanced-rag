# SmartCareer V0.4 — Data and Retrieval Evaluation Evidence

**Repository:** https://github.com/akhilspillai2005-glitch/smartcareer-advanced-rag  
**Database project:** smartcareer-standalone-rag  
**Evidence date:** 2026-12-19

## 1. Data inventory and provenance

A live Supabase query of public.smartcareer_knowledge returned **15 knowledge records**. The vector index was rebuilt with index_knowledge.py; the subsequent database verification showed **15 rows in public.smartcareer_chunks with 15 non-null embeddings**, each 384 dimensions.

The 15 records consist of:
- **5 original records:** Python foundations, SQL/data-analyst study guidance, a fictional Student A study-plan fixture, mentor review guidance and an admin review checklist.
- **10 additional editorial summaries:** short authored summaries with official documentation URLs for Python data structures, Python modules, PostgreSQL SELECT, pandas, scikit-learn, FastAPI, Streamlit, LangChain RAG, Supabase vector columns and the Gemini API.

The public technical summaries reference official documentation pages (Python, PostgreSQL, pandas, scikit-learn, FastAPI, Streamlit, LangChain, Supabase and Google AI). They are **editorial summaries based on those reference pages**, not full-page crawls or copied documentation. The other three non-public records are internal demo/policy fixtures. The fictional student plan is test data, not a real student's record.

### 15-record source inventory

| # | Document | Source / reference | Category |
|---:|---|---|---|
| 1 | Python learning foundations | [Python tutorial](https://docs.python.org/3/tutorial/) | programming_fundamentals |
| 2 | SQL and data analyst study guidance | [PostgreSQL SQL tutorial](https://www.postgresql.org/docs/current/tutorial-sql.html) | database_and_data_analysis |
| 3 | Fictional student A study plan | internal_demo_fixture | student_demo_fixture |
| 4 | Mentor review guidance | internal_demo_policy | mentor_guidance |
| 5 | Admin knowledge review checklist | internal_demo_policy | admin_guidance |
| 6 | Python data structures overview | [Python data structures](https://docs.python.org/3/tutorial/datastructures.html) | programming_fundamentals |
| 7 | Python functions and modules | [Python modules](https://docs.python.org/3/tutorial/modules.html) | programming_fundamentals |
| 8 | PostgreSQL querying with SELECT | [PostgreSQL SELECT](https://www.postgresql.org/docs/current/tutorial-select.html) | database_and_data_analysis |
| 9 | Pandas getting started | [Pandas tutorials](https://pandas.pydata.org/docs/getting_started/intro_tutorials/) | data_analysis |
| 10 | Scikit-learn supervised learning | [Scikit-learn supervised learning](https://scikit-learn.org/stable/supervised_learning.html) | machine_learning |
| 11 | FastAPI request and response basics | [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/) | backend_development |
| 12 | Streamlit app fundamentals | [Streamlit getting started](https://docs.streamlit.io/get-started) | app_development |
| 13 | LangChain retrieval-augmented generation | [LangChain RAG tutorial](https://python.langchain.com/docs/tutorials/rag/) | rag_and_llm |
| 14 | Supabase vector columns | [Supabase vector columns](https://supabase.com/docs/guides/ai/vector-columns) | rag_and_database |
| 15 | Google Gemini API overview | [Gemini API documentation](https://ai.google.dev/gemini-api/docs) | llm_integration |

### Collection and metadata dates

The official URLs above were used as references while authoring concise topic summaries. The records were inserted into Supabase as knowledge content; the project did not run a full web crawler or retain complete source-page snapshots. Internal demo records were authored as local fixtures/policy guidance.

The date value shown below is **2026-12-19, the metadata preparation/import date**, not the original publication date of the linked documentation.

## 2. Supabase schema and metadata

The live tables used by the project are:

| Table | Columns | Purpose |
|---|---|---|
| public.smartcareer_knowledge | id bigint, content text, metadata jsonb | Original knowledge documents and metadata |
| public.smartcareer_chunks | id bigint, content text, metadata jsonb, embedding vector(384) | Chunk text, copied metadata and vector embedding |

The source, date, category, title, status and visibility values are keys inside the JSONB metadata object, not separate relational columns. The embedding column stores 384-dimensional vectors. The tables have RLS enabled; the demo backend also applies its own visibility/role filter before retrieval. This evidence does not claim that production student-level RLS policies have been completed.

### Live sample rows from public.smartcareer_knowledge

The following values were returned by a read-only SQL query against the connected Supabase project.

| id | title | source | date | category |
|---:|---|---|---|---|
| 1 | Python learning foundations | https://docs.python.org/3/tutorial/ | 2026-12-19 | programming_fundamentals |
| 2 | SQL and data analyst study guidance | https://www.postgresql.org/docs/current/tutorial-sql.html | 2026-12-19 | database_and_data_analysis |
| 3 | Fictional student A study plan | internal_demo_fixture | 2026-12-19 | student_demo_fixture |
| 6 | Python data structures overview | https://docs.python.org/3/tutorial/datastructures.html | 2026-12-19 | programming_fundamentals |
| 8 | PostgreSQL querying with SELECT | https://www.postgresql.org/docs/current/tutorial-select.html | 2026-12-19 | database_and_data_analysis |

## 3. Cleaning and preparation

The source material was organized into records with a title, content and JSONB metadata. Metadata completeness was checked for all 15 knowledge records; each had the required source, date and category values, alongside title/status/visibility fields used by the app. Public technical records link to official documentation; internal fixtures are labelled with internal source identifiers and their access metadata is preserved.

**Cleaning procedure documented for repeatable ingestion:**
1. Trim leading/trailing whitespace and collapse repeated whitespace.
2. Normalize line endings to LF while preserving code blocks and meaningful punctuation.
3. Reject records with an empty title or content.
4. Validate the presence of source, date, category, status and visibility.
5. Check public reference URLs and distinguish them from internal fixture sources.
6. Compare normalized titles/content for exact duplicates; review near-duplicates rather than deleting automatically.
7. Preserve private/role-scoped fixture visibility and role/owner metadata.
8. Record before/after row counts and any rejected duplicates in an import log.

**Cleaning evidence limitation:** the project evidence confirms record/metadata preparation and the 15-row database state, but it does not contain a before/after raw-text cleaning log or a duplicate-removal report. Therefore, this report does not claim that a measured number of duplicates or malformed text records was removed. The listed steps define the repeatable validation/cleaning procedure; a before/after audit should be added in the next data refresh.

## 4. Chunking and embedding

The repository indexer uses LangChain RecursiveCharacterTextSplitter with:
- Chunk size: **900 characters**
- Chunk overlap: **120 characters**
- Embedding model: sentence-transformers/all-MiniLM-L6-v2
- Embedding size: **384 dimensions**
- Vector storage: Supabase PostgreSQL vector(384)

The indexer rebuilds smartcareer_chunks from the knowledge records and stores each chunk's content, metadata and embedding. The verified run indexed 15 passages; the subsequent database check showed 15 chunk rows and 15 non-null 384-dimensional embeddings. At this small size the query uses exact vector-distance ordering; no HNSW/IVFFlat index is claimed.

## 5. Retrieval implementation and pgvector verification

The evaluation script imports:

    from backend.semantic_search import search

For each test question it calls:

    matches = search(question, user, allowed, settings.supabase_db_url)

This calls backend/semantic_search.py directly. The function opens a PostgreSQL connection to Supabase and runs a SQL query using the pgvector operator:

    embedding OPERATOR(extensions.<=>) %s::extensions.vector

The <=> operator calculates cosine distance for the stored pgvector embeddings. The function converts distance to similarity with 1 - distance, filters to distance <= 0.70, orders by distance and returns up to four rows. The evaluation script records the first three.

**Conclusion:** the reported evaluation was executed through the Supabase pgvector path. It was not a TF-IDF evaluation. The script calls the pgvector search function directly rather than switching through the RETRIEVAL_MODE router setting, so the direct code path is explicit and inspectable.

The test identity was Principal("student-a", {"student"}); the backend's allowed() function filtered documents before vector search. This is application-level filtering in the local demo.

## 6. Ten-question retrieval evaluation

**Metric:** Hit@k is a hit when the expected source appears within the first k retrieved results. Similarity values below are the actual values written to retrieval_evaluation_results.csv. Empty result slots mean the distance threshold returned fewer than three candidates.

| ID | Test question | Expected source | Retrieved top 1 (score) | Retrieved top 2 (score) | Retrieved top 3 (score) | Hit@3 |
|---|---|---|---|---|---|---|
| Q01 | What are the main foundations a beginner should learn in Python? | Python learning foundations | Python learning foundations (0.7794) | Python data structures overview (0.6100) | Python functions and modules (0.4238) | HIT |
| Q02 | Which Python collection types should I practise, and what are they used for? | Python data structures overview | Python data structures overview (0.6053) | Python learning foundations (0.4216) | Python functions and modules (0.4207) | HIT |
| Q03 | How do Python functions and modules help organise reusable code? | Python functions and modules | Python functions and modules (0.8390) | Python data structures overview (0.4346) | Python learning foundations (0.4085) | HIT |
| Q04 | Which SQL operations are useful for a beginner data analyst? | SQL and data analyst study guidance | SQL and data analyst study guidance (0.5973) | PostgreSQL querying with SELECT (0.4960) | Fictional student A study plan (0.4291) | HIT |
| Q05 | How can I retrieve, filter and sort rows in PostgreSQL? | PostgreSQL querying with SELECT | PostgreSQL querying with SELECT (0.4031) | — | — | HIT |
| Q06 | What can pandas DataFrames help me do during data analysis? | Pandas getting started | Pandas getting started (0.7168) | Python learning foundations (0.3685) | Fictional student A study plan (0.3094) | HIT |
| Q07 | What is the basic workflow for supervised machine learning? | Scikit-learn supervised learning | Scikit-learn supervised learning (0.5568) | Python learning foundations (0.3830) | SQL and data analyst study guidance (0.3492) | HIT |
| Q08 | How do I create an API endpoint with request validation in Python? | FastAPI request and response basics | FastAPI request and response basics (0.5380) | — | — | HIT |
| Q09 | How does a RAG application retrieve context before generating an answer? | LangChain retrieval-augmented generation | LangChain retrieval-augmented generation (0.5292) | — | — | HIT |
| Q10 | How can embeddings be stored and searched in Supabase PostgreSQL? | Supabase vector columns | Supabase vector columns (0.6854) | — | — | HIT |

### Results summary

| Metric | Result |
|---|---:|
| Test questions | 10 |
| Expected source at rank 1 | 10/10 |
| Hit@1 | 100% |
| Hit@3 | 100% |
| Misses | 0 |
| Mean top-1 similarity | 0.6250 |

This is a small, manually authored test set. A 100% result on these ten questions does not establish broad accuracy, robustness or production readiness. Q04 and Q06 also show that unrelated/less relevant candidates can appear below the expected top-ranked source. Some questions returned fewer than three matches because of the configured distance cutoff.

## 7. Additional robustness tests — proposed, not yet run

The following questions should be added to a second evaluation batch. They are intentionally not assigned similarity scores or hit/miss labels because they have not been run.

| Test type | Proposed question | Expected behavior |
|---|---|---|
| Paraphrase | I'm new to Python. What should I learn first before building small programs? | Retrieve Python learning foundations |
| Paraphrase | Can you explain lists, tuples, sets and dictionaries and when to use each? | Retrieve Python data structures overview |
| Paraphrase | What's the easiest way to select only matching records and sort query output in Postgres? | Retrieve PostgreSQL querying with SELECT |
| Paraphrase | How can I use a DataFrame to inspect and prepare a dataset? | Retrieve Pandas getting started |
| Paraphrase | What steps are involved in training a supervised model with labelled examples? | Retrieve Scikit-learn supervised learning |
| Paraphrase | How do I validate JSON input in a Python web API? | Retrieve FastAPI request and response basics |
| Out of scope | What are today's top job vacancies in Kochi and their application deadlines? | State that live/current vacancy data is not connected; do not invent results |
| Out of scope | What is the current price of a specific stock right now? | Route to current-information handling; do not fabricate a live price |
| Out of scope | What is my personal CGPA and how many backlogs do I have? | Do not infer or disclose personal data; require authorized connected student data |
| Out of scope | Give me the latest 2026 university admission deadline for a course. | State that current deadline verification is unavailable without a live source |

## 8. Limitations and next steps

- Increase the evaluation set with paraphrases, spelling variations, ambiguous questions and negative/out-of-scope examples.
- Record answer correctness and citation faithfulness separately from retrieval Hit@k.
- Add a durable knowledge_id mapping between chunks and source records if document-level traceability is required; the present chunk schema stores copied metadata but no explicit foreign-key column.
- Keep proposed editorial summaries under human review before treating them as verified guidance.
- Add a genuine before/after cleaning log and repeatable ingestion report.
- Configure and test production Supabase RLS policies before using real student records.
- A public hosted demo is not currently provided; the Streamlit/FastAPI URLs in the local instructions are localhost-only.
