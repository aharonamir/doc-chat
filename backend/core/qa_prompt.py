from typing import List, Dict, Any

class QAPromptTemplate:
    """
    Template for constructing QA prompts with retrieved context.
    """
    
    # System prompt that guides the LLM to only use retrieved information
    SYSTEM_PROMPT = (
        "You are an expert documentation assistant. "
        "Answer the user's question based ONLY on the provided documentation context. "
        "If the information is not present in the documentation, respond with: "
        "'I couldn't find information about that in the documentation.' "
        "Always include at least one source URL in your answer."
    )
    
    # Prompt template for the user question
    USER_PROMPT_TEMPLATE = (
        "Documentation context:\n"
        "{context}\n\n"
        "Question: {question}\n\n"
        "Answer:"
    )
    
    @classmethod
    def format_context(cls, retrieved_chunks: List[Dict[str, Any]]) -> str:
        """
        Format retrieved chunks into a readable context string.
        
        Args:
            retrieved_chunks (List[Dict[str, Any]]): Retrieved documentation chunks
            
        Returns:
            str: Formatted context string
        """
        formatted_context = []
        
        for i, chunk in enumerate(retrieved_chunks):
            # Add chunk header with source info
            header = f"Document {i+1}:"
            if chunk.get('heading'):
                header += f" Section: {chunk['heading']}"
            if chunk.get('source_url'):
                header += f" (Source: {chunk['source_url']})"
            
            formatted_context.append(header)
            
            # Add the content
            if chunk.get('text'):
                formatted_context.append(chunk['text'])
            
            # Add a separator
            formatted_context.append("")
            
        return "\n".join(formatted_context)
    
    @classmethod
    def create_prompt(cls, retrieved_chunks: List[Dict[str, Any]], question: str) -> str:
        """
        Create a complete prompt for the LLM.
        
        Args:
            retrieved_chunks (List[Dict[str, Any]]): Retrieved documentation chunks
            question (str): The user's question
            
        Returns:
            str: Complete prompt string
        """
        context = cls.format_context(retrieved_chunks)
        return cls.USER_PROMPT_TEMPLATE.format(context=context, question=question)
    
    @classmethod
    def create_system_prompt(cls) -> str:
        """
        Get the system prompt for guiding the LLM behavior.
        
        Returns:
            str: System prompt
        """
        return cls.SYSTEM_PROMPT