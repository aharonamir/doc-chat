import faiss
import numpy as np
from typing import List, Dict, Any
from dataclasses import dataclass
from core.chunker import Chunk

@dataclass
class IndexedChunk:
    """Represents a chunk that has been indexed with its metadata."""
    text: str
    source_url: str
    heading: str
    token_count: int
    embedding: np.ndarray
    index: int

class FAISSIndexer:
    def __init__(self, dimension: int = 384):
        """
        Initialize the FAISS indexer.
        
        Args:
            dimension (int): Dimension of the embedding vectors
        """
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        self.chunks: List[IndexedChunk] = []
        
    def add_chunks(self, chunks: List[Chunk]) -> None:
        """
        Add chunks to the FAISS index.
        
        Args:
            chunks (List[Chunk]): List of chunks to add
        """
        # Prepare embeddings and metadata
        embeddings = []
        for chunk in chunks:
            # Convert embedding to numpy array if needed
            if isinstance(chunk.embedding, list):
                embedding_array = np.array(chunk.embedding, dtype=np.float32)
            else:
                embedding_array = chunk.embedding.astype(np.float32)
            embeddings.append(embedding_array)
            
        # Stack embeddings into a matrix
        embeddings_matrix = np.vstack(embeddings)
        
        # Add to FAISS index
        self.index.add(embeddings_matrix)
        
        # Store chunks with their indices
        for i, chunk in enumerate(chunks):
            indexed_chunk = IndexedChunk(
                text=chunk.text,
                source_url=chunk.source_url,
                heading=chunk.heading,
                token_count=chunk.token_count,
                embedding=embeddings[i],
                index=len(self.chunks) + i
            )
            self.chunks.append(indexed_chunk)
            
    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar chunks in the index.
        
        Args:
            query_embedding (np.ndarray): Query embedding vector
            k (int): Number of results to return
            
        Returns:
            List[Dict[str, Any]]: List of matching chunks with scores
        """
        # Normalize query vector for cosine similarity
        query_vector = query_embedding.reshape(1, -1)
        query_vector = query_vector / np.linalg.norm(query_vector)
        
        # Search in FAISS
        distances, indices = self.index.search(query_vector, k)
        
        # Return results with metadata
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if idx >= 0 and idx < len(self.chunks):
                chunk = self.chunks[idx]
                results.append({
                    "text": chunk.text,
                    "source_url": chunk.source_url,
                    "heading": chunk.heading,
                    "token_count": chunk.token_count,
                    "similarity_score": float(distance),
                    "index": int(idx)
                })
                
        return results
        
    def save_index(self, index_path: str, chunks_path: str) -> None:
        """
        Save the FAISS index and chunks to disk.
        
        Args:
            index_path (str): Path to save FAISS index
            chunks_path (str): Path to save chunks
        """
        # Save FAISS index
        faiss.write_index(self.index, index_path)
        
        # Save chunks
        import pickle
        with open(chunks_path, 'wb') as f:
            pickle.dump(self.chunks, f)
            
    def load_index(self, index_path: str, chunks_path: str) -> None:
        """
        Load the FAISS index and chunks from disk.
        
        Args:
            index_path (str): Path to load FAISS index from
            chunks_path (str): Path to load chunks from
        """
        # Load FAISS index
        self.index = faiss.read_index(index_path)
        
        # Load chunks
        import pickle
        with open(chunks_path, 'rb') as f:
            self.chunks = pickle.load(f)