"""
Step 2: Single-shot Q&A
Load the ChromaDB index, run a query, and show the answer with source attribution.
"""

import chromadb
from llama_index.core import VectorStoreIndex, Settings
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding


# ---------------------------------------------------------------------------
# 1. Configure models (same as ingestion)
# ---------------------------------------------------------------------------
Settings.llm = Ollama(model="llama3.2:1b", request_timeout=120.0)
Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text",
    base_url="http://localhost:11434",
)

# ---------------------------------------------------------------------------
# 2. Re-connect to the existing ChromaDB collection
# ---------------------------------------------------------------------------
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("pydata_demo")
vector_store = ChromaVectorStore(chroma_collection=collection)

# Reconstruct the index from the stored vectors (no re-embedding needed)
index = VectorStoreIndex.from_vector_store(vector_store)

# ---------------------------------------------------------------------------
# 3. Create a query engine and ask a question
# ---------------------------------------------------------------------------
query_engine = index.as_query_engine(similarity_top_k=3)

question = "What are the main topics covered in this document?"
print(f"Question: {question}\n")

response = query_engine.query(question)
print(f"Answer:\n{response}\n")

# ---------------------------------------------------------------------------
# 4. Show which source chunks were used (great for understanding RAG!)
# ---------------------------------------------------------------------------
print("=" * 60)
print("SOURCE CHUNKS RETRIEVED")
print("=" * 60)
for i, node in enumerate(response.source_nodes):
    score = f"{node.score:.3f}" if node.score is not None else "N/A"
    file_name = node.metadata.get("file_name", "unknown")
    page = node.metadata.get("page_label", "?")
    print(f"\n--- Source {i + 1} | score: {score} | file: {file_name} | page: {page} ---")
    print(node.text[:300])
    print("...")
