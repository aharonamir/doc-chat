# Chat With Docs

A local web application that allows users to input a documentation URL, automatically ingests the documentation, builds a retrieval-based knowledge base, and provides a chat interface for asking natural language questions grounded strictly in the scraped documentation.

## Features

- **Documentation Ingestion**: Crawl and scrape documentation from a single root URL
- **Content Processing**: Remove navigation elements and extract headings, paragraphs, and code blocks
- **Knowledge Base**: Split content into semantic chunks and store in a local FAISS vector database
- **Chat Interface**: Ask natural language questions and receive answers grounded in documentation
- **Real-time Status**: Monitor ingestion progress with detailed status updates
- **Pluggable Architecture**: Support for different LLM and embedding backends

## Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Browser   │    │   Backend   │    │   Storage   │
│             │    │             │    │             │
│  Frontend   │───▶│  FastAPI    │───▶│  FAISS      │
│             │    │             │    │  (Vectors)  │
└─────────────┘    └─────────────┘    └─────────────┘
                         │
                         ▼
                   ┌─────────────┐
                   │  Embeddings │
                   │  (Sentence) │
                   └─────────────┘
                         │
                         ▼
                   ┌─────────────┐
                   │    LLM      │
                   │  (OpenAI)   │
                   └─────────────┘
```

## Prerequisites

- Python 3.11+
- pip (Python package manager)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd doc-chat
```

2. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
(if in uv: uv pip install -r requirements.txt)
```

## Running the Application

1. Start the backend server:
```bash
cd backend
uvicorn main:app --reload
```

2. Open the frontend in your browser:
Navigate to `http://localhost:8000` (the frontend is served by the backend)

## Usage

1. Enter a documentation URL in the input field
2. Click "Ingest Documentation" to start the ingestion process
3. Monitor the status indicators during processing
4. Once ready, ask questions in the chat interface
5. Receive answers grounded in the documentation with source references

## API Endpoints

- `GET /` - Health check
- `POST /validate-url` - Validate a documentation URL
- `POST /crawl` - Crawl documentation pages
- `POST /parse` - Parse HTML content
- `POST /chunk` - Chunk content into semantic units
- `POST /embed` - Generate embeddings for chunks
- `POST /index` - Create FAISS index
- `POST /search` - Search for relevant documentation
- `POST /qa-prompt` - Create QA prompt from context
- `POST /llm-response` - Get response from LLM
- `POST /ingest` - Full documentation ingestion pipeline
- `POST /chat` - Chat with documentation
- `GET /ingestion-state` - Get current ingestion status

## Project Structure

```
.
├── backend/
│   ├── main.py              # Main FastAPI application
│   ├── requirements.txt     # Dependencies
│   ├── pyproject.toml       # Project configuration
│   ├── api/                 # API route handlers
│   ├── core/                # Core business logic
│   │   ├── crawler.py       # Documentation crawler
│   │   ├── parser.py        # HTML parsing and content extraction
│   │   ├── chunker.py       # Text chunking with metadata
│   │   ├── embeddings.py    # Embedding generation
│   │   ├── faiss_indexer.py # FAISS vector database
│   │   ├── qa_prompt.py     # QA prompt construction
│   │   ├── llm_wrapper.py   # LLM interface
│   │   └── state_tracker.py # Ingestion state management
│   └── utils/               # Utility functions
│       └── url_utils.py     # URL validation and manipulation
├── frontend/
│   └── index.html           # Simple HTML+JS frontend
└── specs/
    └── 001-chat-with-docs/  # Specification files
```

## Configuration

The application uses default settings for:
- Maximum pages to crawl: 50
- Maximum tokens per chunk: 256
- FAISS index dimension: 384 (from sentence transformers)
- Embedding model: "all-MiniLM-L6-v2"

## Limitations

- Currently supports only same-domain crawling
- Uses local FAISS vector database (no persistence between sessions)
- Mock LLM responses in current implementation (real LLM integration coming soon)

## License

MIT License

## Contributing

Contributions are welcome! Please submit a pull request with your changes.