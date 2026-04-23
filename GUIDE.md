# PyData RAG Demo — Presenter Guide

## How to Explain RAG (Building Intuition)

### The Analogy That Works

> "Imagine you're writing an essay. You don't memorise every textbook — you look things
> up, pull out the relevant pages, and write your answer with those pages open in front
> of you. RAG does exactly this for an AI."

Walk the audience through the **three-step mental model**:

1. **Chop** — break documents into bite-sized chunks
2. **Map** — convert each chunk into a numerical fingerprint (embedding)
3. **Match** — when a question comes in, find the chunks whose fingerprints are closest

Then the LLM writes its answer *using only those chunks as context*.

### Live Whiteboard Flow

```
PDF / Doc / Web page
        │
        ▼
   ┌──────────┐
   │  Chunking │  ← split into ~512-token pieces with overlap
   └────┬─────┘
        │
        ▼
   ┌──────────────┐
   │  Embedding    │  ← nomic-embed-text turns text → 768-dim vector
   └────┬─────────┘
        │
        ▼
   ┌──────────────┐
   │  Vector Store │  ← ChromaDB stores vectors + original text
   └────┬─────────┘
        │
  ══════╪══════════════════  (ingestion above / query below)
        │
   User question
        │
        ▼
   ┌──────────────┐
   │  Embed query  │  ← same model, same vector space
   └────┬─────────┘
        │
        ▼
   ┌──────────────────┐
   │  Similarity search│  ← cosine similarity, return top-k chunks
   └────┬─────────────┘
        │
        ▼
   ┌────────────────┐
   │  LLM generates  │  ← llama3.2 answers using retrieved chunks
   │  answer + cites  │
   └────────────────┘
```

### Key Points to Emphasise

| Point | Why It Matters |
|---|---|
| RAG doesn't change the model | No fine-tuning, no retraining — swap documents any time |
| Garbage in, garbage out | Document quality directly determines answer quality |
| Chunking is the #1 lever | Bad chunking = irrelevant retrieval = wrong answers |
| Embeddings capture meaning, not keywords | "revenue" and "income" are close; "bank" (river) and "bank" (finance) are far apart |
| The LLM only sees what you retrieve | If the right chunk isn't in top-k, the model can't use it |

---

## Preparing Documents for Best Outcomes

### The Golden Rules

1. **Clean text wins.** Strip headers, footers, page numbers, watermarks. The model
   sees everything — noise in your chunks becomes noise in your answers.

2. **Structure helps retrieval.** Documents with clear headings, sections, and
   paragraphs chunk more naturally than wall-of-text PDFs.

3. **One topic per chunk.** The ideal chunk discusses a single concept. If a chunk
   mixes two topics, it may get retrieved for the wrong reason.

4. **Metadata is free context.** Attach file name, page number, section heading,
   date, author — anything the model could use to give a better answer.

### Document Preparation Checklist

```
Before ingestion, ask:

☐  Is the text extractable?  (not scanned images — use OCR if needed)
☐  Are headers/footers stripped or will they pollute every chunk?
☐  Is there a table of contents or section structure?
☐  Are tables formatted as text or embedded as images?
☐  Are there duplicate documents that will skew retrieval?
☐  Is sensitive/PII data redacted if needed?
☐  What metadata should be preserved?  (date, author, version, section)
```

### Format-Specific Tips

#### PDFs
- **Text-based PDFs** — work out of the box with `pypdf` (what LlamaIndex uses)
- **Scanned PDFs** — need OCR first. Use `pytesseract`, `docling`, or a cloud OCR
  service. Without OCR, you get zero text.
- **Multi-column layouts** — `pypdf` reads left-to-right, which garbles two-column
  text. Use `pymupdf4llm` or `docling` for layout-aware extraction.
- **Tables in PDFs** — extracted as messy text by default. Consider:
  - Converting to Markdown tables before ingestion
  - Using a table extraction library like `camelot-py` or `tabula-py`
  - Or just flagging "this document has tables" and handling them separately

