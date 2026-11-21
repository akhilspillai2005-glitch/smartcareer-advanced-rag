"""Rebuild the vector index from the imported SmartCareer knowledge documents."""

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from psycopg.types.json import Jsonb

from backend.main import settings
from backend.semantic_search import connect, embed, vector_literal


def main():
    with connect(settings.supabase_db_url) as conn:
        rows = conn.execute(
            "SELECT content, metadata FROM public.smartcareer_knowledge ORDER BY id"
        ).fetchall()

    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=120)
    chunks = splitter.split_documents([
        Document(page_content=text, metadata=metadata) for text, metadata in rows
    ])
    if not chunks:
        raise SystemExit("Import your knowledge documents before building the index.")
    vectors = embed([chunk.page_content for chunk in chunks])
    records = [
        (chunk.page_content, Jsonb(chunk.metadata), vector_literal(vector))
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]

    with connect(settings.supabase_db_url) as conn, conn.cursor() as cur:
        cur.execute("LOCK TABLE public.smartcareer_chunks IN SHARE ROW EXCLUSIVE MODE")
        cur.execute("DELETE FROM public.smartcareer_chunks")
        cur.executemany(
            """
            INSERT INTO public.smartcareer_chunks (content, metadata, embedding)
            VALUES (%s, %s, %s::extensions.vector)
            """,
            records,
        )
    print(f"Indexed {len(chunks)} passages in Supabase pgvector.")


if __name__ == "__main__":
    main()
