# Azure OpenAI RAG Q&A System

A fully explicit, framework-light **Retrieval-Augmented Generation (RAG)** pipeline built with Python and Azure OpenAI. Every step — PDF loading, chunking, embedding, cosine search, prompting, and structured output — is written in plain, readable code with **zero abstraction layers**.

> **Learning objective:** Understand what RAG actually does under the hood, without a framework hiding the details.

---

## What It Does

```
PDF → Text Extraction → Chunking → Embedding → Vector Store (in-memory)
                                                        ↓
User Question → Embed → Cosine Search → Top-3 Chunks → Prompt → Azure OpenAI → Answer
```

---

## Prerequisites

- Python 3.11+
- An Azure subscription with an **Azure OpenAI** resource
- Two deployments in that resource:
  1. An **embedding** model (e.g., `text-embedding-3-small`)
  2. A **chat** model (e.g., `gpt-4o` or `gpt-4o-mini`)

---

## Azure OpenAI Setup

### Step 1 — Create an Azure OpenAI Resource
1. Go to [portal.azure.com](https://portal.azure.com)
2. Search for **"Azure OpenAI"** → **Create**
3. Choose your subscription, resource group, region, and a unique name
4. Wait for deployment to complete (~2 minutes)

### Step 2 — Deploy Models
1. Open your new resource → click **"Go to Azure OpenAI Studio"**
2. Navigate to **Deployments** → **+ Create new deployment**
3. Deploy an embedding model:
   - Model: `text-embedding-3-small` (recommended)
   - Deployment name: e.g., `text-embedding-3-small`
4. Deploy a chat model:
   - Model: `gpt-4o` or `gpt-4o-mini`
   - Deployment name: e.g., `gpt-4o`

### Step 3 — Get Your Credentials
From the Azure Portal, open your Azure OpenAI resource:
- **Endpoint**: Shown on the Overview page (e.g., `https://my-resource.openai.azure.com/`)
- **API Key**: Keys and Endpoint → Key 1

---

## Installation

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/rag-azure-openai
cd rag-azure-openai

# Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
copy .env.example .env     # Windows
# cp .env.example .env     # Mac/Linux
# Then edit .env with your actual values
```

---

## Running the System

### Basic usage
```bash
python rag_azure.py my_document.pdf
```
This defaults to `--mode system-separated`.

### Choosing a mode
```bash
# Mode 1: Naive — single prompt, everything concatenated
python rag_azure.py my_document.pdf --mode naive

# Mode 2: System-separated — grounding rules in system message
python rag_azure.py my_document.pdf --mode system-separated

# Mode 3: Few-shot — system-separated + 2 example Q&A pairs
python rag_azure.py my_document.pdf --mode few-shot

# Mode 4: Structured — schema-enforced JSON output
python rag_azure.py my_document.pdf --mode structured
```

### What you'll see
After the PDF loads and chunks are embedded, you get an interactive prompt:
```
❓ Your question: What is the main topic of this document?

──────────────────────────────────────────────────────────
  📄 RETRIEVED CHUNKS (cosine similarity scores)
──────────────────────────────────────────────────────────
  [1] chunk_0003 | Page 2 | Score: 0.8741
      The document covers the fundamentals of machine learning...
  [2] chunk_0001 | Page 1 | Score: 0.8120
      This paper introduces a new approach to supervised learning...
  [3] chunk_0010 | Page 4 | Score: 0.7654
      In summary, this work demonstrates...
──────────────────────────────────────────────────────────

  💬 ANSWER (system-separated)
  ══════════════════════════════════════════════════════════
  The main topic is the fundamentals of machine learning...

  📊 Tokens — prompt: 412 | completion: 87 | total: 499
  ⏱️  Latency: 1842 ms
```

### Reviewing logs
Every query is logged to `queries_log.json` in the current directory:
```bash
# Pretty-print the log
python -c "import json; print(json.dumps(json.load(open('queries_log.json')), indent=2))"
```

---

## The 4 Prompt Engineering Modes — Explained

### 1. `naive` — The Starting Point

**What it does:** Dumps everything into a single user message — the context blocks and the question — with a brief instruction like "use this context to answer."

**Why you'd use it:** You wouldn't, in production. But it's a useful baseline. When you compare `naive` against the other modes in your log file, you'll often see it drift off-topic, make up details not in the document, or miss the specific constraints you care about. It's the "control group" that shows you what goes wrong without careful prompting.

**When it can work:** Very short documents (a single paragraph), or when you're testing whether the model even understands the content at all.

---

### 2. `system-separated` — The Professional Baseline

**What it does:** Moves the grounding rules ("only answer from the document, say 'not found' if it's not there") into the **system message**. The user message carries only the retrieved context and the question.

**Why you'd use it:** The system message sets the model's persistent *role and constraints* — it's processed differently from user content and tends to be followed more reliably. By separating "what you are" (system) from "what I'm asking you now" (user), you get more consistent behavior. This is the mode you'd start with for any production RAG application.

**When to choose it:** Default for most RAG use cases. Low cost, predictable, easy to tune.

---

### 3. `few-shot` — Teaching By Example

**What it does:** Same as system-separated, but prepends 2 complete example exchanges (question → ideal answer) before the real question. The examples demonstrate exactly the format, length, and citation style you want.

**Why you'd use it:** Language models are excellent pattern matchers. If you show them a perfect example of "here's how I want you to cite sources" or "here's how to handle a question with no answer," they replicate that pattern faithfully on new questions. Few-shot is especially powerful when your desired output format is non-standard — tables, bullet points with specific structure, or multilingual answers.

**When to choose it:** When you notice the model's output format keeps drifting from what you want. Adding examples is often cheaper and more reliable than writing longer instructions.

---

### 4. `structured` — When Code Reads the Answer

**What it does:** Uses Azure OpenAI's **schema-enforced JSON output** (not just asking the model to "respond in JSON"). The response is validated against a `Pydantic` model with three fields: `answer` (string), `confidence` (float 0–1), `source_chunk_ids` (list of strings). If the model's output doesn't match the schema, the API rejects it internally and retries.

**Why you'd use it:** In any system where your code needs to process the model's response programmatically — storing it in a database, routing based on confidence, feeding it to another system — free-text answers are a liability. Structured output gives you a **contract**: you know exactly what fields you'll get, what types they'll be, and the parse will never fail. The confidence score also lets you build thresholds ("if confidence < 0.5, escalate to a human").

**When to choose it:** Whenever the answer leaves the chat interface and enters a pipeline. APIs, databases, dashboards — anything that reads the output.

---

## Project Structure

```
rag-azure-openai/
├── rag_azure.py          ← Main script (entire pipeline in one file)
├── requirements.txt      ← Python dependencies
├── Dockerfile            ← Multi-stage Docker build
├── docker-compose.yml    ← Local dev convenience wrapper
├── .dockerignore         ← Keeps secrets and caches out of the image
├── .env.example          ← Environment variable template
├── README.md             ← This file
├── .gitignore            ← Excludes .env and queries_log.json
└── queries_log.json      ← Auto-created; one record per query (gitignored)
```

---

## Key Design Decisions

| Decision | Why |
|---|---|
| Single file | Every step is visible; no hopping between modules |
| In-memory vector store | No external DB needed; simple list of dicts |
| Pure numpy cosine search | Shows exactly what similarity search does |
| Only one LangChain import | `RecursiveCharacterTextSplitter` saves ~50 lines of splitting logic |
| Pydantic for structured output | Real schema enforcement, not prompt-based JSON guessing |
| JSON logging | Complete paper trail; importable into pandas for analysis |

---

## Docker & Deployment

### Build & run locally

```bash
# 1. Create your PDF input folder
mkdir pdfs logs
cp my_document.pdf pdfs/document.pdf

# 2. Build the image
docker build -t rag-azure .

# 3. Run (reads .env automatically via docker compose)
docker compose run --rm rag

# Override mode or PDF:
docker compose run --rm rag python rag_azure.py /app/data/document.pdf --mode structured
```

> **Secrets:** Your `.env` file is passed in at runtime by `docker-compose.yml`.
> It is listed in `.dockerignore` and is **never baked into the image**.

---

### Deploy to Azure Container Apps

```bash
# 1. Push image to Azure Container Registry (ACR)
az acr login --name <your-acr-name>
docker tag rag-azure <your-acr-name>.azurecr.io/rag-azure:latest
docker push <your-acr-name>.azurecr.io/rag-azure:latest

# 2. Create a Container App (one-time)
az containerapp create \
  --name rag-azure-app \
  --resource-group <rg> \
  --environment <env-name> \
  --image <your-acr-name>.azurecr.io/rag-azure:latest \
  --secrets \
      azure-key=<YOUR_KEY> \
  --env-vars \
      AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/ \
      AZURE_OPENAI_KEY=secretref:azure-key \
      AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-small \
      AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4o \
      AZURE_OPENAI_API_VERSION=2024-02-01
```

> **Note:** This script runs interactively (it uses `input()`). For a
> production web service, wrap `rag_azure.py` in a FastAPI endpoint instead.

---

### Deploy to Azure App Service

```bash
# Web App for Containers
az webapp create \
  --name rag-azure-webapp \
  --resource-group <rg> \
  --plan <app-service-plan> \
  --deployment-container-image-name <your-acr-name>.azurecr.io/rag-azure:latest

# Set secrets as Application Settings (encrypted at rest)
az webapp config appsettings set \
  --name rag-azure-webapp \
  --resource-group <rg> \
  --settings \
    AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/" \
    AZURE_OPENAI_KEY="your-key" \
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT="text-embedding-3-small" \
    AZURE_OPENAI_CHAT_DEPLOYMENT="gpt-4o" \
    AZURE_OPENAI_API_VERSION="2024-02-01"
```

---

## License

MIT — use freely, learn openly.
