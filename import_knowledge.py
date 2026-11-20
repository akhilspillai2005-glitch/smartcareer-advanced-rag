import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

root = Path(__file__).resolve().parent
load_dotenv(root / ".env")

db_url = os.getenv("SUPABASE_DB_URL")
if not db_url:
    raise SystemExit("SUPABASE_DB_URL is missing from .env.")

rows = json.loads(
    (root / "data" / "knowledge.json").read_text(encoding="utf-8")
)

inserted = 0
with psycopg.connect(db_url, sslmode="require", connect_timeout=10) as conn:
    with conn.cursor() as cur:
        cur.execute(
            "LOCK TABLE public.smartcareer_knowledge IN SHARE ROW EXCLUSIVE MODE"
        )
        for row in rows:
            content = row["text"]
            metadata = Jsonb({key: value for key, value in row.items() if key != "text"})
            cur.execute(
                """
                INSERT INTO public.smartcareer_knowledge (content, metadata)
                SELECT %s, %s
                WHERE NOT EXISTS (
                    SELECT 1 FROM public.smartcareer_knowledge
                    WHERE content = %s AND metadata = %s
                )
                """,
                (content, metadata, content, metadata),
            )
            inserted += cur.rowcount

print(f"Import complete. Checked {len(rows)} documents and inserted {inserted}.")