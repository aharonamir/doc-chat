"""
Test script to verify the chat functionality
"""
import os
from core.embeddings import EmbeddingGenerator
from core.faiss_indexer import FAISSIndexer
from core.qa_prompt import QAPromptTemplate
from core.llm_wrapper import LLMFactory
from core.chunker import Chunk


def test_chat_functionality():
    print("Testing chat functionality...")
    
    # Test 1: Embedding generation
    print("\n1. Testing embedding generation...")
    embedding_gen = EmbeddingGenerator()
    question = "How do I get started with this documentation?"
    question_embedding = embedding_gen.generate_embedding(question)
    print(f"Generated embedding for question: '{question}'")
    print(f"Embedding shape: {question_embedding.shape}")
    
    # Test 2: FAISS indexing and search
    print("\n2. Testing FAISS indexing and search...")
    indexer = FAISSIndexer(dimension=384)
    
    # Create some sample chunks
    sample_chunks = [
        Chunk(
            text="To get started with this documentation, first install the required packages using pip install.",
            source_url="https://example.com/docs/installation",
            heading="Installation Guide",
            token_count=20,
            embedding=embedding_gen.generate_embedding("To get started with this documentation, first install the required packages using pip install.")
        ),
        Chunk(
            text="After installation, you can run the application using the command python main.py.",
            source_url="https://example.com/docs/usage",
            heading="Usage Instructions",
            token_count=18,
            embedding=embedding_gen.generate_embedding("After installation, you can run the application using the command python main.py.")
        )
    ]
    
    # Add chunks to index
    indexer.add_chunks(sample_chunks)
    print(f"Added {len(sample_chunks)} chunks to index")
    
    # Search for relevant chunks
    search_results = indexer.search(question_embedding, k=5)
    print(f"Found {len(search_results)} relevant chunks for the question")
    
    # Test 3: QA prompt generation
    print("\n3. Testing QA prompt generation...")
    qa_template = QAPromptTemplate()
    user_prompt = qa_template.create_prompt(search_results, question)
    system_prompt = qa_template.create_system_prompt()
    print(f"Generated system prompt: {system_prompt[:100]}...")
    print(f"Generated user prompt: {user_prompt[:100]}...")
    
    # Test 4: LLM response (using mock since we don't have API key in test)
    print("\n4. Testing LLM response...")
    llm = LLMFactory.create_llm("mock")
    answer = llm.generate_response(system_prompt, user_prompt)
    print(f"LLM Response: {answer}")
    
    print("\nAll tests completed successfully!")


if __name__ == "__main__":
    test_chat_functionality()