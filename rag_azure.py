"""
rag_azure.py — Azure OpenAI RAG Q&A System
===========================================
A fully explicit, framework-light RAG pipeline.
Every step is visible and readable end-to-end.

Usage:
    python rag_azure.py <path_to_pdf> --mode <naive|system-separated|few-shot|structured>

Example:
    python rag_azure.py my_doc.pdf --mode system-separated
"""

# ---------------------------------------------------------------------------
# SECTION 1: Imports
# ---------------------------------------------------------------------------
import os
import sys
import json
import time
import argparse
import textwrap
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional

import numpy as np
from dotenv import load_dotenv
from openai import AzureOpenAI
from pypdf import PdfReader
from pydantic import BaseModel, Field

# The ONE allowed LangChain import — just the splitter utility
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ---------------------------------------------------------------------------
# SECTION 2: Configuration — load env vars, create Azure client
# ---------------------------------------------------------------------------
load_dotenv()  # reads .env file from current directory

AZURE_ENDPOINT     = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_KEY          = os.getenv("AZURE_OPENAI_KEY", "")
EMBED_DEPLOYMENT   = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "")
CHAT_DEPLOYMENT    = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "")
API_VERSION        = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01")
LOG_FILE           = Path("queries_log.json")
CHUNK_SIZE         = 500   # characters per chunk
CHUNK_OVERLAP      = 50    # character overlap between consecutive chunks
TOP_K              = 3     # number of chunks to retrieve per query

# Validate that required env vars are set
_required = {
    "AZURE_OPENAI_ENDPOINT": AZURE_ENDPOINT,
    "AZURE_OPENAI_KEY": AZURE_KEY,
    "AZURE_OPENAI_EMBEDDING_DEPLOYMENT": EMBED_DEPLOYMENT,
    "AZURE_OPENAI_CHAT_DEPLOYMENT": CHAT_DEPLOYMENT,
}
_missing = [k for k, v in _required.items() if not v]
if _missing:
    print(f"[ERROR] Missing environment variables: {', '.join(_missing)}")
    print("        Copy .env.example to .env and fill in your values.")
    sys.exit(1)

# Create the single shared Azure OpenAI client
client = AzureOpenAI(
    azure_endpoint=AZURE_ENDPOINT,
    api_key=AZURE_KEY,
    api_version=API_VERSION,
)

print(f"[INFO] Connected to Azure OpenAI at {AZURE_ENDPOINT}")
print(f"[INFO] Embedding deployment : {EMBED_DEPLOYMENT}")
print(f"[INFO] Chat deployment      : {CHAT_DEPLOYMENT}")

# ---------------------------------------------------------------------------
# SECTION 3: PDF Loader
# ---------------------------------------------------------------------------
def load_pdf(file_path: str) -> list[dict]:
    """
    Load a PDF and return a list of page dicts.

    Args:
        file_path: path to the PDF file

    Returns:
        List of {"page_number": int, "text": str}
    """
    path = Path(file_path)
    if not path.exists():
        print(f"[ERROR] File not found: {file_path}")
        sys.exit(1)
    if path.suffix.lower() != ".pdf":
        print(f"[ERROR] File must be a PDF, got: {path.suffix}")
        sys.exit(1)

    reader = PdfReader(str(path))
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        text = text.strip()
        if text:  # skip empty pages
            pages.append({"page_number": i + 1, "text": text})

    print(f"[INFO] Loaded {len(pages)} non-empty pages from '{path.name}'")
    return pages


