# LLM Multi-Model Abstraction Layer

This document describes the multi-model abstraction layer that allows switching between different LLM providers (OpenAI, Anthropic, Ollama) without changing business logic.

## Architecture

### Core Components

1. **`app/core/llm.py`** - LLM abstraction layer
   - `LLMClient` Protocol - Abstract interface for all LLM clients
   - `Provider` Enum - Supported providers (OPENAI, ANTHROPIC, OLLAMA)
   - `ModelConfig` - Configuration model for provider + model name
   - Concrete implementations:
     - `OpenAIClient` - OpenAI API client
     - `AnthropicClient` - Anthropic Claude API client
     - `OllamaClient` - Ollama local model client
   - `get_llm_client()` - Factory function to create clients

2. **Workspace Model** - Stores LLM configuration per workspace
   - `llm_provider` - Provider enum value (default: "openai")
   - `llm_model_name` - Model name (default: "gpt-4o-mini")

3. **Service Layer** - Uses abstraction instead of direct provider calls
   - `services/rag.py` - RAG chat uses workspace's LLM config
   - `services/analysis_runner.py` - Feature analysis uses workspace's LLM config

## Usage

### Setting LLM for a Workspace

**On Creation:**
```python
POST /api/v1/workspaces
{
  "name": "My Workspace",
  "llm_provider": "anthropic",
  "llm_model_name": "claude-3-opus-20240229"
}
```

**Update Later:**
```python
PATCH /api/v1/workspaces/{workspace_id}
{
  "llm_provider": "ollama",
  "llm_model_name": "llama2"
}
```

### Using in Services

```python
from app.core.llm import get_llm_client, ModelConfig, Provider

# Load workspace
workspace = await get_workspace(workspace_id)

# Build config
model_config = ModelConfig(
    provider=Provider(workspace.llm_provider),
    model_name=workspace.llm_model_name
)

# Get client (automatically handles provider-specific setup)
llm = get_llm_client(model_config)

# Use abstraction - no provider-specific code needed
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"}
]
response = await llm.chat(messages, temperature=0.7, max_tokens=2000)
```

## Environment Variables

Add to `.env`:

```bash
# OpenAI
OPENAI_API_KEY=sk-...

# Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Ollama (optional, defaults to localhost:11434)
OLLAMA_BASE_URL=http://localhost:11434
```

## Provider-Specific Notes

### OpenAI
- Requires `openai` package: `pip install openai`
- Models: `gpt-4o-mini`, `gpt-4o`, `gpt-4-turbo`, etc.

### Anthropic
- Requires `anthropic` package: `pip install anthropic`
- Models: `claude-3-opus-20240229`, `claude-3-sonnet-20240229`, `claude-3-haiku-20240307`
- System messages are handled separately

### Ollama
- Requires `openai` package (Ollama is OpenAI-compatible)
- Models: Any model installed in Ollama (e.g., `llama2`, `mistral`, `codellama`)
- Default base URL: `http://localhost:11434`

## Integration with LangChain

When integrating LangChain, you can:

1. **Wrap the LLMClient** in a LangChain Runnable:
```python
from langchain_core.runnables import RunnableLambda

class LLMClientRunnable:
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    async def invoke(self, input_data):
        messages = input_data.get("messages", [])
        return await self.llm_client.chat(messages)
```

2. **Use LangChain's ChatModel wrappers** and pass provider config:
```python
# This is optional - the abstraction works without LangChain
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

# But if you want LangChain features, you can still use the abstraction
# by getting the config and creating LangChain models
```

## Benefits

1. **Provider Agnostic** - Business logic doesn't care about provider
2. **Easy Switching** - Change provider/model per workspace via API
3. **Consistent Interface** - All providers use the same `chat()` method
4. **Future Proof** - Easy to add new providers (e.g., Google, Cohere)
5. **Testing** - Can mock `LLMClient` for unit tests

## Adding New Providers

To add a new provider:

1. Add to `Provider` enum in `app/core/llm.py`
2. Create a new client class implementing `LLMClient` Protocol
3. Add case in `get_llm_client()` factory
4. Add API key to `Settings` in `app/core/config.py`
5. Update workspace API validation if needed

Example:
```python
class GoogleClient:
    def __init__(self, model_name: str, api_key: str):
        ...
    
    async def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        # Implement Google Gemini API call
        ...
```

