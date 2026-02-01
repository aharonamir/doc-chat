from abc import ABC, abstractmethod
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class LLMInterface(ABC):
    """Abstract base class for LLM interfaces."""
    
    @abstractmethod
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            system_prompt (str): System prompt for the LLM
            user_prompt (str): User prompt for the LLM
            
        Returns:
            str: Generated response
        """
        pass

class MockLLM(LLMInterface):
    """Mock LLM for testing purposes."""
    
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate a mock response.
        
        Args:
            system_prompt (str): System prompt for the LLM
            user_prompt (str): User prompt for the LLM
            
        Returns:
            str: Mock response
        """
        # In a real implementation, this would call an actual LLM API
        # For now, we'll return a mock response
        return "This is a mock response from the LLM based on the provided context."

class LocalLLM(LLMInterface):
    """Local LLM implementation (placeholder for actual implementation)."""
    
    def __init__(self, model_name: str = "gpt2"):
        """
        Initialize the local LLM.
        
        Args:
            model_name (str): Name of the local model to use
        """
        self.model_name = model_name
        
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate a response from the local LLM.
        
        Args:
            system_prompt (str): System prompt for the LLM
            user_prompt (str): User prompt for the LLM
            
        Returns:
            str: Generated response
        """
        # In a real implementation, this would call a local LLM
        # For now, we'll return a mock response
        return f"This is a response from the local {self.model_name} model."

class APIBasedLLM(LLMInterface):
    """API-based LLM implementation (placeholder for actual implementation)."""
    
    def __init__(self, api_key: str, model_name: str = "gpt-3.5-turbo"):
        """
        Initialize the API-based LLM.
        
        Args:
            api_key (str): API key for the LLM service
            model_name (str): Name of the model to use
        """
        self.api_key = api_key
        self.model_name = model_name
        
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate a response from the API-based LLM.
        
        Args:
            system_prompt (str): System prompt for the LLM
            user_prompt (str): User prompt for the LLM
            
        Returns:
            str: Generated response
        """
        # In a real implementation, this would call an external LLM API
        # For now, we'll return a mock response
        return f"This is a response from the API-based {self.model_name} model using API key."

class LLMFactory:
    """Factory class for creating LLM instances."""
    
    @staticmethod
    def create_llm(llm_type: str, **kwargs) -> LLMInterface:
        """
        Create an LLM instance based on the specified type.
        
        Args:
            llm_type (str): Type of LLM to create ('mock', 'local', 'api')
            **kwargs: Additional arguments for the LLM
            
        Returns:
            LLMInterface: LLM instance
            
        Raises:
            ValueError: If an unsupported LLM type is specified
        """
        if llm_type == "mock":
            return MockLLM()
        elif llm_type == "local":
            return LocalLLM(**kwargs)
        elif llm_type == "api":
            return APIBasedLLM(**kwargs)
        else:
            raise ValueError(f"Unsupported LLM type: {llm_type}")