# ---------------------------------------------------------------------------
# SECTION 4: Text Splitter
# ---------------------------------------------------------------------------
def split_pages_into_chunks(pages: list[dict]) -> list[dict]:
    """
    Split page texts into overlapping chunks using LangChain's
    RecursiveCharacterTextSplitter (the only LangChain utility used).

    Args:
        pages: list of {"page_number": int, "text": str}

    Returns:
        List of {"chunk_id": str, "text": str, "source_page": int}
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],  # try paragraph → sentence → word
    )

    chunks = []
    chunk_index = 0

    for page in pages:
        # Split the page text into sub-chunks
        raw_chunks = splitter.split_text(page["text"])
        for raw in raw_chunks:
            chunk = {
                "chunk_id": f"chunk_{chunk_index:04d}",
                "text": raw.strip(),
                "source_page": page["page_number"],
                "embedding": None,  # filled in next step
            }
            chunks.append(chunk)
            chunk_index += 1

    print(f"[INFO] Split into {len(chunks)} chunks "
          f"(size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")
    return chunks


# ---------------------------------------------------------------------------
# SECTION 5: Embedder — calls Azure OpenAI embedding deployment
# ---------------------------------------------------------------------------
def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Embed a list of strings using the configured Azure embedding deployment.

    We batch in groups of 16 to stay within API limits.

    Args:
        texts: list of strings to embed

    Returns:
        List of embedding vectors (each vector is a list of floats)
    """
    BATCH_SIZE = 16
    all_embeddings = []

    for i in range(0, len(texts), BATCH_SIZE):
        batch = texts[i : i + BATCH_SIZE]
        response = client.embeddings.create(
            model=EMBED_DEPLOYMENT,
            input=batch,
        )
        # response.data is sorted by index
        batch_embeddings = [item.embedding for item in response.data]
        all_embeddings.extend(batch_embeddings)

    return all_embeddings


def embed_chunks(chunks: list[dict]) -> list[dict]:
    """
    Attach embeddings to each chunk dict in-place.

    Args:
        chunks: list of chunk dicts (must have 'text' key)

    Returns:
        Same list, with 'embedding' key populated
    """
    print("[INFO] Embedding chunks (this may take a moment) ...")
    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)

    for chunk, emb in zip(chunks, embeddings):
        chunk["embedding"] = emb  # store as plain list[float]

    print(f"[INFO] Embedded {len(chunks)} chunks successfully")
    return chunks


# ---------------------------------------------------------------------------
# SECTION 6: In-Memory Vector Store
# ---------------------------------------------------------------------------
# The "vector store" is simply a Python list of dicts:
#   [{chunk_id, text, embedding, source_page}, ...]
# No external database needed for this learning project.

def build_vector_store(chunks: list[dict]) -> list[dict]:
    """
    Build the in-memory vector store by embedding all chunks.

    Args:
        chunks: list of chunk dicts (without embeddings)

    Returns:
        List of chunk dicts with embeddings attached
    """
    return embed_chunks(chunks)


# ---------------------------------------------------------------------------
# SECTION 7: Cosine Similarity Search (pure numpy — no vector DB)
# ---------------------------------------------------------------------------
def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """
    Compute cosine similarity between two vectors.

    cosine_similarity = (A · B) / (||A|| * ||B||)

    Returns a value in [-1, 1] where 1 means identical direction.
    """
    a = np.array(vec_a, dtype=np.float32)
    b = np.array(vec_b, dtype=np.float32)
    dot_product = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot_product / (norm_a * norm_b))


def search(
    query_embedding: list[float],
    vector_store: list[dict],
    top_k: int = TOP_K,
) -> list[dict]:
    """
    Find the top-k most similar chunks to a query embedding.

    Args:
        query_embedding: embedding vector of the user's question
        vector_store:    list of chunk dicts with 'embedding' key
        top_k:           number of results to return

    Returns:
        List of dicts: {chunk_id, text, source_page, score}
        Sorted by score descending.
    """
    scored = []
    for chunk in vector_store:
        score = cosine_similarity(query_embedding, chunk["embedding"])
        scored.append({
            "chunk_id":    chunk["chunk_id"],
            "text":        chunk["text"],
            "source_page": chunk["source_page"],
            "score":       score,
        })

    # Sort by similarity score, highest first
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


# ---------------------------------------------------------------------------
# SECTION 8: Prompt Builders — one per mode
# ---------------------------------------------------------------------------

def _format_context(retrieved_chunks: list[dict]) -> str:
    """Helper: format retrieved chunks into a readable context block."""
    parts = []
    for i, chunk in enumerate(retrieved_chunks, 1):
        parts.append(
            f"[Chunk {chunk['chunk_id']} | Page {chunk['source_page']} | "
            f"Score: {chunk['score']:.4f}]\n{chunk['text']}"
        )
    return "\n\n---\n\n".join(parts)


def build_prompt_naive(question: str, retrieved_chunks: list[dict]) -> list[dict]:
    """
    MODE: naive
    ============
    Everything in a single user message: context + question concatenated.
    The model gets no special instructions about how to behave.
    Simple but often unreliable — the model may hallucinate or go off-topic.
    """
    context = _format_context(retrieved_chunks)
    content = (
        f"Use the following document excerpts to answer the question.\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"QUESTION: {question}\n\n"
        f"ANSWER:"
    )
    return [{"role": "user", "content": content}]