#### Word Documents (.docx)
- Use `python-docx` or LlamaIndex's `DocxReader`
- Headings convert naturally into section boundaries for chunking
- Watch for text boxes and SmartArt — often ignored by parsers

#### Web Pages
- Use `BeautifulSoup` or `trafilatura` to extract main content
- Strip navigation, ads, cookie banners
- Consider saving as Markdown first for cleaner chunking

#### Spreadsheets / CSV
- Not naturally suited for RAG (no prose to embed)
- Convert rows to natural language: "In Q3 2025, revenue was £4.2M"
- Or use structured querying (text-to-SQL) instead of RAG

---

## Chunking Strategies — What to Tell the Audience

### The Trade-off

```
Small chunks (128-256 tokens)         Large chunks (1024-2048 tokens)
├─ More precise retrieval              ├─ More context per chunk
├─ Less noise in results               ├─ Fewer chunks to search
├─ May lose surrounding context        ├─ May include irrelevant text
└─ Need more top-k results             └─ Slower embedding & retrieval
```

### Recommended Defaults (Good Starting Point)

```python
Settings.chunk_size = 512       # tokens per chunk
Settings.chunk_overlap = 50     # overlap between consecutive chunks
```

- **512 tokens** is roughly a long paragraph — enough context without being noisy
- **50-token overlap** prevents losing information at chunk boundaries
- These defaults work for ~80% of use cases

### When to Change Defaults

| Scenario | Recommendation |
|---|---|
| Legal contracts (long clauses) | Larger chunks: 1024 tokens, 100 overlap |
| FAQ-style docs (short answers) | Smaller chunks: 256 tokens, 20 overlap |
| Code documentation | Split by function/class, not by token count |
| Meeting transcripts | Split by speaker turn or time segment |
| Academic papers | Split by section (Abstract, Methods, Results...) |

### Advanced: Semantic Chunking (Mention, Don't Implement Live)

Instead of fixed-size splitting, detect topic boundaries using embedding similarity:

```python
# Conceptual — not for live demo
from llama_index.core.node_parser import SemanticSplitterNodeParser

splitter = SemanticSplitterNodeParser(
    embed_model=Settings.embed_model,
    breakpoint_percentile_threshold=95,
)
nodes = splitter.get_nodes_from_documents(documents)
```

Good to mention as a "next step" but too slow for live demo.

---

## Edge Cases in Production

### 1. No Relevant Documents Found

**Problem:** User asks about something not in your corpus. The system retrieves the
"least irrelevant" chunks and the LLM fabricates an answer from them.

**Solutions:**
```python
# Set a similarity threshold — reject low-quality matches
query_engine = index.as_query_engine(
    similarity_top_k=3,
    # Only use chunks with similarity score above threshold
    node_postprocessors=[
        SimilarityPostprocessor(similarity_cutoff=0.3)
    ],
)
```

Or check scores manually:
```python
response = query_engine.query(question)
if all(node.score < 0.3 for node in response.source_nodes):
    print("I don't have enough information to answer that question.")
```

### 2. Duplicate/Near-Duplicate Documents

**Problem:** Same document uploaded multiple times (v1, v2, final, final-final).
Retrieval returns 3 copies of the same chunk, wasting your top-k budget.

**Solutions:**
- Deduplicate at ingestion time (hash document content)
- Use metadata filtering: `index.as_query_engine(filters={"version": "latest"})`
- Post-process to remove near-duplicate chunks from results

### 3. Contradictory Information

**Problem:** Two documents say different things. "Policy A says 30 days" vs
"Policy B says 60 days."

**Solutions:**
- Always include metadata (date, version) so the LLM can prefer newer sources
- Prompt engineering: "If sources conflict, state the conflict and cite both"
- Consider separate indices per document version

### 4. Long Documents Exceeding Context Window

**Problem:** User asks a broad question that requires information spread across
many chunks. Top-3 retrieval misses important context.

**Solutions:**
- Increase `similarity_top_k` (5-10 for broad questions)
- Use a **reranker** to re-score a larger initial set:
  ```python
  # Retrieve 10, rerank to top 3
  query_engine = index.as_query_engine(
      similarity_top_k=10,
      node_postprocessors=[reranker],  # e.g., CohereRerank, SentenceTransformerRerank
  )
  ```
