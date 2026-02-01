from abc import ABC, abstractmethod
from typing import List, Dict, Any
import logging
import os
import requests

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
    """API-based LLM implementation for OpenAI-compatible APIs."""

    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1", model_name: str = "gpt-3.5-turbo"):
        """
        Initialize the API-based LLM.

        Args:
            api_key (str): API key for the LLM service
            base_url (str): Base URL for the API
            model_name (str): Name of the model to use
        """
        self.api_key = api_key
        self.base_url = base_url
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
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=headers
            )
            response.raise_for_status()

            result = response.json()
            return result['choices'][0]['message']['content'].strip()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling LLM API: {str(e)}")
            return "Sorry, I encountered an error while processing your request."
        except KeyError:
            logger.error(f"Unexpected response format from LLM API: {response.json() if 'response' in locals() else 'No response'}")
            return "Sorry, I received an unexpected response from the language model."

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