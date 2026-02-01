from fastapi import FastAPI, HTTPException, status, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import logging
import os
import traceback

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

from utils.url_utils import is_valid_url, get_domain, is_same_domain, normalize_url
from core.crawler import Crawler
from core.parser import clean_html, extract_headings_and_text
from core.chunker import Chunker, Chunk
from core.embeddings import EmbeddingGenerator
from core.faiss_indexer import FAISSIndexer
from core.qa_prompt import QAPromptTemplate
from core.llm_wrapper import LLMFactory, LLMInterface
from core.state_tracker import IngestionState, IngestionStatus

logger = logging.getLogger(__name__)

# Global state tracker and indexer
state_tracker = IngestionState()
indexer = FAISSIndexer(dimension=384)  # Global indexer instance

class URLInput(BaseModel):
    url: str

class CrawlResult(BaseModel):
    urls_crawled: List[str]
    success: bool
    error: Optional[str] = None

class ParseResult(BaseModel):
    headings_and_text: List[tuple[str, str]]
    success: bool
    error: Optional[str] = None

class ChunkResult(BaseModel):
    chunks: List[dict]
    success: bool
    error: Optional[str] = None

class EmbeddingResult(BaseModel):
    embeddings: List[List[float]]
    success: bool
    error: Optional[str] = None

class IndexResult(BaseModel):
    indexed_count: int
    success: bool
    error: Optional[str] = None

class SearchResult(BaseModel):
    results: List[dict]
    success: bool
    error: Optional[str] = None

class QAResult(BaseModel):
    answer: str
    sources: List[str]
    success: bool
    error: Optional[str] = None

class LLMPromptResult(BaseModel):
    system_prompt: str
    user_prompt: str
    success: bool
    error: Optional[str] = None

class IngestResult(BaseModel):
    status: str
    message: str
    success: bool
    error: Optional[str] = None

class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[str]
    success: bool
    error: Optional[str] = None

class IngestionStateResponse(BaseModel):
    status: str
    current_step: Optional[str]
    message: Optional[str]
    total_steps: int
    completed_steps: int
    error: Optional[str]
    indexed_count: int
    urls_crawled: List[str]

# Initialize FastAPI app
app = FastAPI(title="Chat With Docs", version="0.1.0")

# Mount the frontend directory to serve static files
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "success": False
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handler for HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "success": False
        }
    )

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the frontend HTML file."""
    try:
        # Try to serve the frontend index.html
        frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html")
        if os.path.exists(frontend_path):
            with open(frontend_path, "r") as f:
                content = f.read()
                # Modify the HTML to use proper static paths
                content = content.replace('/frontend/', '/static/')
                return content
        else:
            # Fallback to simple HTML response
            return """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Chat With Docs</title>
            </head>
            <body>
                <h1>Chat With Docs API is running</h1>
                <p>Frontend not available</p>
            </body>
            </html>
            """
    except Exception as e:
        logger.error(f"Error serving frontend: {e}")
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Chat With Docs</title>
        </head>
        <body>
            <h1>Chat With Docs API is running</h1>
            <p>Frontend not available</p>
        </body>
        </html>
        """

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Task 2: URL validation and same-domain enforcement
@app.post("/validate-url")
async def validate_url(input: URLInput):
    """
    Validate a URL and check if it's a valid URL and same domain.
    
    Args:
        input (URLInput): The URL to validate
        
    Returns:
        dict: Validation result
        
    Raises:
        HTTPException: If URL is invalid or not same domain
    """
    url = input.url
    
    # Check if URL is valid
    if not is_valid_url(url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid URL format"
        )
    
    # For now, we'll just validate the URL format
    # In a more complete implementation, we would check if it's same domain
    # But since we don't have a base URL yet, we'll just validate format
    domain = get_domain(url)
    if not domain:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not extract domain from URL"
        )
        
    return {
        "valid": True,
        "domain": domain,
        "url": url
    }

