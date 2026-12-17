# Multi-Provider LLM Gateway

I built this project to solve a problem I kept coming across while working with LLM applications: every provider has its own API, request format, authentication requirements and failure behavior.

Instead of making applications integrate with Groq, OpenAI and Anthropic separately, I wanted to put a common layer in between.

That's how this gateway came together.

The idea is simple. An application sends a chat completion request to one endpoint, and the gateway takes care of the rest. It checks rate limits and client budgets, selects a provider, forwards the request and returns the response in a consistent format.

One thing I wanted to explore was provider fallback. If a request to Groq fails, the gateway can try OpenAI or Anthropic based on the configured provider order. Applications don't need to manage that logic themselves.

### A few things I worked on

- Built the gateway API using FastAPI.
- Added separate adapters for Groq, OpenAI and Anthropic.
- Implemented automatic provider selection with fallback.
- Added basic rate limiting and per-client budget checks.
- Tracked token usage and estimated request costs.
- Standardized responses so clients can use the same interface across providers.

### Running it locally

I'm using Python 3.11 for this project.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add the API keys you want to use in `.env`, then start the server:

```powershell
uvicorn app.main:app --reload
```

The API documentation is available at `http://127.0.0.1:8000/docs`.

For a quick test, send a request to `/v1/chat/completions`:

```json
{
  "provider": "auto",
  "messages": [
    {
      "role": "user",
      "content": "Explain API rate limiting"
    }
  ],
  "max_tokens": 300
}
```

### A note on the current implementation

This is still an evolving project. Rate limits and usage records currently live in application memory, so they reset when the server restarts. Redis and persistent storage are natural next steps.

I also want to explore circuit breakers, retry strategies, tenant-level quotas and better request monitoring as the gateway evolves.

The goal is to make this a practical foundation for applications that need to work with multiple LLM providers without coupling themselves to any one of them.