def build_prompt_system_separated(
    question: str, retrieved_chunks: list[dict]
) -> list[dict]:
    """
    MODE: system-separated
    =======================
    Grounding instructions go in the system message; the user message
    carries only the context + question.
    This is cleaner: the model's "rules" are separated from the "data".
    More reliable than naive at staying within the document's scope.
    """
    system_message = (
        "You are a precise document Q&A assistant. "
        "Answer ONLY using the provided document context. "
        "If the answer is not contained in the context, respond exactly with: "
        "'The answer was not found in the document.' "
        "Do not add information from outside the document."
    )
    context = _format_context(retrieved_chunks)
    user_message = (
        f"DOCUMENT CONTEXT:\n{context}\n\n"
        f"QUESTION: {question}"
    )
    return [
        {"role": "system", "content": system_message},
        {"role": "user",   "content": user_message},
    ]


def build_prompt_few_shot(
    question: str, retrieved_chunks: list[dict]
) -> list[dict]:
    """
    MODE: few-shot
    ==============
    Same as system-separated, but we prepend 2 example Q&A exchanges
    (hardcoded below) before the real question.
    Few-shot examples teach the model the *format* and *tone* of the
    answers we want, reducing formatting surprises.
    """
    system_message = (
        "You are a precise document Q&A assistant. "
        "Answer ONLY using the provided document context. "
        "If the answer is not contained in the context, respond exactly with: "
        "'The answer was not found in the document.' "
        "Do not add information from outside the document.\n\n"
        "Here are two examples of how to answer correctly:\n\n"
        "Example 1\n"
        "Context: [Chunk chunk_0000 | Page 1 | Score: 0.9200]\n"
        "Machine learning is a subset of artificial intelligence that enables "
        "computers to learn from data without being explicitly programmed.\n"
        "---\n"
        "Question: What is machine learning?\n"
        "Answer: Machine learning is a subset of artificial intelligence that "
        "enables computers to learn from data without being explicitly programmed. "
        "(Source: Page 1)\n\n"
        "Example 2\n"
        "Context: [Chunk chunk_0003 | Page 2 | Score: 0.8750]\n"
        "Neural networks are composed of layers of interconnected nodes, "
        "inspired by the biological structure of the human brain.\n"
        "---\n"
        "Question: What is the capital of France?\n"
        "Answer: The answer was not found in the document."
    )
    context = _format_context(retrieved_chunks)
    user_message = (
        f"DOCUMENT CONTEXT:\n{context}\n\n"
        f"QUESTION: {question}"
    )
    return [
        {"role": "system", "content": system_message},
        {"role": "user",   "content": user_message},
    ]


# Pydantic model for structured output mode
class StructuredAnswer(BaseModel):
    """Schema enforced by the Azure OpenAI structured output feature."""
    answer: str = Field(
        description="The answer to the question, derived only from the provided context."
    )
    confidence: float = Field(
        ge=0.0, le=1.0,
        description="Confidence score between 0.0 and 1.0 for the answer."
    )
    source_chunk_ids: list[str] = Field(
        description="List of chunk IDs that contain evidence for the answer."
    )


def build_prompt_structured(
    question: str, retrieved_chunks: list[dict]
) -> list[dict]:
    """
    MODE: structured
    ================
    Uses Azure OpenAI's schema-enforced JSON output (not prompt-based asking).
    The response is guaranteed to match the StructuredAnswer Pydantic schema.
    Use this when downstream code needs to parse the answer programmatically.
    """
    system_message = (
        "You are a precise document Q&A assistant. "
        "Answer ONLY using the provided document context. "
        "If the answer is not in the context, set answer to "
        "'The answer was not found in the document.', "
        "confidence to 0.0, and source_chunk_ids to an empty list."
    )
    context = _format_context(retrieved_chunks)
    user_message = (
        f"DOCUMENT CONTEXT:\n{context}\n\n"
        f"QUESTION: {question}"
    )
    return [
        {"role": "system", "content": system_message},
        {"role": "user",   "content": user_message},
    ]


