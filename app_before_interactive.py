import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from src.data_loader import load_all_documents
from src.vectorstore import FaissVectorStore
from src.search import RAGSearch

# Example usage
if __name__ == "__main__":
    docs = load_all_documents("data")
    store = FaissVectorStore("faiss_store")

    faiss_path = os.path.join("faiss_store", "faiss.index")
    metadata_path = os.path.join("faiss_store", "metadata.pkl")
    if os.path.exists(faiss_path) and os.path.exists(metadata_path):
        store.load()
    else:
        print("[INFO] Building vector store for first run...")
        store.build_from_documents(docs)

    rag_search = RAGSearch()

    while True:
        query = input("Ask a question, or type 'exit': ").strip()
        if query.lower() == "exit":
            print("Goodbye!")
            break
        if not query:
            print("Please enter a question.")
            continue

        summary = rag_search.search_and_summarize(query, top_k=3)
        print("\nAnswer:")
        print(summary)
        print()