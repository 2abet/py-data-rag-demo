"""
Step 1: Document Ingestion
Load PDFs from data/ folder, split into chunks, embed with Ollama, store in ChromaDB.
"""

import chromadb
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext, Settings
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding



# 1. Configure the LLM and embedding model (both running locally via Ollama)

Settings.llm = Ollama(model="llama3.2:1b", request_timeout=120.0)
Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text",
    base_url="http://localhost:11434",
)

# Optional: tune chunking for documents
# Settings.chunk_size = 512
# Settings.chunk_overlap = 50


# 2. Load documents from the data/ folder

print("Loading documents from data/ ...")
documents = SimpleDirectoryReader("data").load_data()
print(f"  → Loaded {len(documents)} page(s) / chunk(s)")

for i, doc in enumerate(documents[:5]):
    preview = doc.text[:80].replace("\n", " ")
    print(f"  [{i}] {doc.metadata.get('file_name', '?'):30s}  {preview}...")


# 3. Set up ChromaDB (persistent, on-disk vector store)

print("\nCreating ChromaDB collection ...")
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("pydata_demo")
vector_store = ChromaVectorStore(chroma_collection=collection)
storage_context = StorageContext.from_defaults(vector_store=vector_store)


# 4. Build the index — this embeds every chunk and stores it in ChromaDB

print("Embedding documents and storing in ChromaDB ...")
index = VectorStoreIndex.from_documents(
    documents,
    storage_context=storage_context,
    show_progress=True,
)

print(f"\n Ingestion complete!  {len(documents)} chunks stored in ./chroma_db")