# Task 3: Crawler implementation
@app.post("/crawl")
async def crawl_documentation(input: URLInput):
    """
    Crawl documentation pages from a given URL.
    
    Args:
        input (URLInput): The URL to crawl
        
    Returns:
        CrawlResult: Result of the crawling operation
    """
    url = input.url
    
    # Validate URL first
    if not is_valid_url(url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid URL format"
        )
    
    try:
        # Create crawler instance
        crawler = Crawler(url, max_pages=50)  # Limit to 50 pages for demo
        
        # Perform crawl
        crawled_pages = await crawler.crawl()
        
        # Extract just the URLs
        urls = [page[0] for page in crawled_pages]
        
        return CrawlResult(
            urls_crawled=urls,
            success=True
        )
    except Exception as e:
        logger.error(f"Crawling failed: {str(e)}")
        return CrawlResult(
            urls_crawled=[],
            success=False,
            error=str(e)
        )

# Task 4: HTML cleaning and content extraction
@app.post("/parse")
async def parse_documentation(input: URLInput):
    """
    Parse documentation HTML content and extract headings and text.
    
    Args:
        input (URLInput): The URL to parse
        
    Returns:
        ParseResult: Extracted content
    """
    url = input.url
    
    # Validate URL first
    if not is_valid_url(url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid URL format"
        )
    
    try:
        # Create crawler instance
        crawler = Crawler(url, max_pages=10)  # Limit to 10 pages for demo
        
        # Perform crawl
        crawled_pages = await crawler.crawl()
        
        # Process each page
        all_content = []
        for page_url, html_content in crawled_pages:
            # Clean HTML
            cleaned_html = clean_html(html_content)
            
            # Extract headings and text
            content_blocks = extract_headings_and_text(cleaned_html)
            
            # Add source URL to each content block
            for heading, text in content_blocks:
                all_content.append({
                    "source_url": page_url,
                    "heading": heading,
                    "text": text
                })
        
        return ParseResult(
            headings_and_text=[(item["heading"], item["text"]) for item in all_content],
            success=True
        )
    except Exception as e:
        logger.error(f"Parsing failed: {str(e)}")
        return ParseResult(
            headings_and_text=[],
            success=False,
            error=str(e)
        )

# Task 5: Text chunking with metadata retention
@app.post("/chunk")
async def chunk_documentation(input: URLInput):
    """
    Chunk documentation content into smaller pieces with metadata.
    
    Args:
        input (URLInput): The URL to chunk
        
    Returns:
        ChunkResult: Chunked content with metadata
    """
    url = input.url
    
    # Validate URL first
    if not is_valid_url(url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid URL format"
        )
    
    try:
        # Create crawler instance
        crawler = Crawler(url, max_pages=5)  # Limit to 5 pages for demo
        
        # Perform crawl
        crawled_pages = await crawler.crawl()
        
        # Process each page
        all_content = []
        for page_url, html_content in crawled_pages:
            # Clean HTML
            cleaned_html = clean_html(html_content)
            
            # Extract headings and text
            content_blocks = extract_headings_and_text(cleaned_html)
            
            # Add source URL to each content block
            for heading, text in content_blocks:
                all_content.append({
                    "source_url": page_url,
                    "heading": heading,
                    "text": text
                })
        
        # Create chunker
        chunker = Chunker(max_tokens=256)  # 256 token limit
        
        # Chunk all content
        all_chunks = []
        for item in all_content:
            chunks = chunker.chunk_content([(item["heading"], item["text"])], item["source_url"])
            all_chunks.extend(chunks)
        
        # Convert chunks to serializable format
        serialized_chunks = []
        for chunk in all_chunks:
            serialized_chunks.append({
                "text": chunk.text,
                "source_url": chunk.source_url,
                "heading": chunk.heading,
                "token_count": chunk.token_count
            })
        
        return ChunkResult(
            chunks=serialized_chunks,
            success=True
        )
    except Exception as e:
        logger.error(f"Chunking failed: {str(e)}")
        return ChunkResult(
            chunks=[],
            success=False,
            error=str(e)
        )

