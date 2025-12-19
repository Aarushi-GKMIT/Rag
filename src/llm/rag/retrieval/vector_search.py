from sqlalchemy import text
from src.shared.db import engine

def retrieve_top_k_chunks(query_embedding: list[float], k: int = 5):
    search_query = text("""
        SELECT chunk_text
        FROM document_chunk_and_embedding
        ORDER BY embedding <=> (:query_embedding)::vector
        LIMIT :k
    """)

    with engine.connect() as conn:
        results = conn.execute(
            search_query,
            {
                "query_embedding": query_embedding,
                "k": k
            }
        ).fetchall()

    return [row[0] for row in results]