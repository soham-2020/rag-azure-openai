"""
generate_guide_pdf.py
=====================
Generates the comprehensive RAG project guide PDF.
Run with: python generate_guide_pdf.py
Output: rag_project_complete_guide.pdf
"""

from fpdf import FPDF
from fpdf.enums import XPos, YPos
import textwrap

# fpdf2 built-in Unicode font — supports all characters we use
FONT = "helvetica"   # fpdf2 >= 2.7 ships helvetica as a core font
# We force unicode mode by using fpdf's UTF-8 support


class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)
        self.set_margins(20, 20, 20)

    def _u(self, text: str) -> str:
        """Replace chars outside latin-1 with close ASCII equivalents."""
        replacements = {
            "\u2022": "-",   # bullet -> dash
            "\u2019": "'",   # right single quotation
            "\u2018": "'",   # left single quotation
            "\u201c": '"',   # left double quotation
            "\u201d": '"',   # right double quotation
            "\u2013": "-",   # en dash
            "\u2014": "--",  # em dash
            "\u2192": "->",  # right arrow
            "\u2190": "<-",  # left arrow
            "\u2264": "<=",  # less-than or equal
            "\u2265": ">=",  # greater-than or equal
            "\u00b7": ".",   # middle dot
            "\u25cf": "*",   # black circle
            "\u2612": "[x]", # ballot box with x
            "\u2611": "[v]", # ballot box with check
            "\u00ae": "(R)", # registered trademark
            "\u00a9": "(c)", # copyright
            "\u00b0": "deg", # degree sign
            "\u03b1": "alpha",
            "\u03b2": "beta",
        }
        for char, replacement in replacements.items():
            text = text.replace(char, replacement)
        # Final safety: encode to latin-1, replacing anything still remaining
        return text.encode("latin-1", errors="replace").decode("latin-1")

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, self._u("Azure OpenAI RAG Q&A System -- Complete Guide"), align="L",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_draw_color(200, 200, 200)
        self.line(20, self.get_y(), 190, self.get_y())
        self.ln(3)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}", align="C",
                  new_x=XPos.RIGHT, new_y=YPos.TOP)

    def chapter_title(self, title, number=None):
        self.set_font("Helvetica", "B", 16)
        self.set_fill_color(30, 64, 175)   # deep blue
        self.set_text_color(255, 255, 255)
        prefix = f"Chapter {number}: " if number else ""
        self.cell(0, 12, self._u(f"  {prefix}{title}"), fill=True, align="L",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(4)
        self.set_text_color(0, 0, 0)

    def section_title(self, title):
        self.ln(3)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(30, 64, 175)
        self.cell(0, 8, self._u(title), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_draw_color(30, 64, 175)
        self.line(20, self.get_y(), 190, self.get_y())
        self.ln(3)
        self.set_text_color(0, 0, 0)

    def subsection_title(self, title):
        self.ln(2)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(50, 50, 50)
        self.cell(0, 7, self._u(title), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 5.5, self._u(text))
        self.ln(2)

    def bullet(self, text, indent=5):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(40, 40, 40)
        x = self.get_x()
        self.set_x(20 + indent)
        self.multi_cell(0, 5.5, self._u(f"*  {text}"))
        self.set_x(x)

    def code_block(self, code, font_size=8):
        self.set_fill_color(245, 247, 250)
        self.set_draw_color(200, 205, 215)
        self.set_font("Courier", "", font_size)
        self.set_text_color(30, 30, 30)
        lines = self._u(code).strip().split("\n")
        line_h = font_size * 0.5
        block_h = len(lines) * line_h + 6
        self.rect(20, self.get_y(), 170, block_h, "DF")
        y_start = self.get_y() + 3
        for i, line in enumerate(lines):
            self.set_xy(23, y_start + i * line_h)
            self.cell(164, line_h, line)
        self.set_y(y_start + len(lines) * line_h + 3)
        self.set_text_color(40, 40, 40)
        self.set_font("Helvetica", "", 10)
        self.ln(2)

    def info_box(self, title, text, color=(230, 245, 255), border=(100, 160, 230)):
        self.set_fill_color(*color)
        self.set_draw_color(*border)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 64, 175)
        x0 = 20
        y0 = self.get_y()
        clean_title = self._u(title)
        clean_text = self._u(text)
        lines = clean_text.split("\n")
        est_h = len(lines) * 5.5 + 14
        self.rect(x0, y0, 170, est_h, "DF")
        self.set_xy(x0 + 4, y0 + 3)
        self.cell(162, 6, clean_title)
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(30, 30, 30)
        self.set_xy(x0 + 4, y0 + 9)
        self.multi_cell(162, 5.5, clean_text)
        self.set_y(y0 + est_h + 2)
        self.ln(1)

    def qa_box(self, q, a):
        y0 = self.get_y()
        self.set_fill_color(250, 250, 255)
        self.set_draw_color(180, 180, 220)
        self.set_font("Helvetica", "B", 9.5)
        self.set_text_color(40, 40, 120)
        self.set_xy(20, y0)
        self.multi_cell(170, 5.5, self._u(f"Q: {q}"), fill=True)
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(30, 30, 30)
        self.multi_cell(170, 5.5, self._u(f"A: {a}"))
        self.ln(3)

    # ── Auto-sanitize at the render layer so NO call-site needs _u() ─────────
    # Every string that flows into fpdf's cell() or multi_cell() goes through
    # _u() first.  This covers all 100+ string literals in build_pdf() without
    # touching them individually.

    def cell(self, w=0, h=0, text="", *args, **kwargs):
        return super().cell(w, h, self._u(str(text)), *args, **kwargs)

    def multi_cell(self, w, h=0, text="", *args, **kwargs):
        # When w=0 means "full remaining width" but cursor X may be shifted
        # after a preceding cell() call — reset to left margin to avoid layout crash.
        if w == 0:
            self.set_x(self.l_margin)
        return super().multi_cell(w, h, self._u(str(text)), *args, **kwargs)


def build_pdf():

    pdf = PDF()

    # ============================================================
    # COVER PAGE
    # ============================================================
    pdf.add_page()
    pdf.set_fill_color(15, 30, 80)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_xy(0, 60)
    pdf.set_font("Helvetica", "B", 30)
    pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(210, 14, "Azure OpenAI\nRAG Q&A System", align="C")

    pdf.ln(4)
    pdf.set_font("Helvetica", "", 16)
    pdf.set_text_color(160, 190, 255)
    pdf.multi_cell(210, 10, "Complete Project Guide & Interview Preparation", align="C")

    pdf.ln(16)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(120, 150, 220)
    pdf.multi_cell(210, 8,
        pdf._u(
            "Retrieval-Augmented Generation with Python\n"
            "Azure OpenAI  *  Embeddings  *  Cosine Search\n"
            "4 Prompt Engineering Modes  *  Structured Output\n"
            "Logging  *  Q&A Pipeline  *  Interview Q&A"
        ),
        align="C")

    pdf.set_y(240)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(90, 120, 180)
    pdf.multi_cell(210, 7,
        pdf._u(
            "A learning project -- every step visible, no framework abstraction.\n"
            "github.com/YOUR_USERNAME/rag-azure-openai"
        ),
        align="C")

    # ============================================================
    # TABLE OF CONTENTS
    # ============================================================
    pdf.add_page()
    pdf.set_text_color(0, 0, 0)
    pdf.chapter_title("Table of Contents")
    pdf.set_font("Helvetica", "", 11)
    toc = [
        ("1", "What is RAG and Why Does It Exist?", "3"),
        ("2", "Architecture & Pipeline Explained", "5"),
        ("3", "Azure OpenAI Setup Guide", "8"),
        ("4", "Code Walkthrough -- Section by Section", "10"),
        ("5", "The 4 Prompt Engineering Modes", "17"),
        ("6", "Cosine Similarity -- The Math", "22"),
        ("7", "Chunking Strategy -- Why It Matters", "24"),
        ("8", "Structured Output & Pydantic", "26"),
        ("9", "Logging & Observability", "28"),
        ("10", "Interview Questions & Answers", "30"),
        ("11", "Common Pitfalls & Troubleshooting", "45"),
        ("12", "How to Extend This Project", "48"),
    ]
    for num, title, page in toc:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(30, 64, 175)
        pdf.cell(10, 8, f"{num}.", align="R")
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(130, 8, f"  {title}")
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 8, f"p.{page}", align="R", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # ============================================================
    # CHAPTER 1: What is RAG
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("What is RAG and Why Does It Exist?", number=1)

    pdf.body_text(
        "Large Language Models (LLMs) like GPT-4 are trained on snapshots of the internet. "
        "That training data has a cutoff date, and more importantly, it contains zero knowledge "
        "about YOUR private documents — your company's internal wiki, your research papers, "
        "your legal contracts."
    )
    pdf.body_text(
        "Retrieval-Augmented Generation (RAG) solves this by combining two systems: "
        "a retrieval system that searches your documents for relevant passages, and a "
        "generation system (the LLM) that synthesizes an answer from those passages. "
        "The LLM never needs to memorize your documents — it just reads the relevant chunks "
        "at query time."
    )

    pdf.section_title("The Core Problem RAG Solves")
    pdf.bullet("LLMs hallucinate when asked about facts they don't know")
    pdf.bullet("You can't fine-tune an LLM every time your documents change")
    pdf.bullet("Context windows are limited — you can't stuff an entire 500-page manual into one prompt")
    pdf.bullet("You want citations — \"the answer is on page 7\" — not invented facts")

    pdf.section_title("How RAG Works — The Simple Mental Model")
    pdf.body_text(
        "Think of RAG as an open-book exam. Instead of memorizing everything, "
        "you're allowed to look things up. The retrieval step is you flipping through "
        "the book to find the relevant pages. The generation step is you writing "
        "your answer based on what you just read — not based on memory."
    )

    pdf.info_box(
        "RAG vs Fine-tuning vs Prompt Stuffing",
        "Fine-tuning: Bakes knowledge into model weights. Expensive, requires retraining when docs change.\n"
        "Prompt stuffing: Put entire document in prompt. Expensive (tokens cost money), slow, hits context limits.\n"
        "RAG: Retrieve only what's relevant. Scales to millions of documents. Works with any LLM. No retraining.\n"
        "Winner for dynamic, large document collections: RAG."
    )

    pdf.section_title("A Brief History")
    pdf.body_text(
        "RAG was formally introduced in the 2020 paper 'Retrieval-Augmented Generation for "
        "Knowledge-Intensive NLP Tasks' (Lewis et al., Facebook AI Research). It showed that "
        "combining a retrieval system with a language model outperformed both systems in isolation "
        "on knowledge-intensive tasks. Since then, RAG has become the dominant architecture for "
        "enterprise Q&A systems, chatbots, and document intelligence."
    )

    pdf.section_title("Key Terms to Know")
    terms = [
        ("Chunk", "A short piece of text extracted from a document. Typically 200–1000 characters."),
        ("Embedding", "A vector of numbers (e.g., 1536 floats) that represents the semantic meaning of text."),
        ("Vector Store", "A database that stores embeddings and supports similarity search."),
        ("Cosine Similarity", "A measure of how similar two embedding vectors are (1.0 = identical meaning)."),
        ("Top-K Retrieval", "Finding the K most similar chunks to a query."),
        ("Context Window", "The maximum amount of text an LLM can read in one call."),
        ("Grounding", "Constraining the LLM to answer only from provided context."),
        ("Hallucination", "When an LLM confidently states something false."),
    ]
    for term, definition in terms:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(30, 64, 175)
        pdf.cell(45, 6, term, align="L")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(40, 40, 40)
        pdf.multi_cell(125, 6, definition)

    # ============================================================
    # CHAPTER 2: Architecture
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("Architecture & Pipeline Explained", number=2)

    pdf.section_title("The Full Pipeline")
    pdf.body_text("This system runs in two phases: Indexing (done once) and Querying (done per question).")

    pdf.subsection_title("Phase 1 — Indexing")
    steps = [
        ("Step 1", "PDF Loading", "pypdf extracts text from each page, preserving page numbers for citations."),
        ("Step 2", "Text Chunking", "RecursiveCharacterTextSplitter splits text into 500-char chunks with 50-char overlap."),
        ("Step 3", "Embedding", "Each chunk is sent to Azure OpenAI's embedding model (text-embedding-3-small)."),
        ("Step 4", "Vector Store", "Chunks + their embeddings are stored in a Python list of dicts in memory."),
    ]
    for step, title, desc in steps:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(30, 64, 175)
        pdf.cell(20, 6, step)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(40, 40, 40)
        pdf.cell(35, 6, title)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 6, desc)

    pdf.subsection_title("Phase 2 — Querying (per user question)")
    query_steps = [
        ("Step 1", "Embed Question", "The user's question is embedded using the same embedding model."),
        ("Step 2", "Cosine Search", "Cosine similarity is computed between the question and all chunk embeddings."),
        ("Step 3", "Top-K Retrieval", "The 3 most similar chunks are selected as context."),
        ("Step 4", "Prompt Building", "The chunks + question are formatted into a prompt (mode-dependent)."),
        ("Step 5", "LLM Call", "Azure OpenAI chat completion is called with the prompt."),
        ("Step 6", "Response + Logging", "The answer is printed with token usage and latency; everything is logged."),
    ]
    for step, title, desc in query_steps:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(30, 64, 175)
        pdf.cell(20, 6, step)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(40, 40, 40)
        pdf.cell(35, 6, title)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 6, desc)

    pdf.section_title("Data Flow Diagram")
    pdf.code_block(
        "PDF File\n"
        "   |\n"
        "   v  [pypdf]\n"
        "Page Texts [{page_number, text}, ...]\n"
        "   |\n"
        "   v  [RecursiveCharacterTextSplitter]\n"
        "Chunks [{chunk_id, text, source_page}, ...]\n"
        "   |\n"
        "   v  [Azure Embedding API]\n"
        "Vector Store [{chunk_id, text, source_page, embedding[1536]}, ...]\n"
        "\n"
        "User Question\n"
        "   |\n"
        "   v  [Azure Embedding API]\n"
        "Query Embedding [float x 1536]\n"
        "   |\n"
        "   v  [cosine_similarity() × all chunks, numpy]\n"
        "Scored Chunks [(chunk, score), ...] sorted desc\n"
        "   |\n"
        "   v  [top-3]\n"
        "Retrieved Context\n"
        "   |\n"
        "   v  [build_prompt_*()] — mode-dependent\n"
        "Messages [{role, content}, ...]\n"
        "   |\n"
        "   v  [Azure Chat Completion API]\n"
        "Answer (+ token usage, latency)\n"
        "   |\n"
        "   v  [log_query()]\n"
        "queries_log.json"
    )

    pdf.section_title("Why In-Memory? (No Vector Database)")
    pdf.body_text(
        "Production RAG systems use dedicated vector databases like Pinecone, Weaviate, "
        "pgvector, or Chroma. They support millions of vectors, persistence across restarts, "
        "and ANN (Approximate Nearest Neighbor) search for speed."
    )
    pdf.body_text(
        "This project uses a Python list because: (1) It's a learning project — seeing the "
        "raw list makes the data structure obvious. (2) For documents up to ~5,000 chunks "
        "(about 300 pages), the brute-force cosine search finishes in milliseconds. "
        "(3) Zero dependencies, zero configuration, zero cost."
    )

    # ============================================================
    # CHAPTER 3: Azure Setup
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("Azure OpenAI Setup Guide", number=3)

    pdf.section_title("Step 1 — Create an Azure Account and Subscription")
    pdf.body_text("Go to portal.azure.com and create a free account if you don't have one. "
                  "Azure OpenAI requires a paid subscription (free trial works too).")

    pdf.section_title("Step 2 — Request Azure OpenAI Access")
    pdf.body_text(
        "Azure OpenAI was previously invite-only. As of 2024, access is generally available "
        "for most regions. Search 'Azure OpenAI' in the portal and create a resource. "
        "Select your subscription, resource group, region (East US, West Europe, etc.), "
        "pricing tier (Standard S0), and a unique resource name."
    )

    pdf.section_title("Step 3 — Deploy Models in Azure OpenAI Studio")
    pdf.body_text("After creating the resource, click 'Go to Azure OpenAI Studio' on the Overview page.")
    pdf.bullet("Navigate to Deployments → + Create new deployment")
    pdf.bullet("Deploy embedding model: choose 'text-embedding-3-small', name it exactly (e.g., 'text-embedding-3-small')")
    pdf.bullet("Deploy chat model: choose 'gpt-4o' or 'gpt-4o-mini', name it (e.g., 'gpt-4o')")
    pdf.bullet("Note the deployment names — these go in your .env file")
    pdf.ln(3)

    pdf.section_title("Step 4 — Get Your Credentials")
    pdf.code_block(
        "Azure Portal → Your OpenAI Resource → Overview\n"
        "  Endpoint: https://your-resource-name.openai.azure.com/\n"
        "\n"
        "Azure Portal → Your OpenAI Resource → Keys and Endpoint\n"
        "  Key 1: abc123...xyz789  (use either Key 1 or Key 2)\n"
        "  API Version: 2024-02-01  (recommended)"
    )

    pdf.section_title("Step 5 — Configure .env")
    pdf.code_block(
        "AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/\n"
        "AZURE_OPENAI_KEY=your-key-here\n"
        "AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-small\n"
        "AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4o\n"
        "AZURE_OPENAI_API_VERSION=2024-02-01"
    )

    pdf.section_title("Step 6 — Install Dependencies and Run")
    pdf.code_block(
        "pip install -r requirements.txt\n"
        "python rag_azure.py my_document.pdf --mode system-separated"
    )

    pdf.info_box(
        "Cost Estimates (approximate as of 2025)",
        "text-embedding-3-small: $0.02 per 1M tokens (~500 pages costs about $0.01 to embed)\n"
        "gpt-4o-mini: $0.15 / $0.60 per 1M input/output tokens (very cheap for Q&A)\n"
        "gpt-4o: $5.00 / $15.00 per 1M input/output tokens (for high-quality answers)\n"
        "\nFor a learning project with a small PDF and ~50 queries, total cost < $0.10."
    )

    # ============================================================
    # CHAPTER 4: Code Walkthrough
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("Code Walkthrough — Section by Section", number=4)

    pdf.body_text(
        "The entire pipeline lives in rag_azure.py — one file, 12 sections, "
        "every step explicit. Here's what each section does and why it's written the way it is."
    )

    pdf.section_title("Section 1 — Imports")
    pdf.code_block(
        "import os, sys, json, time, argparse, textwrap\n"
        "from pathlib import Path\n"
        "from datetime import datetime, timezone\n"
        "import numpy as np\n"
        "from dotenv import load_dotenv\n"
        "from openai import AzureOpenAI\n"
        "from pypdf import PdfReader\n"
        "from pydantic import BaseModel, Field\n"
        "from langchain_text_splitters import RecursiveCharacterTextSplitter"
    )
    pdf.body_text(
        "We use AzureOpenAI (not the base OpenAI class) — this is important. "
        "AzureOpenAI handles the Azure-specific endpoint, API version header, "
        "and deployment-name routing automatically. The one LangChain import "
        "(RecursiveCharacterTextSplitter) saves writing ~50 lines of splitting logic "
        "that would distract from the RAG concepts."
    )

    pdf.section_title("Section 2 — Configuration")
    pdf.code_block(
        "load_dotenv()  # reads .env file\n"
        "\n"
        "AZURE_ENDPOINT   = os.getenv('AZURE_OPENAI_ENDPOINT', '')\n"
        "AZURE_KEY        = os.getenv('AZURE_OPENAI_KEY', '')\n"
        "EMBED_DEPLOYMENT = os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT', '')\n"
        "CHAT_DEPLOYMENT  = os.getenv('AZURE_OPENAI_CHAT_DEPLOYMENT', '')\n"
        "API_VERSION      = os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-01')\n"
        "\n"
        "client = AzureOpenAI(\n"
        "    azure_endpoint=AZURE_ENDPOINT,\n"
        "    api_key=AZURE_KEY,\n"
        "    api_version=API_VERSION,\n"
        ")"
    )
    pdf.body_text(
        "One client instance is created at startup and reused for all calls — both "
        "embeddings and chat completions. This avoids re-authenticating on every request. "
        "The validation block checks all required env vars before doing anything else, "
        "giving a clear error message if something is missing."
    )

    pdf.section_title("Section 3 — PDF Loader")
    pdf.code_block(
        "def load_pdf(file_path: str) -> list[dict]:\n"
        "    reader = PdfReader(str(path))\n"
        "    pages = []\n"
        "    for i, page in enumerate(reader.pages):\n"
        "        text = page.extract_text() or ''\n"
        "        if text.strip():  # skip empty pages\n"
        "            pages.append({'page_number': i+1, 'text': text.strip()})\n"
        "    return pages"
    )
    pdf.body_text(
        "pypdf is the most reliable pure-Python PDF extractor. We store the page number "
        "with each extracted text so we can later tell users 'this answer came from page 7'. "
        "Empty pages (e.g., intentionally blank pages) are skipped."
    )

    pdf.section_title("Section 4 — Text Splitter")
    pdf.code_block(
        "splitter = RecursiveCharacterTextSplitter(\n"
        "    chunk_size=500,\n"
        "    chunk_overlap=50,\n"
        "    separators=['\\n\\n', '\\n', '. ', ' ', ''],\n"
        ")"
    )
    pdf.body_text(
        "RecursiveCharacterTextSplitter tries to split at paragraph boundaries first "
        "(double newline), then sentences (period + space), then words (space), "
        "then individual characters as a last resort. This preserves semantic coherence "
        "within chunks. The 50-character overlap ensures that sentences split across "
        "chunk boundaries are still searchable."
    )

    pdf.section_title("Section 5 — Embedder")
    pdf.code_block(
        "def embed_texts(texts: list[str]) -> list[list[float]]:\n"
        "    BATCH_SIZE = 16\n"
        "    all_embeddings = []\n"
        "    for i in range(0, len(texts), BATCH_SIZE):\n"
        "        batch = texts[i:i+BATCH_SIZE]\n"
        "        response = client.embeddings.create(\n"
        "            model=EMBED_DEPLOYMENT,\n"
        "            input=batch,\n"
        "        )\n"
        "        batch_embeddings = [item.embedding for item in response.data]\n"
        "        all_embeddings.extend(batch_embeddings)\n"
        "    return all_embeddings"
    )
    pdf.body_text(
        "We batch 16 texts per API call to stay within Azure's request size limits. "
        "The model parameter here is the deployment name, not the model name — "
        "this is an Azure OpenAI quirk. text-embedding-3-small produces 1536-dimensional "
        "vectors. Each vector represents the semantic 'position' of the text in a "
        "1536-dimensional meaning space."
    )

    pdf.section_title("Section 7 — Cosine Similarity Search (Pure Numpy)")
    pdf.code_block(
        "def cosine_similarity(vec_a, vec_b):\n"
        "    a = np.array(vec_a, dtype=np.float32)\n"
        "    b = np.array(vec_b, dtype=np.float32)\n"
        "    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))\n"
        "\n"
        "def search(query_embedding, vector_store, top_k=3):\n"
        "    scored = []\n"
        "    for chunk in vector_store:\n"
        "        score = cosine_similarity(query_embedding, chunk['embedding'])\n"
        "        scored.append({**chunk_info, 'score': score})\n"
        "    scored.sort(key=lambda x: x['score'], reverse=True)\n"
        "    return scored[:top_k]"
    )
    pdf.body_text(
        "This is the heart of RAG retrieval. We compute the angle between every chunk's "
        "embedding and the query embedding. Chunks with a small angle (cosine close to 1.0) "
        "are semantically similar to the query. This is O(N) — we scan every chunk. "
        "Production systems use Approximate Nearest Neighbor (ANN) algorithms to avoid "
        "scanning everything, but for < 5,000 chunks, brute force is fast enough."
    )

    pdf.section_title("Section 10 — Logger")
    pdf.code_block(
        "def log_query(mode, question, retrieved_chunks, messages,\n"
        "               answer, usage, latency_ms):\n"
        "    record = {\n"
        "        'timestamp': datetime.now(timezone.utc).isoformat(),\n"
        "        'mode': mode,\n"
        "        'question': question,\n"
        "        'retrieved_chunks': [...],  # with scores\n"
        "        'prompt_sent': messages,    # full prompt\n"
        "        'raw_response': answer,\n"
        "        'usage': usage,             # token counts\n"
        "        'latency_ms': latency_ms,\n"
        "    }\n"
        "    # append to queries_log.json"
    )
    pdf.body_text(
        "Every query gets a complete record: the full prompt sent, the raw response received, "
        "token counts, and latency. This is your paper trail. After 20 queries across all 4 "
        "modes, you can compare: which mode costs the most tokens? Which is slowest? "
        "Which retrieves the most relevant chunks?"
    )

    # ============================================================
    # CHAPTER 5: Prompt Engineering Modes
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("The 4 Prompt Engineering Modes", number=5)

    pdf.body_text(
        "Prompt engineering is the art of structuring your input to an LLM to get the "
        "most reliable, accurate, and useful output. This project implements four distinct "
        "strategies, each teaching a different concept."
    )

    pdf.section_title("Mode 1: naive")
    pdf.body_text(
        "Everything in a single user message. No system message. No special instructions "
        "about behavior. Just: 'here's some context, here's a question, answer it.'"
    )
    pdf.code_block(
        "messages = [\n"
        "    {\n"
        "        'role': 'user',\n"
        "        'content': (\n"
        "            'Use the following document excerpts to answer the question.\\n\\n'\n"
        "            f'CONTEXT:\\n{context}\\n\\n'\n"
        "            f'QUESTION: {question}\\n\\n'\n"
        "            'ANSWER:'\n"
        "        )\n"
        "    }\n"
        "]"
    )
    pdf.info_box(
        "When naive fails",
        "- Model adds information not in the document (hallucination)\n"
        "- Model gives verbose, unfocused answers\n"
        "- Model doesn't say 'not found' when the answer isn't in the context\n"
        "- Model formats output inconsistently across queries"
    )

    pdf.section_title("Mode 2: system-separated")
    pdf.body_text(
        "The system message sets the model's role and constraints. The user message "
        "carries only the data (context + question). This separation is not just aesthetic — "
        "the system message is processed differently by the model and tends to be followed "
        "more strictly."
    )
    pdf.code_block(
        "messages = [\n"
        "    {\n"
        "        'role': 'system',\n"
        "        'content': (\n"
        "            'You are a precise document Q&A assistant. '\n"
        "            'Answer ONLY using the provided document context. '\n"
        "            \"If the answer is not there, say: 'The answer was not found.'\"\n"
        "        )\n"
        "    },\n"
        "    {\n"
        "        'role': 'user',\n"
        "        'content': f'DOCUMENT CONTEXT:\\n{context}\\n\\nQUESTION: {question}'\n"
        "    }\n"
        "]"
    )

    pdf.section_title("Mode 3: few-shot")
    pdf.body_text(
        "Two complete example question-answer pairs are prepended before the real question. "
        "These examples demonstrate: the expected answer format, how to handle questions "
        "whose answers ARE in the document, and how to handle questions whose answers "
        "are NOT in the document."
    )
    pdf.code_block(
        "# In the system message, after the grounding instructions:\n"
        "'Example 1\\n'\n"
        "'Context: [chunk_0000 | Page 1 | Score: 0.92]\\n'\n"
        "'Machine learning is a subset of AI...\\n'\n"
        "'Question: What is machine learning?\\n'\n"
        "'Answer: Machine learning is a subset of AI... (Source: Page 1)\\n\\n'\n"
        "'Example 2\\n'\n"
        "'Question: What is the capital of France?\\n'\n"
        "'Answer: The answer was not found in the document.'"
    )
    pdf.body_text(
        "The key insight: you don't need hundreds of examples. 2–5 carefully chosen "
        "examples often have more impact than doubling the length of your instructions."
    )

    pdf.section_title("Mode 4: structured")
    pdf.body_text(
        "Instead of asking the model to 'respond in JSON please', we use Azure OpenAI's "
        "schema enforcement feature. The API validates the output against your JSON schema "
        "before returning it to you. If the model's response doesn't match the schema, "
        "the API retries internally."
    )
    pdf.code_block(
        "class StructuredAnswer(BaseModel):\n"
        "    answer: str              # the text answer\n"
        "    confidence: float        # 0.0 to 1.0\n"
        "    source_chunk_ids: list[str]  # e.g. ['chunk_0003', 'chunk_0007']\n"
        "\n"
        "response = client.chat.completions.create(\n"
        "    model=CHAT_DEPLOYMENT,\n"
        "    messages=messages,\n"
        "    response_format={\n"
        "        'type': 'json_schema',\n"
        "        'json_schema': {\n"
        "            'name': 'StructuredAnswer',\n"
        "            'strict': True,\n"
        "            'schema': StructuredAnswer.model_json_schema(),\n"
        "        }\n"
        "    }\n"
        ")"
    )

    # ============================================================
    # CHAPTER 6: Cosine Similarity Math
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("Cosine Similarity — The Math", number=6)

    pdf.body_text(
        "Cosine similarity measures the angle between two vectors, not their magnitude. "
        "This is exactly what we want for semantic search: 'machine learning' and 'ML' "
        "should be similar even if their text representations are different lengths."
    )

    pdf.section_title("The Formula")
    pdf.code_block(
        "cosine_similarity(A, B) = (A . B) / (||A|| * ||B||)\n"
        "\n"
        "Where:\n"
        "  A . B      = dot product = sum(A[i] * B[i] for all i)\n"
        "  ||A||      = L2 norm of A = sqrt(sum(A[i]^2))\n"
        "  ||B||      = L2 norm of B = sqrt(sum(B[i]^2))\n"
        "\n"
        "Result range: -1.0 (opposite directions) to 1.0 (same direction)\n"
        "For embeddings: scores typically fall between 0.7 and 1.0 for matches"
    )

    pdf.section_title("Why Cosine, Not Euclidean Distance?")
    pdf.body_text(
        "Euclidean distance measures how far apart two vectors are in space. "
        "A 500-word text and a 5-word text about the same topic would have very "
        "different magnitudes, making Euclidean distance unreliable."
    )
    pdf.body_text(
        "Cosine similarity measures the angle between vectors, ignoring magnitude. "
        "Two texts about the same topic point in roughly the same direction in "
        "embedding space, regardless of length. This makes cosine similarity "
        "the standard choice for semantic text search."
    )

    pdf.section_title("Interpreting Scores")
    scores = [
        ("0.95 – 1.00", "Extremely relevant — probably exactly what was asked"),
        ("0.85 – 0.95", "Very relevant — closely related topic"),
        ("0.75 – 0.85", "Relevant — same general subject area"),
        ("0.65 – 0.75", "Somewhat relevant — loosely related"),
        ("< 0.65",       "Probably not relevant — likely noise"),
    ]
    for score, meaning in scores:
        pdf.set_font("Courier", "B", 9.5)
        pdf.set_text_color(30, 64, 175)
        pdf.cell(35, 6, score)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(40, 40, 40)
        pdf.multi_cell(0, 6, meaning)

    pdf.section_title("The Numpy Implementation")
    pdf.code_block(
        "import numpy as np\n"
        "\n"
        "def cosine_similarity(vec_a, vec_b):\n"
        "    a = np.array(vec_a, dtype=np.float32)\n"
        "    b = np.array(vec_b, dtype=np.float32)\n"
        "    \n"
        "    dot_product = np.dot(a, b)              # sum of element-wise products\n"
        "    norm_a = np.linalg.norm(a)              # L2 norm = sqrt(sum of squares)\n"
        "    norm_b = np.linalg.norm(b)\n"
        "    \n"
        "    if norm_a == 0 or norm_b == 0:          # guard against zero vectors\n"
        "        return 0.0\n"
        "    \n"
        "    return float(dot_product / (norm_a * norm_b))"
    )

    # ============================================================
    # CHAPTER 7: Chunking
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("Chunking Strategy — Why It Matters", number=7)

    pdf.body_text(
        "Chunking is one of the most impactful parameters in a RAG system. "
        "Too small = no context. Too large = diluted signal, fewer chunks fit in prompt."
    )

    pdf.section_title("What is RecursiveCharacterTextSplitter?")
    pdf.body_text(
        "It tries a list of separators in order: paragraph break (\\n\\n), "
        "line break (\\n), sentence end ('. '), space, then single characters. "
        "At each level, it only goes to the next separator if the current one "
        "would produce chunks that are too large. This preserves semantic boundaries."
    )

    pdf.section_title("Why 500 Characters with 50 Overlap?")
    pdf.body_text("500 characters is approximately 75–100 words — enough context to answer "
                  "a focused question without overwhelming the retrieval signal.")
    pdf.body_text("50-character overlap ensures sentences that fall on a chunk boundary "
                  "appear in both chunks, so they're findable regardless of where the split "
                  "happened.")

    pdf.section_title("Chunking Size Tradeoffs")
    pdf.code_block(
        "Small chunks (100-200 chars):\n"
        "  + More precise retrieval (less noise per chunk)\n"
        "  - Less context per chunk (may miss surrounding explanation)\n"
        "  - Need more chunks to cover a document\n"
        "\n"
        "Medium chunks (400-600 chars):  <-- THIS PROJECT\n"
        "  + Good balance of precision and context\n"
        "  + Works well for most document types\n"
        "\n"
        "Large chunks (1000-2000 chars):\n"
        "  + More context per chunk\n"
        "  - Retrieval is less precise (each chunk covers many topics)\n"
        "  - Fewer chunks fit in the context window"
    )

    # ============================================================
    # CHAPTER 8: Structured Output
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("Structured Output & Pydantic", number=8)

    pdf.body_text(
        "Structured output (also called 'JSON mode' or 'function calling') ensures "
        "the model's response always conforms to a predefined schema. This is fundamentally "
        "different from asking the model to 'respond in JSON' — it's enforced at the API level."
    )

    pdf.section_title("The Pydantic Schema")
    pdf.code_block(
        "from pydantic import BaseModel, Field\n"
        "\n"
        "class StructuredAnswer(BaseModel):\n"
        "    answer: str = Field(\n"
        "        description='The answer derived from context.'\n"
        "    )\n"
        "    confidence: float = Field(\n"
        "        ge=0.0, le=1.0,\n"
        "        description='Confidence score between 0 and 1.'\n"
        "    )\n"
        "    source_chunk_ids: list[str] = Field(\n"
        "        description='Chunk IDs that contain evidence.'\n"
        "    )"
    )

    pdf.section_title("The API Call")
    pdf.code_block(
        "schema = StructuredAnswer.model_json_schema()\n"
        "schema['additionalProperties'] = False  # required by Azure\n"
        "\n"
        "response = client.chat.completions.create(\n"
        "    model=CHAT_DEPLOYMENT,\n"
        "    messages=messages,\n"
        "    response_format={\n"
        "        'type': 'json_schema',\n"
        "        'json_schema': {\n"
        "            'name': 'StructuredAnswer',\n"
        "            'strict': True,\n"
        "            'schema': schema,\n"
        "        }\n"
        "    },\n"
        "    temperature=0.0,  # deterministic for structured output\n"
        ")"
    )

    pdf.section_title("Why Not Just Ask for JSON?")
    pdf.body_text(
        "Prompt-based JSON (adding 'respond in JSON' to your prompt) is unreliable. "
        "The model may forget, add markdown code fences, include trailing commas, "
        "or return valid JSON that's missing required fields. Schema-enforced output "
        "gives you a hard guarantee: if the API returns 200 OK, your schema is satisfied."
    )

    # ============================================================
    # CHAPTER 9: Logging
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("Logging & Observability", number=9)

    pdf.body_text(
        "Every query is logged to queries_log.json — a JSON array where each entry "
        "contains the complete record of what happened: what was asked, what was retrieved, "
        "what was sent to the LLM, what came back, how much it cost, and how long it took."
    )

    pdf.section_title("Log Record Structure")
    pdf.code_block(
        "{\n"
        "  'timestamp': '2025-01-15T14:30:22.123456+00:00',\n"
        "  'mode': 'system-separated',\n"
        "  'question': 'What is the main contribution of this paper?',\n"
        "  'retrieved_chunks': [\n"
        "    {\n"
        "      'chunk_id': 'chunk_0003',\n"
        "      'source_page': 2,\n"
        "      'score': 0.912345,\n"
        "      'text_snippet': 'The main contribution is a novel...'\n"
        "    },\n"
        "    ...\n"
        "  ],\n"
        "  'prompt_sent': [\n"
        "    {'role': 'system', 'content': 'You are a precise...'},\n"
        "    {'role': 'user',   'content': 'DOCUMENT CONTEXT:...'}\n"
        "  ],\n"
        "  'raw_response': 'The main contribution is...',\n"
        "  'usage': {\n"
        "    'prompt_tokens': 412,\n"
        "    'completion_tokens': 87,\n"
        "    'total_tokens': 499\n"
        "  },\n"
        "  'latency_ms': 1842.3\n"
        "}"
    )

    pdf.section_title("What to Look For in Your Logs")
    pdf.bullet("Compare prompt_tokens across modes — few-shot will always be higher than naive")
    pdf.bullet("Compare latency_ms — structured mode may be slower due to schema enforcement")
    pdf.bullet("Look at retrieval scores — are they all above 0.8? Or are you getting 0.6 scores?")
    pdf.bullet("Read the full prompt_sent to see exactly what the model received")
    pdf.bullet("Compare raw_response quality across modes for the same question")

    pdf.section_title("Analyzing Logs with Python")
    pdf.code_block(
        "import json, pandas as pd\n"
        "\n"
        "with open('queries_log.json') as f:\n"
        "    logs = json.load(f)\n"
        "\n"
        "df = pd.DataFrame([\n"
        "    {\n"
        "        'mode':       r['mode'],\n"
        "        'tokens':     r['usage']['total_tokens'],\n"
        "        'latency_ms': r['latency_ms'],\n"
        "        'question':   r['question'][:50],\n"
        "    }\n"
        "    for r in logs\n"
        "])\n"
        "print(df.groupby('mode')[['tokens', 'latency_ms']].mean())"
    )

    # ============================================================
    # CHAPTER 10: Interview Q&A — THE BIG SECTION
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("Interview Questions & Answers", number=10)

    pdf.body_text(
        "This chapter covers every question you might be asked about this project — "
        "from fundamentals to architectural deep dives. Questions are grouped by topic."
    )

    # --- RAG Fundamentals ---
    pdf.section_title("RAG Fundamentals")

    questions = [
        (
            "What is RAG and what problem does it solve?",
            "RAG (Retrieval-Augmented Generation) combines a retrieval system with a language model. "
            "The problem it solves: LLMs can't access private documents or knowledge that appeared "
            "after their training cutoff. RAG retrieves relevant passages from your documents at "
            "query time and injects them into the prompt, grounding the LLM's response in actual "
            "document content rather than potentially hallucinated memory."
        ),
        (
            "Why not just fine-tune the LLM on your documents?",
            "Fine-tuning bakes knowledge into model weights. It's expensive, requires a training "
            "pipeline, and becomes stale the moment your documents change. RAG is dynamic — "
            "update a document, re-embed it, and the next query sees the new content. Fine-tuning "
            "is better for changing model behavior (style, format, domain-specific reasoning). "
            "RAG is better for knowledge retrieval from changing document corpora."
        ),
        (
            "What is the difference between RAG and prompt stuffing?",
            "Prompt stuffing puts the entire document into the context window. RAG first retrieves "
            "only the relevant passages. The advantages of RAG: (1) Works for documents larger than "
            "the context window. (2) Cheaper — you only pay tokens for the relevant chunks, not "
            "the whole document. (3) Often more accurate — a focused context reduces noise."
        ),
        (
            "What are the two main components of a RAG pipeline?",
            "Retriever: finds relevant chunks (uses embeddings + similarity search). "
            "Generator: synthesizes an answer from the retrieved chunks (the LLM). "
            "The quality of your RAG system depends heavily on BOTH — great retrieval with "
            "a weak generator fails, and a great generator with poor retrieval hallucinates."
        ),
        (
            "What is an embedding?",
            "An embedding is a dense vector of floating-point numbers that represents the semantic "
            "meaning of text. text-embedding-3-small produces 1536-dimensional vectors. Texts with "
            "similar meanings have embeddings that point in similar directions in this "
            "1536-dimensional space, which is why cosine similarity works as a semantic search metric."
        ),
        (
            "What is chunking and why is it necessary?",
            "Chunking splits long documents into shorter pieces that can be individually embedded "
            "and retrieved. Necessary because: (1) Embedding models have token limits. "
            "(2) You want to retrieve the specific passage that answers the question, not the "
            "whole document. (3) Retrieval precision improves with smaller, focused chunks."
        ),
    ]

    for q, a in questions:
        pdf.qa_box(q, a)

    # --- Architecture Questions ---
    pdf.section_title("Architecture & Design")

    arch_questions = [
        (
            "Why is the vector store in-memory? What would you use in production?",
            "In-memory (a Python list) is used because this is a learning project — it makes "
            "the data structure obvious and requires zero dependencies. In production: "
            "Pinecone (managed, serverless), Weaviate, pgvector (PostgreSQL extension), "
            "Azure AI Search, or Chroma. These support millions of vectors, persistence, "
            "metadata filtering, and ANN search algorithms (HNSW, IVF) that are orders "
            "of magnitude faster than brute-force cosine search."
        ),
        (
            "What is Approximate Nearest Neighbor (ANN) search?",
            "ANN finds the approximately (not exactly) nearest vectors to a query. Algorithms "
            "like HNSW (Hierarchical Navigable Small World) and IVF (Inverted File Index) "
            "precompute index structures that allow sub-linear search time. For 1M vectors, "
            "exact cosine search (what we do) takes ~seconds; ANN takes ~milliseconds. "
            "The trade-off is a small probability of missing the true nearest neighbor."
        ),
        (
            "Why use RecursiveCharacterTextSplitter? Why not just split on newlines?",
            "RecursiveCharacterTextSplitter tries multiple separator levels in order "
            "(paragraph → sentence → word → character). This means it respects natural "
            "text boundaries as much as possible. Splitting only on newlines can create "
            "very uneven chunks — one line might be 10 characters, another 800. "
            "The recursive approach produces more consistent, semantically coherent chunks."
        ),
        (
            "Why does chunk overlap matter?",
            "If a sentence falls on a chunk boundary, it gets cut in half. Without overlap, "
            "neither chunk contains the complete sentence — it becomes unfindable. "
            "With 50-character overlap, each boundary sentence appears (partially) in both "
            "the preceding and following chunk, ensuring it can be retrieved."
        ),
        (
            "Why do you batch embedding calls in groups of 16?",
            "Azure OpenAI's embedding endpoint has request size limits (tokens per request). "
            "Batching 16 texts per call is a safe default that stays within limits while "
            "reducing the number of network round-trips compared to embedding one text at a time."
        ),
        (
            "How would you handle a PDF that's mostly images (scanned document)?",
            "pypdf extracts digital text embedded in PDFs. Scanned PDFs contain images of text, "
            "not actual text characters. Solution: use OCR (Optical Character Recognition) "
            "before chunking — e.g., pytesseract, Azure Document Intelligence, or "
            "Amazon Textract. Azure Document Intelligence is the enterprise choice as it "
            "integrates directly with Azure OpenAI."
        ),
    ]

    for q, a in arch_questions:
        pdf.qa_box(q, a)

    # --- Prompt Engineering ---
    pdf.add_page()
    pdf.section_title("Prompt Engineering")

    pe_questions = [
        (
            "What is the difference between the system and user message in the OpenAI API?",
            "The system message defines the model's persistent role, constraints, and behavior. "
            "It's processed as a high-priority instruction that shapes how the model interprets "
            "everything else. The user message is the actual query. Models tend to follow system "
            "message instructions more reliably than the same instructions in a user message. "
            "This is why grounding instructions ('only answer from context') belong in the system message."
        ),
        (
            "Why is few-shot prompting effective?",
            "LLMs are excellent pattern matchers. By showing 2–5 complete examples of the "
            "desired input→output behavior, you implicitly communicate format, tone, citation "
            "style, and edge case handling (e.g., 'when the answer isn't in the document, say X'). "
            "Often more effective than writing longer instructions because examples bypass the "
            "need for the model to interpret abstract instructions."
        ),
        (
            "What is the risk of few-shot prompting?",
            "Examples consume tokens. If each example is 300 tokens, two examples add 600 tokens "
            "to every request. For high-volume applications, this cost adds up. Also, if your "
            "examples don't cover edge cases that appear in production, the model may interpolate "
            "incorrectly. The examples need to be carefully chosen and maintained."
        ),
        (
            "What is structured output and why is it better than 'respond in JSON'?",
            "Structured output (JSON schema enforcement via the API's response_format parameter) "
            "guarantees the response matches your schema before the API returns it. "
            "'Respond in JSON' is unreliable — the model may add markdown fences (```json), "
            "include trailing commas, omit required fields, or return entirely wrong structure. "
            "Schema enforcement catches these errors internally and retries, so you get a "
            "parse-safe response every time."
        ),
        (
            "Why set temperature=0.0 for structured mode?",
            "Temperature controls output randomness. Higher temperature = more varied, creative "
            "output. For structured output, you want determinism — the model should follow the "
            "schema consistently, not explore creative variations. Temperature=0.0 makes the "
            "model pick the highest-probability token at each step, maximizing consistency."
        ),
        (
            "What is grounding in the context of RAG?",
            "Grounding means constraining the LLM to base its answer on specific provided "
            "evidence rather than its general training knowledge. In our system, we ground "
            "the model by instructing it in the system message to answer ONLY from the provided "
            "context chunks. This reduces hallucination and makes answers auditable "
            "— you can always check which chunk the answer came from."
        ),
        (
            "How would you improve the few-shot examples in this project?",
            "The current examples are generic (machine learning topic). Better examples would: "
            "(1) Be drawn from the actual document being queried. (2) Cover diverse question types. "
            "(3) Include an example where confidence should be low. (4) Demonstrate the citation "
            "format you want. Dynamic few-shot — selecting examples most similar to the current "
            "query from a pre-built example library — is even more effective."
        ),
    ]

    for q, a in pe_questions:
        pdf.qa_box(q, a)

    # --- Azure OpenAI Specifics ---
    pdf.add_page()
    pdf.section_title("Azure OpenAI Specifics")

    az_questions = [
        (
            "What is the difference between AzureOpenAI and OpenAI Python clients?",
            "AzureOpenAI is the Azure-specific client from the openai SDK. Key differences: "
            "(1) You specify azure_endpoint instead of a base URL. (2) You pass the deployment "
            "name as the model parameter, not the OpenAI model name. (3) You pass api_version "
            "which corresponds to an Azure API version, not an OpenAI model version. "
            "(4) Authentication can use an API key OR a Microsoft Entra ID token."
        ),
        (
            "What is an Azure OpenAI deployment?",
            "In Azure OpenAI, a deployment is an instance of a base model (e.g., gpt-4o) "
            "that you create in your resource with a specific name. The deployment name is what "
            "you pass as the 'model' parameter in API calls. You can have multiple deployments "
            "of the same base model with different names, rate limits, or configurations."
        ),
        (
            "What is the API version and why does it matter?",
            "Azure OpenAI uses versioned APIs. Each version may support different features. "
            "2024-02-01 supports structured output (json_schema response_format). "
            "Older versions may not. Always use a recent stable version. The version is sent "
            "as a query parameter on every API request."
        ),
        (
            "What is the difference between text-embedding-3-small and ada-002?",
            "text-embedding-3-small is newer and better on most benchmarks while being cheaper. "
            "It produces 1536-dimensional vectors. text-embedding-ada-002 is the older model "
            "(also 1536-dimensional) but with lower performance on retrieval tasks. "
            "Important: you must use the SAME embedding model for both indexing and querying. "
            "Embeddings from different models are not comparable."
        ),
        (
            "How does Azure OpenAI pricing work?",
            "Azure OpenAI charges per 1,000 tokens (or per 1M tokens in newer pricing tables). "
            "Embeddings are very cheap ($0.02/1M tokens for text-embedding-3-small). "
            "Chat models vary: gpt-4o-mini is $0.15/$0.60 per 1M input/output tokens, "
            "gpt-4o is $5/$15 per 1M input/output tokens. You only pay for what you use — "
            "no minimum or subscription for the API."
        ),
    ]

    for q, a in az_questions:
        pdf.qa_box(q, a)

    # --- Python Code Questions ---
    pdf.add_page()
    pdf.section_title("Python Code & Implementation")

    code_questions = [
        (
            "Why store embeddings as plain list[float] rather than numpy arrays?",
            "list[float] is the native format returned by the API and is JSON-serializable. "
            "We convert to numpy arrays only during cosine similarity computation (np.array(vec)). "
            "If we stored numpy arrays in our dicts, serializing to JSON for the log file "
            "would require a custom encoder. Plain lists keep the code simple."
        ),
        (
            "What does response.data in the embedding response contain?",
            "client.embeddings.create() returns a CreateEmbeddingResponse. "
            "response.data is a list of Embedding objects, one per input text. "
            "Each Embedding has: .embedding (list[float]), .index (position in input list), "
            ".object ('embedding'). They're returned sorted by .index, so the order "
            "matches your input batch order."
        ),
        (
            "Why is load_dotenv() called at the top level (module scope)?",
            "load_dotenv() reads the .env file and sets environment variables in the process. "
            "It needs to run before any os.getenv() calls. Calling it at module scope ensures "
            "it runs immediately when the script is imported/executed, before any configuration "
            "variables are read."
        ),
        (
            "Why use Path() from pathlib instead of string paths?",
            "Path objects are cross-platform (handle Windows backslash / Unix forward slash "
            "automatically), support .exists(), .suffix, and other filesystem operations, "
            "and compose naturally with / operator. str(path) converts back to string when "
            "needed (e.g., for pypdf)."
        ),
        (
            "Why use time.perf_counter() instead of time.time() for latency?",
            "time.perf_counter() uses the highest-resolution timer available on the system "
            "for measuring short durations. time.time() measures wall-clock time but may have "
            "lower resolution. For sub-second measurements like API latency, perf_counter "
            "is more accurate."
        ),
        (
            "How does the logger avoid overwriting existing log entries?",
            "log_query() reads the existing JSON array from queries_log.json (if it exists), "
            "appends the new record to the Python list, then writes the entire list back. "
            "This is simple but has a race condition in multi-process scenarios. For production, "
            "use append-only JSONL format or a proper database."
        ),
        (
            "What happens if the model returns text that doesn't parse as the Pydantic schema?",
            "In structured mode, the Azure API validates the schema before returning. If the "
            "validation fails internally, the API retries. By the time your code receives a "
            "200 response, the JSON is guaranteed to be schema-valid. The try/except in our "
            "code is a belt-and-suspenders safety net for edge cases or API version differences."
        ),
        (
            "Why is temperature set to 0.2 for non-structured modes?",
            "A small amount of temperature (0.1–0.3) produces more natural, varied language "
            "than temperature=0.0 (which can feel robotic/repetitive) while still being quite "
            "deterministic. For factual Q&A, you want the model to be focused but not mechanical. "
            "Structured mode uses 0.0 because schema compliance needs maximum determinism."
        ),
    ]

    for q, a in code_questions:
        pdf.qa_box(q, a)

    # --- Advanced Questions ---
    pdf.add_page()
    pdf.section_title("Advanced Topics")

    adv_questions = [
        (
            "What is Hybrid Search and how would you add it to this project?",
            "Hybrid search combines dense retrieval (embedding similarity) with sparse retrieval "
            "(keyword matching, e.g., BM25). Dense search finds semantically related chunks; "
            "sparse search finds chunks with exact keyword matches. To add it: compute BM25 "
            "scores alongside cosine scores, then combine them with a weighted sum (e.g., "
            "0.7 * cosine + 0.3 * BM25). Libraries: rank_bm25 for BM25 scoring."
        ),
        (
            "What is re-ranking and when would you use it?",
            "Re-ranking adds a second retrieval step: first retrieve top-20 candidates by "
            "embedding similarity (fast, cheap), then run a cross-encoder model over all 20 "
            "to pick the truly best top-3 (slower, more accurate). Cross-encoders jointly "
            "encode the query + chunk together, capturing interactions that bi-encoder "
            "embeddings miss. Use when retrieval quality is the bottleneck. "
            "Library: sentence-transformers cross-encoders."
        ),
        (
            "What is query expansion?",
            "Query expansion generates multiple reformulations of the user's question before "
            "retrieval. For example, 'What is ML?' might expand to ['machine learning definition', "
            "'what does ML stand for', 'ML overview']. Retrieve chunks for all reformulations, "
            "merge and deduplicate, then send the top-K to the LLM. This increases recall — "
            "useful when users ask questions in ways that don't match the document's vocabulary."
        ),
        (
            "How would you handle multi-document RAG?",
            "The current code loads one PDF. For multi-document: (1) Run the same indexing "
            "pipeline for each document. (2) Add a 'source_document' field to each chunk. "
            "(3) Merge all chunks into a single vector store. (4) Retrieval automatically "
            "searches across all documents. (5) Include source_document in the prompt context "
            "so the LLM can cite which document the answer came from."
        ),
        (
            "What is chunking by semantic similarity (vs fixed size)?",
            "Instead of splitting by character count, semantic chunking computes the "
            "embedding similarity between consecutive sentences. A chunk boundary is created "
            "where the similarity drops significantly — indicating a topic change. This "
            "produces chunks that are coherent by topic, not just by character count. "
            "LangChain's SemanticChunker implements this, but it requires an embedding call "
            "for every sentence — significantly more expensive."
        ),
        (
            "How would you evaluate RAG quality?",
            "Several metrics: (1) Retrieval: recall@k — what fraction of relevant chunks are "
            "in the top-k? (2) Generation: answer faithfulness (does the answer reflect "
            "the retrieved context?), answer relevance (does it answer the question?). "
            "Frameworks: RAGAS (open-source RAG evaluation). For this project: compare "
            "the 4 modes' answers manually, look for hallucinations, check if answers "
            "that should be 'not found' are correctly handled."
        ),
        (
            "What are the main failure modes of RAG?",
            "1. Retrieval failure: the answer exists in the document but the right chunk "
            "isn't retrieved (wrong embedding, bad chunking, query-document vocabulary mismatch). "
            "2. Context poisoning: irrelevant chunks are retrieved and confuse the LLM. "
            "3. Faithful but wrong: the LLM accurately reflects the chunk, but the chunk "
            "contains outdated or incorrect information. "
            "4. Hallucination despite grounding: the LLM mixes retrieved context with training "
            "knowledge, especially with weak system prompts (this is why grounding matters). "
            "5. Context overflow: too many chunks fill the context window and relevant info "
            "gets 'lost in the middle'."
        ),
        (
            "What is 'lost in the middle' problem in LLMs?",
            "Research shows LLMs perform worse at using information located in the middle of a "
            "long context compared to the beginning or end (the 'lost in the middle' effect, "
            "Liu et al. 2023). Mitigation: put the most relevant chunk first in the context, "
            "keep context windows short (only top-3 chunks, not top-20), or use models with "
            "better long-context performance (GPT-4o with 128k context)."
        ),
        (
            "How would you make the retrieval better for complex multi-part questions?",
            "Decompose the question: use an LLM to split 'What is X and how does it relate to Y?' "
            "into ['What is X?', 'What is Y?', 'How do X and Y relate?']. Retrieve chunks for "
            "each sub-question separately, merge results, deduplicate, then answer the original "
            "question with all relevant context. This is 'step-back prompting' or "
            "'decomposed retrieval' — advanced RAG technique."
        ),
    ]

    for q, a in adv_questions:
        pdf.qa_box(q, a)

    # --- Behavioral / Design Questions ---
    pdf.add_page()
    pdf.section_title("System Design & Behavioral Questions")

    design_questions = [
        (
            "How would you scale this system to 10,000 users?",
            "Replace in-memory vector store with a managed vector database (Pinecone, Azure AI Search). "
            "Move indexing to an async background job triggered by document uploads. "
            "Cache embeddings for repeated queries. Add a queue (Azure Service Bus) between "
            "the web layer and the LLM calls to handle bursts. Monitor Azure OpenAI TPM/RPM "
            "limits and request quota increases. Use gpt-4o-mini instead of gpt-4o for "
            "non-critical queries to reduce cost and latency."
        ),
        (
            "How would you test this RAG pipeline?",
            "Unit tests: test cosine_similarity with known vectors, test chunking produces "
            "correct sizes, test log_query writes correct JSON. Integration tests: mock the "
            "Azure API (using unittest.mock), verify the full pipeline produces a response "
            "for a given PDF + question. Evaluation tests: a golden dataset of questions + "
            "expected answers from a specific PDF, measure exact/fuzzy match rates."
        ),
        (
            "Why did you choose to log the full prompt_sent in the log file?",
            "The full prompt is the most important debugging artifact. When an answer is wrong, "
            "the first question is always: 'what exactly did the model receive?' If the relevant "
            "chunk was retrieved but the answer is wrong, the problem is in the generation step. "
            "If the relevant chunk wasn't retrieved, the problem is in the retrieval step. "
            "Without logging the full prompt, you can't distinguish these failure modes."
        ),
        (
            "What would you change first if the answers were low quality?",
            "Systematic diagnosis using the log file: (1) Check retrieval scores — are the "
            "top chunks actually relevant? If scores are below 0.75, the retrieval is failing. "
            "Fix: adjust chunk size, try query expansion, add re-ranking. "
            "(2) If retrieval looks good, read the full prompt_sent — is the context clearly "
            "formatted? Fix: improve context formatting. "
            "(3) If context is good, try a stronger model (gpt-4o vs gpt-4o-mini) or "
            "switch from naive to system-separated mode."
        ),
        (
            "How is this project different from using LangChain's RAG chain?",
            "LangChain would abstract all of this into ~10 lines of chain composition. "
            "That's fine for rapid prototyping, but you wouldn't see: how chunks are structured, "
            "what embeddings look like, how cosine similarity works, what exact prompt is sent, "
            "or what the raw API response contains. This project makes every step explicit "
            "so you understand what RAG actually does — then you can use LangChain "
            "knowing what it's doing for you."
        ),
    ]

    for q, a in design_questions:
        pdf.qa_box(q, a)

    # ============================================================
    # CHAPTER 11: Common Pitfalls
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("Common Pitfalls & Troubleshooting", number=11)

    pitfalls = [
        (
            "Error: AZURE_OPENAI_KEY not set",
            "You haven't created a .env file. Run: copy .env.example .env\n"
            "Then open .env and fill in your actual Azure values."
        ),
        (
            "Error: 404 DeploymentNotFound",
            "The deployment name in your .env doesn't match the actual deployment name "
            "in Azure OpenAI Studio. Check Deployments → the exact deployment name (case-sensitive)."
        ),
        (
            "Error: 401 Unauthorized",
            "Your AZURE_OPENAI_KEY is wrong or expired. Get a fresh key from "
            "Azure Portal → Your Resource → Keys and Endpoint."
        ),
        (
            "Error: 429 Rate Limit Exceeded",
            "You've hit the TPM (tokens per minute) or RPM (requests per minute) limit. "
            "Solutions: (1) Add time.sleep(1) between embedding batches. (2) Reduce batch size. "
            "(3) Request a quota increase in Azure Portal."
        ),
        (
            "Structured mode: json_schema not supported",
            "Your API version doesn't support response_format with json_schema. "
            "Update AZURE_OPENAI_API_VERSION to 2024-08-01-preview or later."
        ),
        (
            "PDF loads 0 chunks",
            "The PDF may be image-based (scanned). pypdf can only extract digital text. "
            "Use Azure Document Intelligence or Tesseract OCR for scanned documents."
        ),
        (
            "All retrieval scores are below 0.6",
            "The query vocabulary is very different from the document vocabulary. "
            "Try: (1) Query expansion. (2) A different embedding model. "
            "(3) Check if the PDF extracted correctly (print the raw text)."
        ),
        (
            "The model ignores the context and answers from its training data",
            "Your system message grounding instructions are too weak. Strengthen them: "
            "'You MUST ONLY use the provided context. If the answer is not explicitly "
            "stated in the context below, respond with: The answer was not found.'"
        ),
    ]

    for error, solution in pitfalls:
        pdf.set_fill_color(255, 245, 245)
        pdf.set_draw_color(220, 100, 100)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(180, 40, 40)
        y0 = pdf.get_y()
        pdf.multi_cell(170, 6, f"Problem: {error}", fill=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(40, 40, 40)
        pdf.set_fill_color(245, 255, 245)
        pdf.set_draw_color(100, 180, 100)
        pdf.multi_cell(170, 6, f"Solution: {solution}")
        pdf.ln(2)

    # ============================================================
    # CHAPTER 12: Extensions
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("How to Extend This Project", number=12)

    pdf.body_text(
        "This project is designed to be extended. Here are the natural next steps "
        "in order of increasing complexity."
    )

    extensions = [
        ("Easy", "Multi-PDF support", "Run the indexing loop for multiple PDFs, add source_document to chunks."),
        ("Easy", "Conversational memory", "Append previous Q&A pairs to the messages list for context."),
        ("Easy", "Better retrieval display", "Show the full chunk text, not just a preview, before answering."),
        ("Medium", "Hybrid search (BM25 + dense)", "Add rank_bm25, compute BM25 scores, combine with cosine."),
        ("Medium", "Re-ranking", "Add sentence-transformers cross-encoder to re-rank top-20 → top-3."),
        ("Medium", "Azure AI Search integration", "Replace in-memory list with Azure AI Search vector index."),
        ("Medium", "Log analysis script", "Script to compare token usage and latency across all 4 modes."),
        ("Hard", "FastAPI service", "Wrap the pipeline in an API endpoint (explicitly out of scope here)."),
        ("Hard", "Streaming responses", "Use stream=True in the completion call for real-time output."),
        ("Hard", "RAGAS evaluation", "Automated quality scoring for retrieval and answer faithfulness."),
    ]

    pdf.set_font("Helvetica", "B", 10)
    for difficulty, title, desc in extensions:
        color = (40, 140, 40) if difficulty == "Easy" else (180, 100, 0) if difficulty == "Medium" else (180, 40, 40)
        pdf.set_text_color(*color)
        pdf.cell(15, 7, f"[{difficulty[0]}]")
        pdf.set_text_color(30, 64, 175)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(55, 7, title)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(40, 40, 40)
        pdf.multi_cell(0, 7, desc)

    # Final note
    pdf.ln(6)
    pdf.info_box(
        "Keep Going",
        "You now have a production-quality learning RAG system. The next step:\n"
        "run all 4 modes on the same 10 questions, export the queries_log.json to\n"
        "a spreadsheet, and compare quality vs cost vs latency across modes.\n"
        "That analysis will teach you more about prompt engineering than any tutorial."
    )

    # Save
    output_path = r"c:\Users\Vikas Vashistha\OneDrive\Desktop\RAG_Project\rag_project_complete_guide.pdf"
    pdf.output(output_path)
    print(f"PDF saved to: {output_path}")
    return output_path


if __name__ == "__main__":
    build_pdf()