# ---------------------------------------------------------------------------
# SECTION 9: LLM Caller — wraps AzureOpenAI chat completion
# ---------------------------------------------------------------------------
def call_llm(
    messages: list[dict],
    mode: str,
) -> tuple[str, dict]:
    """
    Call Azure OpenAI chat completions.

    For 'structured' mode, uses response_format with JSON schema enforcement.
    For all other modes, uses normal text completion.

    Args:
        messages: the list of {"role": ..., "content": ...} dicts
        mode:     one of naive | system-separated | few-shot | structured

    Returns:
        (answer_text, usage_dict)
        answer_text: the model's response as a string
        usage_dict:  {"prompt_tokens": int, "completion_tokens": int, "total_tokens": int}
    """
    if mode == "structured":
        # Use structured output — real schema enforcement, not prompt-based JSON
        # This uses the response_format parameter with JSON schema
        import json as _json
        schema = StructuredAnswer.model_json_schema()
        # Azure OpenAI requires "strict" JSON schema with additionalProperties: false
        schema["additionalProperties"] = False

        response = client.chat.completions.create(
            model=CHAT_DEPLOYMENT,
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "StructuredAnswer",
                    "strict": True,
                    "schema": schema,
                },
            },
            temperature=0.0,
        )
        raw_text = response.choices[0].message.content or "{}"
        # Parse and re-serialize to validate against Pydantic schema
        try:
            parsed = StructuredAnswer.model_validate_json(raw_text)
            answer_text = (
                f"Answer     : {parsed.answer}\n"
                f"Confidence : {parsed.confidence:.2f}\n"
                f"Source IDs : {', '.join(parsed.source_chunk_ids) or 'none'}"
            )
        except Exception as e:
            # Fallback: just print the raw JSON if parsing fails
            answer_text = f"[Structured parse error: {e}]\nRaw: {raw_text}"
    else:
        # Normal text completion for naive / system-separated / few-shot
        response = client.chat.completions.create(
            model=CHAT_DEPLOYMENT,
            messages=messages,
            temperature=0.2,
        )
        answer_text = response.choices[0].message.content or ""

    usage = {
        "prompt_tokens":     response.usage.prompt_tokens,
        "completion_tokens": response.usage.completion_tokens,
        "total_tokens":      response.usage.total_tokens,
    }
    return answer_text, usage


