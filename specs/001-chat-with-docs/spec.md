# Chat With Docs Web Application

## Overview

Build a local web application that allows a user to input a documentation URL.
The system crawls and scrapes the documentation, builds a retrieval-based knowledge base,
and provides a chat interface for asking natural language questions grounded strictly
in the scraped documentation.

The primary use case is querying SDK or API documentation and receiving explanations
and relevant code snippets sourced from the documentation itself.

---

## Users

- Software developers
- Engineers consuming SDKs, APIs, or frameworks

---

## Functional Requirements

### Documentation Ingestion

- The system must accept a single root documentation URL from the user.
- The system must crawl only pages under the same domain and path prefix.
- The system must fetch HTML content for each discovered page.
- The system must remove navigation, headers, footers, and non-content elements.
- The system must extract:
  - Headings
  - Paragraph text
  - Code blocks

---

### Knowledge Base Construction

- Extracted content must be split into semantically meaningful chunks.
- Each chunk must:
  - Be below a fixed token limit.
  - Retain metadata: source URL and nearest heading.
- Each chunk must be embedded into a vector representation.
- Embeddings must be stored in a local vector database.

---

### Chat and Retrieval

- The system must provide a chat interface for user questions.
- For each question:
  - Relevant chunks must be retrieved using vector similarity.
  - Retrieved chunks must be provided as context to the LLM.
- The LLM must answer **only** using retrieved documentation content.
- If relevant code examples exist, the answer should include code snippets.
- If no relevant documentation is found, the system must say so explicitly.

---

### User Experience

- The UI must indicate ingestion state:
  - Idle
  - Crawling
  - Indexing
  - Ready
  - Error
- Chat must be disabled until ingestion completes successfully.
- Errors (invalid URL, crawl failure) must be surfaced clearly.

---

## Constraints

- Backend language: **Python 3.11**
- Backend framework: **FastAPI**
- Frontend: **Vanilla HTML + JavaScript**
- Vector database: **FAISS (local, in-process)**
- LLM and embeddings must be **pluggable** (local or API-based)
- Application must run **locally only**

---

## Non-Goals

- Authentication or user accounts
- Multi-user support
- Cloud deployment
- Incremental re-indexing
- External search integration

---

## Success Criteria

- Given a valid documentation URL, ingestion completes and at least one chunk is indexed.
- Given a question that matches documentation content, an answer is returned with sources.
- Given a question not covered by documentation, the system responds that the information is not present.
- All answers include at least one source URL.
- Code snippets appear inside fenced code blocks.
