# ERP RAG Assistant (Local)

A fully local Retrieval-Augmented Generation (RAG) assistant built in Python to query ERP documentation without sending data to external services.

The project focuses on **practical, offline RAG pipelines** using local LLMs and embeddings, with an emphasis on clarity, reliability, and real-world usage rather than experimental complexity.

---

## Overview

This assistant allows users to ask natural language questions about ERP guides (Transport & Logistics) and receive contextual answers grounded in internal documentation.

All components run **locally**:
- Document ingestion
- Text chunking
- Semantic retrieval
- LLM-based answer generation

---

## Architecture

erp-rag-assistant/
│
├─ main.py # Application entry point
├─ rag/
│ ├─ loader.py # PDF loading & text extraction
│ ├─ chunker.py # Text chunking
│ ├─ embeddings.py # Local embeddings (LLaMA via Ollama)
│ ├─ retriever.py # Semantic retrieval
│ ├─ response_generator.py# LLM-based answer generation
│ └─ utils.py # Shared utilities
├─ tools/ # Supporting scripts
├─ requirements.txt
└─ README.md

yaml
Copy code

---

## Key Features

- **Fully local RAG** – no cloud APIs, no data leakage
- **Local embeddings** generated with a LLaMA-based model via Ollama
- **Semantic retrieval** over ERP documentation
- **Local LLM inference** for answer generation
- Designed to explore real tradeoffs in relevance, latency, and simplicity

---

## Installation

### 1. Requirements
- Python 3.9+
- Ollama installed locally

### 2. Install dependencies
```bash
pip install -r requirements.txt