# ---------------------------------------------------------------------------
# SECTION 10: Logger — appends one JSON record per query to queries_log.json
# ---------------------------------------------------------------------------
def log_query(
    mode: str,
    question: str,
    retrieved_chunks: list[dict],
    messages: list[dict],
    answer: str,
    usage: dict,
    latency_ms: float,
) -> None:
    """
    Append a complete query record to queries_log.json.

    The log is a JSON array of objects, one per query.
    If the file doesn't exist, it's created. If it exists, we append.

    Each record contains:
        - timestamp, mode, question
        - retrieved chunks (ids, scores, text snippets)
        - the full prompt sent to the LLM
        - the raw response
        - token usage and latency
    """
    record = {
        "timestamp":    datetime.now(timezone.utc).isoformat(),
        "mode":         mode,
        "question":     question,
        "retrieved_chunks": [
            {
                "chunk_id":    c["chunk_id"],
                "source_page": c["source_page"],
                "score":       round(c["score"], 6),
                "text_snippet": c["text"][:200] + ("..." if len(c["text"]) > 200 else ""),
            }
            for c in retrieved_chunks
        ],
        "prompt_sent":  messages,
        "raw_response": answer,
        "usage":        usage,
        "latency_ms":   round(latency_ms, 2),
    }

    # Load existing log or start fresh
    existing: list = []
    if LOG_FILE.exists():
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                existing = json.load(f)
        except (json.JSONDecodeError, IOError):
            existing = []

    existing.append(record)

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# SECTION 11: Interactive Loop — the main Q&A experience
# ---------------------------------------------------------------------------
def interactive_loop(vector_store: list[dict], mode: str) -> None:
    """
    Run an interactive Q&A loop.

    For each user question:
    1. Embed the question using Azure embeddings
    2. Retrieve top-K chunks by cosine similarity
    3. Print retrieved chunks with scores (so retrieval quality is visible)
    4. Build the appropriate prompt for the selected mode
    5. Call the LLM and print the answer + token usage + latency
    6. Log everything to queries_log.json

    Type 'quit' or 'exit' to stop.
    """
    print("\n" + "=" * 70)
    print(f"  RAG Q&A System — Mode: {mode.upper()}")
    print(f"  Vector store: {len(vector_store)} chunks loaded")
    print(f"  Retrieval: top-{TOP_K} chunks by cosine similarity")
    print("  Type your question. Enter 'quit' or 'exit' to stop.")
    print("=" * 70 + "\n")

    # Map mode name → prompt builder function
    prompt_builders = {
        "naive":            build_prompt_naive,
        "system-separated": build_prompt_system_separated,
        "few-shot":         build_prompt_few_shot,
        "structured":       build_prompt_structured,
    }
    build_prompt = prompt_builders[mode]

    while True:
        # --- Get user input ---
        try:
            question = input("❓ Your question: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n[INFO] Exiting. Goodbye!")
            break

        if not question:
            print("[WARN] Empty question — please type something.\n")
            continue
        if question.lower() in ("quit", "exit", "q"):
            print("[INFO] Exiting. Goodbye!")
            break

        # --- Embed the question ---
        print("[INFO] Embedding question ...")
        q_embeddings = embed_texts([question])
        query_embedding = q_embeddings[0]

        # --- Retrieve top-K chunks ---
        print(f"[INFO] Searching for top-{TOP_K} relevant chunks ...")
        retrieved = search(query_embedding, vector_store, top_k=TOP_K)

        # --- Print retrieved chunks so retrieval quality is visible ---
        print(f"\n{'─' * 60}")
        print(f"  📄 RETRIEVED CHUNKS (cosine similarity scores)")
        print(f"{'─' * 60}")
        for i, chunk in enumerate(retrieved, 1):
            print(f"  [{i}] {chunk['chunk_id']} | Page {chunk['source_page']} | Score: {chunk['score']:.4f}")
            # Print a short preview (first 150 chars)
            preview = chunk["text"][:150].replace("\n", " ")
            print(f"      {preview}{'...' if len(chunk['text']) > 150 else ''}")
        print(f"{'─' * 60}\n")

        # --- Build prompt ---
        messages = build_prompt(question, retrieved)

        # --- Call LLM (measure latency) ---
        print("[INFO] Calling LLM ...")
        t_start = time.perf_counter()
        answer, usage = call_llm(messages, mode)
        t_end = time.perf_counter()
        latency_ms = (t_end - t_start) * 1000

        # --- Print answer ---
        print(f"\n{'═' * 60}")
        print(f"  💬 ANSWER ({mode})")
        print(f"{'═' * 60}")
        # Wrap long lines for readability
        for line in answer.split("\n"):
            wrapped = textwrap.fill(line, width=70, subsequent_indent="  ")
            print(f"  {wrapped}")
        print(f"\n  📊 Tokens — prompt: {usage['prompt_tokens']} | "
              f"completion: {usage['completion_tokens']} | "
              f"total: {usage['total_tokens']}")
        print(f"  ⏱️  Latency: {latency_ms:.0f} ms")
        print(f"{'═' * 60}\n")

        # --- Log to file ---
        log_query(
            mode=mode,
            question=question,
            retrieved_chunks=retrieved,
            messages=messages,
            answer=answer,
            usage=usage,
            latency_ms=latency_ms,
        )
        print(f"[INFO] Query logged to '{LOG_FILE}'\n")


# ---------------------------------------------------------------------------
# SECTION 12: Entry Point — argument parsing + pipeline orchestration
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(
        description="Azure OpenAI RAG Q&A System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Modes:
              naive            — single prompt with context + question
              system-separated — grounding rules in system message
              few-shot         — system-separated + 2 example Q&A pairs
              structured       — schema-enforced JSON output via Pydantic
        """),
    )
    parser.add_argument(
        "pdf_path",
        help="Path to the PDF file to load and index",
    )
    parser.add_argument(
        "--mode",
        choices=["naive", "system-separated", "few-shot", "structured"],
        default="system-separated",
        help="Prompt engineering mode (default: system-separated)",
    )
    args = parser.parse_args()

    print("\n" + "=" * 70)
    print("  Azure OpenAI RAG Q&A System — Starting Up")
    print("=" * 70)

    # Step 1: Load PDF
    pages = load_pdf(args.pdf_path)

    # Step 2: Split into chunks
    chunks = split_pages_into_chunks(pages)

    # Step 3: Embed chunks + build vector store
    vector_store = build_vector_store(chunks)

    # Step 4: Start interactive Q&A loop
    interactive_loop(vector_store, mode=args.mode)


if __name__ == "__main__":
    main()
