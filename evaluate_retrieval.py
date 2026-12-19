import csv
from backend.main import Principal, allowed, settings
from backend.semantic_search import search

QUESTIONS = [
    ("Q01", "What are the main foundations a beginner should learn in Python?", "Python learning foundations"),
    ("Q02", "Which Python collection types should I practise, and what are they used for?", "Python data structures overview"),
    ("Q03", "How do Python functions and modules help organise reusable code?", "Python functions and modules"),
    ("Q04", "Which SQL operations are useful for a beginner data analyst?", "SQL and data analyst study guidance"),
    ("Q05", "How can I retrieve, filter and sort rows in PostgreSQL?", "PostgreSQL querying with SELECT"),
    ("Q06", "What can pandas DataFrames help me do during data analysis?", "Pandas getting started"),
    ("Q07", "What is the basic workflow for supervised machine learning?", "Scikit-learn supervised learning"),
    ("Q08", "How do I create an API endpoint with request validation in Python?", "FastAPI request and response basics"),
    ("Q09", "How does a RAG application retrieve context before generating an answer?", "LangChain retrieval-augmented generation"),
    ("Q10", "How can embeddings be stored and searched in Supabase PostgreSQL?", "Supabase vector columns"),
]

user = Principal("student-a", {"student"})
results = []
hits = 0

for qid, question, expected in QUESTIONS:
    matches = search(question, user, allowed, settings.supabase_db_url)
    top3 = matches[:3]
    titles = [
        (doc.metadata or {}).get("title", "TITLE_NOT_FOUND")
        for score, doc in top3
    ]

    hit = expected in titles
    hits += int(hit)

    row = {
        "question_id": qid,
        "question": question,
        "expected_source": expected,
        "top1_document": titles[0] if len(titles) > 0 else "",
        "top1_similarity": f"{top3[0][0]:.4f}" if len(top3) > 0 else "",
        "top2_document": titles[1] if len(titles) > 1 else "",
        "top2_similarity": f"{top3[1][0]:.4f}" if len(top3) > 1 else "",
        "top3_document": titles[2] if len(titles) > 2 else "",
        "top3_similarity": f"{top3[2][0]:.4f}" if len(top3) > 2 else "",
        "result": "HIT" if hit else "MISS",
    }
    results.append(row)

    print(f"\n{qid}: {row['result']}")
    for score, doc in top3:
        print(f"  {(doc.metadata or {}).get('title', 'TITLE_NOT_FOUND')} | {score:.4f}")

with open("retrieval_evaluation_results.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("\n========== SUMMARY ==========")
print(f"Questions: {len(QUESTIONS)}")
print(f"Hits: {hits}")
print(f"Misses: {len(QUESTIONS) - hits}")
print(f"Hit rate: {hits / len(QUESTIONS) * 100:.2f}%")
print("Saved: retrieval_evaluation_results.csv")