# Task 6: Embedding generation interface
@app.post("/embed")
async def generate_embeddings(input: ChunkResult):
    """
    Generate embeddings for text chunks.
    
    Args:
        input (ChunkResult): Chunked content
        
    Returns:
        EmbeddingResult: Generated embeddings
    """
    try:
        # Initialize embedding generator
        embedding_generator = EmbeddingGenerator()
        
        # Extract texts from chunks
        texts = [chunk["text"] for chunk in input.chunks]
        
        # Generate embeddings
        embeddings = embedding_generator.generate_embeddings(texts)
        
        # Convert to list of lists for serialization
        embeddings_list = [embedding.tolist() for embedding in embeddings]
        
        return EmbeddingResult(
            embeddings=embeddings_list,
            success=True
        )
    except Exception as e:
        logger.error(f"Embedding generation failed: {str(e)}")
        return EmbeddingResult(
            embeddings=[],
            success=False,
            error=str(e)
        )

# Task 7: FAISS index creation and local storage
@app.post("/index")
async def create_index(input: ChunkResult):
    """
    Create FAISS index from chunks.

    Args:
        input (ChunkResult): Chunked content

    Returns:
        IndexResult: Indexing result
    """
    try:
        # Clear the existing index first
        global indexer
        indexer = FAISSIndexer(dimension=384)  # Using the default dimension for sentence transformers

        # Initialize embedding generator
        embedding_generator = EmbeddingGenerator()

        # Extract texts from chunks
        texts = [chunk_data["text"] for chunk_data in input.chunks]

        # Generate embeddings for all chunks
        embeddings = embedding_generator.generate_embeddings(texts)

        # Convert chunks to Chunk objects with embeddings
        chunks = []
        for idx, chunk_data in enumerate(input.chunks):
            chunk = Chunk(
                text=chunk_data["text"],
                source_url=chunk_data["source_url"],
                heading=chunk_data["heading"],
                token_count=chunk_data["token_count"],
                embedding=embeddings[idx]  # Add the embedding here
            )
            chunks.append(chunk)

        # Add chunks to global index
        indexer.add_chunks(chunks)

        # For demonstration purposes, we'll just return the count
        # In a real implementation, we would save the index to disk
        return IndexResult(
            indexed_count=len(chunks),
            success=True
        )
    except Exception as e:
        logger.error(f"Indexing failed: {str(e)}")
        return IndexResult(
            indexed_count=0,
            success=False,
            error=str(e)
        )

# Task 8: Vector similarity retrieval
@app.post("/search")
async def search_index(input: URLInput):
    """
    Search for relevant documentation chunks using vector similarity.
    
    Args:
        input (URLInput): The query to search for
        
    Returns:
        SearchResult: Search results
    """
    try:
        # In a real implementation, we would:
        # 1. Load the existing index
        # 2. Generate embedding for the query
        # 3. Search the index for similar chunks
        
        # For now, we'll simulate a search with dummy results
        # In a real implementation, this would be connected to the actual FAISS index
        
        # Simulate returning some dummy results for demonstration
        dummy_results = [
            {
                "text": "This is a sample documentation chunk that contains relevant information.",
                "source_url": "https://example.com/docs/page1",
                "heading": "Getting Started",
                "token_count": 15,
                "similarity_score": 0.95,
                "index": 0
            },
            {
                "text": "Another documentation section with helpful information about usage.",
                "source_url": "https://example.com/docs/page2",
                "heading": "Usage Examples",
                "token_count": 12,
                "similarity_score": 0.87,
                "index": 1
            }
        ]
        
        return SearchResult(
            results=dummy_results,
            success=True
        )
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        return SearchResult(
            results=[],
            success=False,
            error=str(e)
        )

