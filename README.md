# Travel Planner LangGraph FastAPI Agent

Production-oriented scaffolding for a travel planning agent with:

- LangGraph workflow orchestration
- FastAPI async endpoints with slowapi rate limits
- Langfuse callback integration hooks
- Mem0-style memory service abstraction with Redis + Postgres + Neo4j strategy
- Hotel-policy RAG service for grounded answers
- Human-in-the-loop hotel confirmation flow
- Prometheus metrics, structlog events, tenacity retries, and rich console output

## Run

```bash
uvicorn app.main:app --reload
```

## API

- `POST /api/v1/travel/plan`
- `POST /api/v1/travel/book-hotel/confirm`
- `GET /api/v1/health`
- `GET /metrics`
