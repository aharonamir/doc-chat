# Technical Plan — Chat With Docs

## Architecture Overview

The application consists of a FastAPI backend and a simple static frontend.

---

## Backend Components

### Crawler
- Validates root URL
- Discovers internal links
- Fetches HTML pages with timeout and retry

### Parser
- Cleans HTML
- Removes non-content elements
- Extracts text, headings, and code blocks

### Chunker
- Splits text into chunks under a fixed token limit
- Associates metadata with each chunk

### Indexer
- Generates embeddings for chunks
- Stores vectors and metadata in FAISS

### Retriever
- Performs similarity search over FAISS index

### QA Engine
- Constructs prompts with retrieved chunks
- Calls LLM
- Enforces grounded answers

---

## API Endpoints

- `POST /ingest`
  - Input: documentation URL
  - Output: ingestion status

- `POST /chat`
  - Input: user question
  - Output: answer + sources

---

## Frontend

- Single HTML page
- URL input field
- Ingestion status indicator
- Chat window

---

## State Management

- In-memory ingestion state
- Single active knowledge base at a time

---

## Error Handling

- Invalid URL
- Crawl failure
- Empty index
- LLM failure
