"""
Step 3: Interactive RAG Chat
Chat with your documents — conversation memory means follow-up questions work naturally.
"""

import chromadb
from llama_index.core import VectorStoreIndex, Settings
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding


# ---------------------------------------------------------------------------
# 1. Configure models
# ---------------------------------------------------------------------------
Settings.llm = Ollama(model="llama3.2:1b", request_timeout=120.0)
Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text",
    base_url="http://localhost:11434",
)

# ---------------------------------------------------------------------------
# 2. Load existing index from ChromaDB
# ---------------------------------------------------------------------------
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("pydata_demo")
vector_store = ChromaVectorStore(chroma_collection=collection)
index = VectorStoreIndex.from_vector_store(vector_store)

# ---------------------------------------------------------------------------
# 3. Create a chat engine with conversation memory
#    "condense_plus_context" rewrites follow-up questions into standalone
#    queries so the retrieval step always gets relevant context.
# ---------------------------------------------------------------------------
chat_engine = index.as_chat_engine(
    chat_mode="condense_plus_context",
    similarity_top_k=3,
)

# ---------------------------------------------------------------------------
# 4. Interactive loop
# ---------------------------------------------------------------------------
print("=" * 60)
print("  RAG CHAT — ask questions about your documents")
print("  Type 'quit' or 'exit' to stop")
print("=" * 60)

while True:
    try:
        user_input = input("\nYou: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nBye!")
        break

    if not user_input:
        continue
    if user_input.lower() in ("quit", "exit", "q"):
        print("Bye!")
        break

    response = chat_engine.chat(user_input)
    print(f"\nAssistant: {response}")
