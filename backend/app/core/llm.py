from typing import Protocol, Any, Dict, List
from enum import Enum
from pydantic import BaseModel
from app.core.config import settings


class LLMClient(Protocol):
    """Abstract interface for all chat models."""

    async def chat(
        self,
        messages: List[Dict[str, str]],
        **kwargs: Any,
    ) -> str:
        """
        Send messages to the LLM and return the response as a string.
        
        Args:
            messages: List of message dicts with "role" and "content" keys
            **kwargs: Provider-specific parameters (temperature, max_tokens, etc.)
        
        Returns:
            The assistant's response as a string
        """
        ...


class Provider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OLLAMA = "ollama"


class ModelConfig(BaseModel):
    """Configuration for an LLM model."""
    provider: Provider
    model_name: str
    
    class Config:
        protected_namespaces = ()


class OpenAIClient:
    """OpenAI API client implementation."""
    
    def __init__(self, model_name: str, api_key: str):
        self.model_name = model_name
        self.api_key = api_key
        self._client = None
    
    def _get_client(self):
        """Lazy initialization of OpenAI client."""
        if self._client is None:
            try:
                from openai import AsyncOpenAI
                self._client = AsyncOpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "OpenAI SDK not installed. Install with: pip install openai"
                )
        return self._client
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs: Any,
    ) -> str:
        """Call OpenAI chat completion API."""
        client = self._get_client()
        
        # Convert messages to OpenAI format
        formatted_messages = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in messages
        ]
        
        response = await client.chat.completions.create(
            model=self.model_name,
            messages=formatted_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )
        
        return response.choices[0].message.content


class AnthropicClient:
    """Anthropic Claude API client implementation."""
    
    def __init__(self, model_name: str, api_key: str):
        self.model_name = model_name
        self.api_key = api_key
        self._client = None
    
    def _get_client(self):
        """Lazy initialization of Anthropic client."""
        if self._client is None:
            try:
                from anthropic import AsyncAnthropic
                self._client = AsyncAnthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "Anthropic SDK not installed. Install with: pip install anthropic"
                )
        return self._client
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs: Any,
    ) -> str:
        """Call Anthropic messages API."""
        client = self._get_client()
        
        # Anthropic expects system message separately and user/assistant messages
        system_message = None
        formatted_messages = []
        
        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                # Anthropic uses "user" and "assistant" roles
                formatted_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
        
        response = await client.messages.create(
            model=self.model_name,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_message,
            messages=formatted_messages,
            **kwargs,
        )
        
        # Anthropic returns content as a list, extract text
        if response.content and len(response.content) > 0:
            return response.content[0].text
        return ""


class OllamaClient:
    """Ollama local model client implementation."""
    
    def __init__(self, model_name: str, base_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.base_url = base_url
        self._client = None
    
    def _get_client(self):
        """Lazy initialization of Ollama client."""
        if self._client is None:
            try:
                from openai import AsyncOpenAI
                # Ollama is compatible with OpenAI API format
                self._client = AsyncOpenAI(
                    base_url=self.base_url,
                    api_key="ollama"  # Ollama doesn't require real API key
                )
            except ImportError:
                raise ImportError(
                    "OpenAI SDK not installed. Install with: pip install openai"
                )
        return self._client
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        **kwargs: Any,
    ) -> str:
        """Call Ollama API (OpenAI-compatible)."""
        client = self._get_client()
        
        # Convert messages to OpenAI format
        formatted_messages = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in messages
        ]
        
        response = await client.chat.completions.create(
            model=self.model_name,
            messages=formatted_messages,
            temperature=temperature,
            **kwargs,
        )
        
        return response.choices[0].message.content


def get_llm_client(config: ModelConfig) -> LLMClient:
    """
    Factory function to create an LLM client based on configuration.
    
    Args:
        config: ModelConfig with provider and model_name
    
    Returns:
        An LLMClient instance
    
    Raises:
        ValueError: If provider is not supported
    """
    if config.provider == Provider.OPENAI:
        api_key = settings.OPENAI_API_KEY
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set in environment")
        return OpenAIClient(model_name=config.model_name, api_key=api_key)
    
    elif config.provider == Provider.ANTHROPIC:
        api_key = getattr(settings, "ANTHROPIC_API_KEY", None)
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not set in environment")
        return AnthropicClient(model_name=config.model_name, api_key=api_key)
    
    elif config.provider == Provider.OLLAMA:
        base_url = getattr(settings, "OLLAMA_BASE_URL", "http://localhost:11434")
        return OllamaClient(model_name=config.model_name, base_url=base_url)
    
    else:
        raise ValueError(f"Unsupported provider: {config.provider}")