- Create summaries of long documents and index those too (multi-level indexing)

### 5. Tables and Structured Data

**Problem:** Tables get flattened into nonsensical text.
"Revenue | 2024 | 2025" becomes "Revenue 2024 2025" — losing all structure.

**Solutions:**
- Pre-process tables into natural language before ingestion
- Use specialised table parsers (`camelot-py`, `tabula-py`)
- Consider a hybrid approach: RAG for prose, text-to-SQL for structured data

### 6. Multi-Language Documents

**Problem:** Embedding model trained primarily on English. Non-English chunks
get poor retrieval.

**Solutions:**
- Use multilingual embedding models (e.g., `multilingual-e5-large`)
- Translate documents to a common language at ingestion time
- Test retrieval quality in each target language before going live

### 7. Stale Data

**Problem:** Documents change but the vector store has old embeddings.

**Solutions:**
- Track document hashes — re-ingest only when content changes
- Implement a scheduled re-ingestion pipeline
- Use metadata timestamps to prefer recent documents in retrieval

### 8. Sensitive / PII Data Leaking

**Problem:** The LLM may quote chunks containing personal data, API keys,
or confidential information.

**Solutions:**
- Redact PII *before* ingestion (use libraries like `presidio`)
- Apply access controls at the retrieval layer (filter by user permissions)
- Post-process LLM output to detect and mask PII before displaying

---

## Production Architecture (Where to Go After the Demo)

```
Demo (today)                    Production
─────────────                   ──────────
Ollama (local)            →     Cloud LLM API or self-hosted vLLM
ChromaDB (local file)     →     Managed vector DB (Pinecone, Weaviate, Qdrant)
pypdf (basic)             →     Docling / Unstructured.io (robust parsing)
Single script             →     FastAPI service + async ingestion queue
No auth                   →     API keys, RBAC, audit logging
Manual file drop          →     S3 upload trigger / webhook pipeline
Top-k only                →     Reranking + hybrid search (keyword + semantic)
No monitoring             →     LangFuse / Phoenix for tracing & eval
```

### Recommended Next Steps (Tell the Audience)

1. **Add a reranker** — drastically improves retrieval quality for minimal effort
2. **Hybrid search** — combine keyword (BM25) + semantic search for best of both
3. **Evaluation** — measure retrieval quality with datasets like RAGAS or ARES
4. **Streaming responses** — better UX, show tokens as they generate
5. **Guardrails** — detect hallucination, enforce response format, block harmful output

---

## Audience Q&A — Common Questions & Answers

**Q: How many documents can this handle?**
A: ChromaDB handles millions of vectors easily. The bottleneck is ingestion speed
(embedding generation), not storage. For the demo we're doing a few PDFs; in
production, people run millions of chunks.

**Q: Can I use GPT-4 / Claude instead of Ollama?**
A: Yes — swap one line of code. LlamaIndex supports OpenAI, Anthropic, Cohere, and
dozens more. Ollama keeps everything local and free for the demo.

**Q: What about images and diagrams in PDFs?**
A: Standard RAG ignores images. For multimodal RAG, you'd use a vision model to
describe images, then index those descriptions. Libraries like `docling` or
`unstructured` can extract image descriptions.

**Q: How do I know if my RAG system is actually working well?**
A: Build an evaluation dataset — pairs of (question, expected_answer). Measure:
- Retrieval precision (are the right chunks in top-k?)
- Answer correctness (does the LLM answer match expected?)
- Faithfulness (does the answer stick to the retrieved context?)
Tools: RAGAS, DeepEval, or manual review.

**Q: Is this GDPR compliant?**
A: With Ollama, data never leaves your machine. With cloud LLMs, check their data
processing agreements. Either way, redact PII before ingestion.

**Q: What if I want real-time data (not just static PDFs)?**
A: Add a web scraper or API connector to your ingestion pipeline. Re-ingest on a
schedule or trigger. Some systems use webhooks for real-time updates.
