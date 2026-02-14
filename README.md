# LLM Router

Hybrid LLM router with cost tracking, client validation, conversation context, response caching, and a cost dashboard.

## Local setup (SQLite)

1. **Create virtualenv and install dependencies**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   pip install -r requirements.txt
   ```

2. **Configure environment**
   ```bash
   copy .env.example .env
   # Set OPENAI_API_KEY in .env
   ```

3. **Run the server**
   ```bash
   uvicorn api.main:app --reload
   ```
   API: http://localhost:8000  
   Docs: http://localhost:8000/docs  

4. **Register a client (required before chat)**
   ```bash
   curl -X POST http://localhost:8000/v1/clients -H "Content-Type: application/json" -d "{\"client_id\": \"test_client\", \"name\": \"Test\"}"
   ```

5. **Chat completion**
   ```bash
   curl -X POST http://localhost:8000/v1/chat/completions -H "Content-Type: application/json" -d "{\"client_id\": \"test_client\", \"messages\": [{\"role\": \"user\", \"content\": \"What is 2+2?\"}]}"
   ```

6. **Dashboard (cost views)**
   - http://localhost:8000/v1/dashboard — index with links
   - http://localhost:8000/v1/dashboard/costs — cost overview
   - http://localhost:8000/v1/dashboard/costs/by-client — cost by client
   - http://localhost:8000/v1/dashboard/costs/by-conversation — cost by conversation
   - http://localhost:8000/v1/dashboard/costs/by-request — cost by request

## Features

- **Required client_id** — validated against DB; register clients via `POST /v1/clients`.
- **Optional conversation_id** — when omitted, a new conversation is created and returned in the response for follow-up requests.
- **Default adaptive strategy** — routes simple requests to cheaper models and complex ones to capable models.
- **Optional model or strategy** — pass `model` or `strategy` in the request body.
- **Response caching** — in-memory cache with TTL to avoid duplicate API calls.
- **Cost tracking** — stored per request; view in dashboard or via `GET /v1/costs`.
- **SQLite** — default DB; set `DATABASE_URL` for PostgreSQL in production.

## Tests

Run the test suite (uses `test_llm_routing.db` in project root):

```bash
pip install -r requirements.txt
pytest tests/ -v
```

Tests cover: client validation and storage, cost calculator and cost storage, complexity and routing strategies, cache, router (with mocked provider), and API endpoints (health, models, strategies, clients, chat with mocked router, costs, dashboard).
