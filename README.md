# PyData RAG Demo

Small local Retrieval-Augmented Generation (RAG) demo built with LlamaIndex, ChromaDB, and Ollama.

The project shows the three core stages of a simple RAG workflow:

1. Ingest PDF documents from `data/`
2. Store embeddings in a local ChromaDB database
3. Query or chat against those documents with a local LLM

## What This Demo Uses

- `llama3.2:1b` via Ollama for generation
- `nomic-embed-text` via Ollama for embeddings
- ChromaDB for persistent vector storage
- LlamaIndex for document loading, indexing, retrieval, and chat

Everything runs locally.

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) or another way to install the project dependencies
- [Ollama](https://ollama.com/) running locally on `http://localhost:11434`

Pull the models used by the scripts before running anything:

```powershell
ollama pull llama3.2:1b
ollama pull nomic-embed-text
```

## Install

From the project root:

```powershell
uv sync
```

If you want to generate the sample PDF as well, install the dev dependencies:

```powershell
uv sync --group dev
```

## Quick Start

### 1. Add documents

Place PDF files in `data/`.

The repo already includes a sample document at `data/sample-rag-overview.pdf`.

If you want to regenerate it:

```powershell
uv run python create_sample_pdf.py
```

### 2. Ingest documents

This loads PDFs from `data/`, creates embeddings, and writes vectors to `./chroma_db`.

```powershell
uv run python 01_ingest.py
```

### 3. Ask a single question

This reconnects to the stored Chroma collection, runs one query, and prints the answer plus retrieved source chunks.

```powershell
uv run python 02_query.py
```

### 4. Start interactive chat

This opens a terminal chat loop over the indexed documents.

```powershell
uv run python 03_chat.py
```

Type `quit`, `exit`, or `q` to stop the chat session.

## Script Overview

### `01_ingest.py`

- Reads documents from `data/`
- Configures Ollama for the LLM and embedding model
- Creates or reuses the `pydata_demo` Chroma collection
- Stores embedded document chunks in `./chroma_db`

### `02_query.py`

- Reopens the saved vector store
- Reconstructs the index without re-embedding documents
- Runs a single question with `similarity_top_k=3`
- Prints source chunk metadata and previews for inspection

### `03_chat.py`

- Reopens the same Chroma-backed index
- Creates a chat engine using `condense_plus_context`
- Supports follow-up questions by rewriting them into standalone retrieval queries

### `create_sample_pdf.py`

- Generates a three-page sample PDF in `data/`
- Useful for demos and for testing the ingestion flow quickly

## Project Layout

```text
.
├── 01_ingest.py
├── 02_query.py
├── 03_chat.py
├── create_sample_pdf.py
├── chroma_db/
├── data/
├── GUIDE.md
├── pyproject.toml
└── README.md
```

## Notes

- The scripts expect Ollama to be reachable at `http://localhost:11434`.
- `01_ingest.py` uses `client.get_or_create_collection("pydata_demo")`, so reruns will reuse the existing collection unless you remove the stored Chroma data.
- The default chunking configuration is left at LlamaIndex defaults, but the ingestion script already includes commented settings for `chunk_size` and `chunk_overlap` if you want to tune them.

## Resetting the Local Index

If you want to rebuild from scratch, stop any running query/chat process and remove the contents of `chroma_db/`, then run ingestion again.

## Presenter Notes

`GUIDE.md` contains a presenter-oriented explanation of:

- how to explain RAG conceptually
- document preparation advice
- chunking tradeoffs
- common production edge cases

Use that file if this repo is being used for a talk, workshop, or internal demo.

## Troubleshooting

### Ollama connection errors

Make sure Ollama is installed, running, and serving on the default local endpoint:

```powershell
ollama list
```

### No results or poor answers

- Check that your PDFs were actually ingested
- Confirm the document text is extractable and not image-only
- Rebuild the index after changing the documents
- Try cleaner source files with better structure and fewer repeated headers/footers

### Missing sample PDF generator dependency

If `create_sample_pdf.py` fails because `fpdf` is unavailable, install the dev dependency group:

```powershell
uv sync --group dev
```
