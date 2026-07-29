# ─────────────────────────────────────────────────────────────────────────────
# Stage 1 — Builder
# Installs Python dependencies in an isolated layer so the final image
# only carries compiled wheels, not build tools (gcc, pip cache, etc.)
# ─────────────────────────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

# Install build tools needed by some wheels (numpy, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy only the dependency manifest first — leverages Docker layer cache.
# Dependencies are re-installed only when requirements.txt changes.
COPY requirements.txt .

# Install into a prefix directory we'll copy into the final stage
RUN pip install --upgrade pip \
 && pip install --prefix=/install --no-cache-dir -r requirements.txt


# ─────────────────────────────────────────────────────────────────────────────
# Stage 2 — Runtime image
# Lean image: no build tools, no pip cache, no source build artifacts.
# ─────────────────────────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

# Metadata labels (show up in Azure Container Registry / Docker Hub)
LABEL org.opencontainers.image.title="RAG Azure Q&A System" \
      org.opencontainers.image.description="Retrieval-Augmented Generation with Azure OpenAI" \
      org.opencontainers.image.authors="Vikas Vashistha" \
      org.opencontainers.image.source="https://github.com/YOUR_USERNAME/rag-azure-openai"

# ── Security: run as a non-root user ─────────────────────────────────────────
# Azure Container Apps and App Service both support non-root containers.
RUN groupadd --gid 1001 raguser \
 && useradd  --uid 1001 --gid raguser --shell /bin/bash --create-home raguser

WORKDIR /app

# Copy installed Python packages from the builder stage
COPY --from=builder /install /usr/local

# Copy application source
COPY rag_azure.py .

# Create a directory for uploaded PDFs and the query log.
# We use a named volume for persistence (see docker-compose.yml).
RUN mkdir -p /app/data /app/logs \
 && chown -R raguser:raguser /app

# Switch to non-root user
USER raguser

# ── Environment ───────────────────────────────────────────────────────────────
# Azure OpenAI credentials are injected at runtime via environment variables
# (Azure Container Apps "Secrets" / App Service "Application Settings").
# Never bake real secrets into the image.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# ── Default command ───────────────────────────────────────────────────────────
# Runs the RAG system in system-separated mode against a PDF mounted at
# /app/data/document.pdf.
#
# Override at runtime:
#   docker run ... rag-azure python rag_azure.py /app/data/other.pdf --mode few-shot
#
CMD ["python", "rag_azure.py", "/app/data/document.pdf", "--mode", "system-separated"]
