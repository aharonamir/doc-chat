from enum import Enum
from typing import Optional, List
from dataclasses import dataclass, field

class IngestionStatus(str, Enum):
    IDLE = "idle"
    CRAWLING = "crawling"
    PARSING = "parsing"
    CHUNKING = "chunking"
    EMBEDDING = "embedding"
    INDEXING = "indexing"
    READY = "ready"
    ERROR = "error"

@dataclass
class IngestionState:
    """Tracks the state of the documentation ingestion process."""
    status: IngestionStatus = IngestionStatus.IDLE
    current_step: Optional[str] = None
    message: Optional[str] = None
    total_steps: int = 0
    completed_steps: int = 0
    error: Optional[str] = None
    indexed_count: int = 0
    urls_crawled: List[str] = field(default_factory=list)
    
    def reset(self):
        """Reset the ingestion state to idle."""
        self.status = IngestionStatus.IDLE
        self.current_step = None
        self.message = None
        self.total_steps = 0
        self.completed_steps = 0
        self.error = None
        self.indexed_count = 0
        self.urls_crawled = []
        
    def update_status(self, status: IngestionStatus, message: str = "", 
                     current_step: Optional[str] = None, 
                     completed_steps: int = 0,
                     total_steps: int = 0):
        """Update the ingestion status."""
        self.status = status
        self.message = message
        self.current_step = current_step
        self.completed_steps = completed_steps
        self.total_steps = total_steps
        
    def set_error(self, error_message: str):
        """Set the ingestion state to error."""
        self.status = IngestionStatus.ERROR
        self.error = error_message
        
    def set_ready(self, indexed_count: int, urls_crawled: List[str]):
        """Set the ingestion state to ready."""
        self.status = IngestionStatus.READY
        self.indexed_count = indexed_count
        self.urls_crawled = urls_crawled