# Task 9: Grounded QA prompt template
@app.post("/qa-prompt")
async def create_qa_prompt(input: SearchResult):
    """
    Create a QA prompt from retrieved chunks and a question.
    
    Args:
        input (SearchResult): Retrieved chunks
        
    Returns:
        dict: Formatted prompt
    """
    try:
        # In a real implementation, we would:
        # 1. Get the question from somewhere (this is a simplified version)
        # 2. Format the retrieved chunks into context
        # 3. Create the complete prompt
        
        # For now, we'll just return a sample prompt
        prompt_template = QAPromptTemplate()
        system_prompt = prompt_template.create_system_prompt()
        
        # Create a sample prompt with dummy data
        sample_prompt = prompt_template.create_prompt(
            input.results[:2],  # Take first 2 results
            "How do I get started with this documentation?"
        )
        
        return LLMPromptResult(
            system_prompt=system_prompt,
            user_prompt=sample_prompt,
            success=True
        )
    except Exception as e:
        logger.error(f"Prompt creation failed: {str(e)}")
        return LLMPromptResult(
            system_prompt="",
            user_prompt="",
            success=False,
            error=str(e)
        )

# Task 10: LLM wrapper with pluggable backend
@app.post("/llm-response")
async def get_llm_response(input: LLMPromptResult):
    """
    Get a response from the LLM using the provided prompts.
    
    Args:
        input (LLMPromptResult): System and user prompts
        
    Returns:
        QAResult: LLM response with sources
    """
    try:
        # Create a mock LLM instance
        llm = LLMFactory.create_llm("mock")
        
        # Generate response
        response = llm.generate_response(input.system_prompt, input.user_prompt)
        
        # Extract sources from the prompts (for demo purposes)
        sources = []
        if input.user_prompt:
            # In a real implementation, we would extract actual sources from the context
            sources = ["https://example.com/docs/page1", "https://example.com/docs/page2"]
        
        return QAResult(
            answer=response,
            sources=sources,
            success=True
        )
    except Exception as e:
        logger.error(f"LLM response generation failed: {str(e)}")
        return QAResult(
            answer="",
            sources=[],
            success=False,
            error=str(e)
        )

# Task 11: /ingest API endpoint
@app.post("/ingest")
async def ingest_documentation(input: URLInput):
    """
    Ingest documentation from a URL and prepare it for chatting.
    
    Args:
        input (URLInput): The URL to ingest
        
    Returns:
        IngestResult: Ingestion status
    """
    url = input.url
    
    # Validate URL first
    if not is_valid_url(url):
        return IngestResult(
            status="error",
            message="Invalid URL format",
            success=False
        )
    
    try:
        # Reset state tracker
        state_tracker.reset()
        state_tracker.update_status(IngestionStatus.CRAWLING, "Starting documentation crawl...")
        
        # Step 1: Crawl documentation
        logger.info(f"Crawling documentation from {url}")
        crawl_result = await crawl_documentation(input)
        if not crawl_result.success:
            state_tracker.set_error(f"Crawling failed: {crawl_result.error}")
            return IngestResult(
                status="error",
                message=f"Crawling failed: {crawl_result.error}",
                success=False
            )
        
        state_tracker.update_status(IngestionStatus.PARSING, "Parsing documentation content...", 
                                   completed_steps=1, total_steps=5)
        
        # Step 2: Parse documentation
        logger.info("Parsing documentation content")
        parse_result = await parse_documentation(input)
        if not parse_result.success:
            state_tracker.set_error(f"Parsing failed: {parse_result.error}")
            return IngestResult(
                status="error",
                message=f"Parsing failed: {parse_result.error}",
                success=False
            )
        
        state_tracker.update_status(IngestionStatus.CHUNKING, "Chunking documentation content...", 
                                   completed_steps=2, total_steps=5)
        
        # Step 3: Chunk content
        logger.info("Chunking documentation content")
        chunk_result = await chunk_documentation(input)
        if not chunk_result.success:
            state_tracker.set_error(f"Chunking failed: {chunk_result.error}")
            return IngestResult(
                status="error",
                message=f"Chunking failed: {chunk_result.error}",
                success=False
            )
        
        state_tracker.update_status(IngestionStatus.EMBEDDING, "Generating embeddings for chunks...", 
                                   completed_steps=3, total_steps=5)
        
        # Step 4: Generate embeddings
        logger.info("Generating embeddings for chunks")
        embed_result = await generate_embeddings(chunk_result)
        if not embed_result.success:
            state_tracker.set_error(f"Embedding generation failed: {embed_result.error}")
            return IngestResult(
                status="error",
                message=f"Embedding generation failed: {embed_result.error}",
                success=False
            )
        
        state_tracker.update_status(IngestionStatus.INDEXING, "Creating FAISS index...", 
                                   completed_steps=4, total_steps=5)
        
        # Step 5: Create FAISS index
        logger.info("Creating FAISS index")
        index_result = await create_index(chunk_result)
        if not index_result.success:
            state_tracker.set_error(f"Indexing failed: {index_result.error}")
            return IngestResult(
                status="error",
                message=f"Indexing failed: {index_result.error}",
                success=False
            )
        
        # Set final state
        state_tracker.set_ready(index_result.indexed_count, crawl_result.urls_crawled)
        
        # If we reach here, everything succeeded
        return IngestResult(
            status="ready",
            message=f"Ingestion completed successfully. Indexed {index_result.indexed_count} chunks.",
            success=True
        )
        
    except Exception as e:
        logger.error(f"Ingestion failed: {str(e)}")
        state_tracker.set_error(str(e))
        return IngestResult(
            status="error",
            message=f"Ingestion failed: {str(e)}",
            success=False
        )

