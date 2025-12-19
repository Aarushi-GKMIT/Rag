from src.llm.rag.embeddings.query_embedding import create_query_embedding
from src.llm.rag.retrieval.vector_search import retrieve_top_k_chunks
from src.llm.rag.generation.gemini_llm import generate_answer

def build_context(chunks: list[str]) -> str:
    return "\n\n---\n\n".join(chunks)

def run_rag(query: str, top_k: int = 5) -> str:
    query_embedding = create_query_embedding(query)

    chunks = retrieve_top_k_chunks(query_embedding, top_k)

    if not chunks:
        return "No relevant context found."

    context = build_context(chunks)

    return generate_answer(query, context)