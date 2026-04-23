"""Generate a sample PDF for testing the RAG pipeline."""

from fpdf import FPDF

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=15)

# Page 1
pdf.add_page()
pdf.set_font("Helvetica", "B", 16)
pdf.cell(0, 10, "Introduction to Retrieval-Augmented Generation (RAG)", ln=True)
pdf.ln(5)
pdf.set_font("Helvetica", "", 11)
pdf.multi_cell(0, 6, (
    "Retrieval-Augmented Generation (RAG) is an AI framework that combines "
    "the strengths of information retrieval systems with large language models (LLMs). "
    "Instead of relying solely on the knowledge baked into model weights during training, "
    "RAG systems fetch relevant documents at query time and feed them to the LLM as context.\n\n"
    "This approach has several key advantages:\n"
    "1. Reduced hallucination - the model answers based on actual source documents.\n"
    "2. Up-to-date information - new documents can be added without retraining.\n"
    "3. Source attribution - users can verify where the answer came from.\n"
    "4. Domain specificity - the system works with YOUR data, not just generic knowledge.\n\n"
    "The typical RAG pipeline has two phases:\n"
    "- Ingestion: documents are loaded, split into chunks, converted to embeddings, "
    "and stored in a vector database.\n"
    "- Retrieval & Generation: a user query is embedded, similar chunks are retrieved "
    "from the vector store, and the LLM generates an answer using those chunks as context."
))

# Page 2
pdf.add_page()
pdf.set_font("Helvetica", "B", 14)
pdf.cell(0, 10, "Vector Embeddings Explained", ln=True)
pdf.ln(3)
pdf.set_font("Helvetica", "", 11)
pdf.multi_cell(0, 6, (
    "Vector embeddings are numerical representations of text that capture semantic meaning. "
    "When two pieces of text are similar in meaning, their embedding vectors will be close "
    "together in the high-dimensional vector space.\n\n"
    "Embedding models like nomic-embed-text or OpenAI's text-embedding-ada-002 convert "
    "text into dense vectors (typically 384 to 1536 dimensions). These vectors are then "
    "stored in a vector database such as ChromaDB, Pinecone, Weaviate, or Qdrant.\n\n"
    "When a user asks a question, the query is also embedded and a similarity search "
    "(usually cosine similarity or dot product) finds the most relevant stored chunks. "
    "The top-k chunks are then passed to the language model as context for generating "
    "the final answer.\n\n"
    "Choosing the right embedding model matters: it determines how well your system "
    "understands the semantic relationships in your documents. Local models like "
    "nomic-embed-text offer good quality without sending data to external APIs."
))

# Page 3
pdf.add_page()
pdf.set_font("Helvetica", "B", 14)
pdf.cell(0, 10, "Chunking Strategies", ln=True)
pdf.ln(3)
pdf.set_font("Helvetica", "", 11)
pdf.multi_cell(0, 6, (
    "How you split documents into chunks significantly impacts RAG quality. "
    "Common strategies include:\n\n"
    "Fixed-size chunking: Split text every N tokens (e.g., 512 tokens) with some "
    "overlap (e.g., 50 tokens). Simple and predictable, but may break mid-sentence.\n\n"
    "Sentence-based chunking: Split at sentence boundaries. Preserves complete "
    "thoughts but chunk sizes vary.\n\n"
    "Semantic chunking: Use embeddings to detect topic shifts and split at natural "
    "boundaries. Most sophisticated but computationally expensive.\n\n"
    "Recursive character splitting: Try to split at paragraphs first, then sentences, "
    "then words. A good balance of quality and simplicity.\n\n"
    "Key considerations:\n"
    "- Smaller chunks = more precise retrieval, but may lose context.\n"
    "- Larger chunks = more context per retrieval, but may include irrelevant text.\n"
    "- Overlap helps preserve context at chunk boundaries.\n"
    "- A typical sweet spot is 256-1024 tokens with 10-20% overlap."
))

pdf.output("data/sample-rag-overview.pdf")
print("Created data/sample-rag-overview.pdf (3 pages)")