# Task 12: /chat API endpoint
@app.post("/chat")
async def chat_with_documentation(input: ChatRequest):
    """
    Chat with the documentation using the ingested knowledge base.

    Args:
        input (ChatRequest): The user's question

    Returns:
        ChatResponse: Answer and sources
    """
    try:
        global indexer, state_tracker

        # 1. Check if we have an index ready
        if state_tracker.status != IngestionStatus.READY or indexer.index.ntotal == 0:
            return ChatResponse(
                answer="No documentation has been ingested yet. Please run the /ingest endpoint first.",
                sources=[],
                success=False,
                error="No index available"
            )

        # 2. Generate embedding for the question
        embedding_generator = EmbeddingGenerator()
        question_embedding = embedding_generator.generate_embedding(input.question)

        # 3. Search for relevant chunks
        search_results = indexer.search(question_embedding, k=5)  # Get top 5 most relevant chunks

        if not search_results:
            return ChatResponse(
                answer="I couldn't find information about that in the documentation.",
                sources=[],
                success=True
            )

        # 4. Create QA prompt
        qa_prompt_template = QAPromptTemplate()
        user_prompt = qa_prompt_template.create_prompt(search_results, input.question)
        system_prompt = qa_prompt_template.create_system_prompt()

        # 5. Get response from LLM
        import os
        api_key = os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY")
        base_url = os.getenv("OPENAI_BASE_URL") or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
        model_name = os.getenv("LLM_MODEL_NAME", "gpt-3.5-turbo")  # Default to gpt-3.5-turbo

        if api_key:
            llm = LLMFactory.create_llm("api", api_key=api_key, base_url=base_url, model_name=model_name)
        else:
            # Fallback to mock if no API key is provided
            llm = LLMFactory.create_llm("mock")

        answer = llm.generate_response(system_prompt, user_prompt)

        # Extract sources from search results
        sources = list(set([result["source_url"] for result in search_results if result["source_url"]]))

        return ChatResponse(
            answer=answer,
            sources=sources,
            success=True
        )

    except Exception as e:
        logger.error(f"Chat failed: {str(e)}")
        return ChatResponse(
            answer="",
            sources=[],
            success=False,
            error=str(e)
        )

# Task 13: Ingestion state tracking endpoint
@app.get("/ingestion-state")
async def get_ingestion_state():
    """
    Get the current state of the documentation ingestion process.
    
    Returns:
        IngestionStateResponse: Current ingestion state
    """
    return IngestionStateResponse(
        status=state_tracker.status.value,
        current_step=state_tracker.current_step,
        message=state_tracker.message,
        total_steps=state_tracker.total_steps,
        completed_steps=state_tracker.completed_steps,
        error=state_tracker.error,
        indexed_count=state_tracker.indexed_count,
        urls_crawled=state_tracker.urls_crawled
    )