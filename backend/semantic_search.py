"""Rank authorized SmartCareer passages using Supabase pgvector."""

from functools import lru_cache

import psycopg
from fastapi import HTTPException
from langchain_core.documents import Document


@lru_cache(maxsize=1)
def embedding_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def embed(texts):
    return embedding_model().encode(texts, normalize_embeddings=True).tolist()


def vector_literal(vector):
    return "[" + ",".join(map(str, vector)) + "]"


def connect(db_url):
    if not db_url:
        raise HTTPException(503, "Set SUPABASE_DB_URL to use pgvector retrieval.")
    return psycopg.connect(db_url, sslmode="require", connect_timeout=10)


def search(question, user, allowed, db_url):
    try:
        with connect(db_url) as conn:
            # Both reads see the same index version, including during a rebuild.
            conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            rows = conn.execute(
                "SELECT id, metadata FROM public.smartcareer_chunks"
            ).fetchall()
            if not rows:
                raise HTTPException(503, "The vector index is empty. Run index_knowledge.py.")
            permitted = [row_id for row_id, metadata in rows if allowed(metadata, user)]
            if not permitted:
                return []
            query_vector = vector_literal(embed([question])[0])
            matches = conn.execute(
                """
                SELECT content, metadata, 1 - distance AS similarity
                FROM (
                    SELECT id, content, metadata,
                           embedding OPERATOR(extensions.<=>) %s::extensions.vector AS distance
                    FROM public.smartcareer_chunks
                    WHERE id = ANY(%s::bigint[])
                ) AS candidates
                WHERE distance <= 0.70
                ORDER BY distance, id
                LIMIT 4
                """,
                (query_vector, permitted),
            ).fetchall()
    except psycopg.Error as exc:
        raise HTTPException(503, "Supabase vector search is unavailable.") from exc
    return [(float(score), Document(page_content=text, metadata=meta)) for text, meta, score in matches]
