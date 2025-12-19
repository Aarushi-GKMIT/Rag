import json
import PyPDF2
import google.generativeai as genai
from sqlalchemy import text
from src.shared.db import engine
from src.shared.config import Config

genai.configure(api_key=Config.GOOGLE_API_KEY)

def extract_text_from_pdf(file_path: str) -> str:
    pdf_text = ""
    with open(file_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            pdf_text += page.extract_text() or ""
    return pdf_text


def get_all_documents():
    query = text("SELECT id, document_path FROM documents")
    with engine.connect() as conn:
        return conn.execute(query).fetchall()


def document_already_ingested(document_id: int) -> bool:
    query = text("""
        SELECT 1
        FROM document_chunk_and_embedding
        WHERE document_id = :document_id
        LIMIT 1
    """)
    with engine.connect() as conn:
        result = conn.execute(query, {"document_id": document_id}).fetchone()

    return result is not None

def chunk_text(text_data: str, chunk_size=200, overlap=20):
    chunks = []
    start = 0

    while start < len(text_data):
        end = start + chunk_size
        chunks.append(text_data[start:end])
        start = end - overlap

    return chunks


def create_embedding(text: str) -> list[float]:
    response = genai.embed_content(
        model="models/embedding-001",
        content=text,
        task_type="retrieval_document"
    )
    return response["embedding"]


def save_chunks_with_embeddings(document_id: int, chunks: list[str]):
    insert_query = text("""
        INSERT INTO document_chunk_and_embedding
        (document_id, chunk_index, chunk_text, embedding, metadata)
        VALUES (:document_id, :chunk_index, :chunk_text, :embedding, CAST(:metadata AS JSONB))
    """)

    metadata = {
        "chunk_size": 200,
        "chunk_overlap": 20,
        "embedding_size": 768,
        "embedding_model": "models/embedding-001"
    }

    with engine.begin() as conn:
        for idx, chunk in enumerate(chunks):
            embedding = create_embedding(chunk)

            conn.execute(
                insert_query,
                {
                    "document_id": document_id,
                    "chunk_index": idx,
                    "chunk_text": chunk,
                    "embedding": embedding,
                    "metadata": json.dumps(metadata)
                }
            )

    print(f"Saved {len(chunks)} chunks with embeddings for document {document_id}")


def process_all_documents():
    documents = get_all_documents()

    if not documents:
        print("No documents found.")
        return

    for doc_id, document_path in documents:

        if document_already_ingested(doc_id):
            print(f"Skipping document ID {doc_id} (already ingested)")
            continue

        print(f"\nProcessing document ID {doc_id}")

        try:
            pdf_text = extract_text_from_pdf(document_path)

            if not pdf_text.strip():
                print(f"No text found in {document_path}")
                continue

            chunks = chunk_text(pdf_text)
            save_chunks_with_embeddings(doc_id, chunks)

        except Exception as e:
            print(f"Error processing {document_path}: {e}")


if __name__ == "__main__":
    process_all_documents()
