# Imports Explained

This document explains the imports used in these three scripts:

- `01_ingest.py`
- `02_query.py`
- `03_chat.py`

All three scripts use the same local RAG stack:

- `chromadb` for persistent vector storage
- `llama_index` for indexing, retrieval, and chat orchestration
- Ollama integrations for the local LLM and embedding model

## Shared Imports

These imports appear in all three scripts.

### `import chromadb`

This imports the ChromaDB Python client.

Why it is needed:

- It opens the local on-disk database in `./chroma_db`
- It creates or reconnects to the `pydata_demo` collection
- It provides the persistent storage layer for embeddings and metadata

How it is used:

```python
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("pydata_demo")
```

Without this import, the scripts would have no direct connection to the vector database.

### `from llama_index.core import VectorStoreIndex, Settings`

These are core LlamaIndex classes used across the project.

#### `Settings`

`Settings` is the global configuration object for LlamaIndex.

Why it is needed:

- It sets the default LLM used for answer generation
- It sets the default embedding model used for document and query embeddings

How it is used:

```python
Settings.llm = Ollama(model="llama3.2:1b", request_timeout=120.0)
Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text",
    base_url="http://localhost:11434",
)
```

This matters because retrieval only works properly when the same embedding setup is used consistently.

#### `VectorStoreIndex`

`VectorStoreIndex` is LlamaIndex's main abstraction for a vector-backed document index.

Why it is needed:

- In `01_ingest.py`, it builds the index from documents and writes vectors into ChromaDB
- In `02_query.py` and `03_chat.py`, it reconstructs the index from the existing vector store so the app can query without re-ingesting documents

How it is used:

```python
index = VectorStoreIndex.from_documents(...)
```

or:

```python
index = VectorStoreIndex.from_vector_store(vector_store)
```

### `from llama_index.vector_stores.chroma import ChromaVectorStore`

This is the adapter that connects LlamaIndex to ChromaDB.

Why it is needed:

- ChromaDB stores the raw vectors and metadata
- LlamaIndex expects a vector store interface it can read from and write to
- `ChromaVectorStore` bridges those two layers

How it is used:

```python
vector_store = ChromaVectorStore(chroma_collection=collection)
```

Without this adapter, LlamaIndex would not know how to use the Chroma collection.

### `from llama_index.llms.ollama import Ollama`

This imports the LlamaIndex wrapper for Ollama-hosted language models.

Why it is needed:

- It lets the scripts call a local LLM through Ollama instead of a hosted API
- It powers answer generation in the query and chat flows
- It is also configured during ingestion so LlamaIndex has a complete model setup

How it is used:

```python
Settings.llm = Ollama(model="llama3.2:1b", request_timeout=120.0)
```

The configured model in this repo is `llama3.2:1b`.

### `from llama_index.embeddings.ollama import OllamaEmbedding`

This imports the LlamaIndex wrapper for Ollama embedding models.

Why it is needed:

- During ingestion, it converts document chunks into vectors
- During query and chat, it converts the user's question into the same vector space
- Using the same embedding model at both stages keeps retrieval consistent

How it is used:

```python
Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text",
    base_url="http://localhost:11434",
)
```

The configured embedding model in this repo is `nomic-embed-text`.

## Script-Specific Imports

Only `01_ingest.py` has additional imports beyond the shared set.

### `from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext, Settings`

In `01_ingest.py`, the import from `llama_index.core` includes two extra names: `SimpleDirectoryReader` and `StorageContext`.

#### `SimpleDirectoryReader`

Why it is needed:

- It loads documents from the `data/` folder
- It handles file reading so the script does not need custom PDF parsing logic in the demo code

How it is used:

```python
documents = SimpleDirectoryReader("data").load_data()
```

In this repo, it is the ingestion entry point for all files placed in `data/`.

#### `StorageContext`

Why it is needed:

- It tells LlamaIndex where to store the index data
- It binds the `ChromaVectorStore` instance into the indexing pipeline

How it is used:

```python
storage_context = StorageContext.from_defaults(vector_store=vector_store)
```

Then it is passed into index creation:

```python
index = VectorStoreIndex.from_documents(
    documents,
    storage_context=storage_context,
    show_progress=True,
)
```

This is specific to ingestion because only ingestion writes new vectors into storage.

## Why `02_query.py` Has Fewer Imports

`02_query.py` does not import `SimpleDirectoryReader` or `StorageContext` because it does not load raw documents and does not build a fresh index from files.

Instead, it:

1. Reopens the existing Chroma collection
2. Wraps it in `ChromaVectorStore`
3. Reconstructs the index with `VectorStoreIndex.from_vector_store(...)`
4. Calls `index.as_query_engine(...)`

That is why its imports are smaller than the ingestion script.

## Why `03_chat.py` Uses the Same Imports as `02_query.py`

`03_chat.py` has the same import set as `02_query.py` because both scripts start from an already-built vector store.

The difference is not in the imports. The difference is what they do with the reconstructed index:

- `02_query.py` creates a query engine for one-shot Q&A
- `03_chat.py` creates a chat engine for multi-turn interaction

So the same imports support two different high-level interfaces:

```python
query_engine = index.as_query_engine(similarity_top_k=3)
```

and:

```python
chat_engine = index.as_chat_engine(
    chat_mode="condense_plus_context",
    similarity_top_k=3,
)
```

## Import Summary Table

| Import | 01_ingest.py | 02_query.py | 03_chat.py | Purpose |
|---|---|---|---|---|
| `import chromadb` | Yes | Yes | Yes | Open the local Chroma database |
| `VectorStoreIndex` | Yes | Yes | Yes | Build or reopen the vector-backed index |
| `Settings` | Yes | Yes | Yes | Configure the default LLM and embedding model |
| `ChromaVectorStore` | Yes | Yes | Yes | Connect LlamaIndex to ChromaDB |
| `Ollama` | Yes | Yes | Yes | Use the local LLM through Ollama |
| `OllamaEmbedding` | Yes | Yes | Yes | Use the local embedding model through Ollama |
| `SimpleDirectoryReader` | Yes | No | No | Load raw files from `data/` |
| `StorageContext` | Yes | No | No | Tell LlamaIndex where to persist vectors during ingestion |

## Bottom Line

The imports follow the responsibilities of each script:

- `01_ingest.py` needs file-loading and storage-writing imports because it creates the index
- `02_query.py` only needs retrieval-related imports because it reads from an existing index
- `03_chat.py` uses the same retrieval setup as `02_query.py`, but switches from one-shot querying to conversational chat