from src.llm.rag.pipeline.rag_pipeline import run_rag

if __name__ == "__main__":
    while True:
        query = input("\nAsk a question (or 'exit'): ")

        if query.lower() == "exit":
            break

        answer = run_rag(query)
        print("\nAnswer:\n", answer)