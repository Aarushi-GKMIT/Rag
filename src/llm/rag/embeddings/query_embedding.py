import google.generativeai as genai
from src.shared.config import Config
genai.configure(api_key=Config.GOOGLE_API_KEY)

def create_query_embedding(query: str) -> list[float]:
    response = genai.embed_content(
        model="models/embedding-001",
        content=query,
        task_type="retrieval_query"
    )
    return response["embedding"]
