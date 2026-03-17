# Tourist Recommender FastAPI + LangGraph

Production-style scaffold for a tourist recommendation API using:

- FastAPI + async endpoints
- LangGraph multi-agent routing flow
- mem0 + pgvector semantic memory
- Neo4j graph memory
- Redis success-only cache
- slowapi rate limiting
- structlog logging
- tenacity retries
- Prometheus metrics
- rich console output

## Run

```bash
uvicorn app.main:app --reload
```
