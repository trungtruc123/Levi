from fastapi import APIRouter, Depends, HTTPException
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.api.v1.deps import get_current_session
from app.core.config import get_settings
from app.core.langgraph.graph import TouristAgent
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.graph import AgentState
from app.services.cache_service import CacheService
from app.services.graph_memory_service import GraphMemoryService
from app.services.memory_service import MemoryService

router = APIRouter(prefix="/chat", tags=["chat"])
limiter = Limiter(key_func=get_remote_address)


@router.post("/recommend", response_model=ChatResponse)
@limiter.limit(get_settings().rate_limit_default)
async def recommend_tour(
    payload: ChatRequest,
    session: dict = Depends(get_current_session),
) -> ChatResponse:
    user_id = session["user_id"]
    cache_key = f"tour:{user_id}:{payload.query}:{payload.user_location}"

    settings = get_settings()
    cache_service = CacheService(settings.redis_url)
    cached = await cache_service.get(cache_key)
    if cached: return ChatResponse.model_validate(cached)

    memory_service = MemoryService(settings.mem0_collection_name, settings.postgres_dsn)
    graph_memory_service = GraphMemoryService(settings.neo4j_uri, settings.neo4j_username, settings.neo4j_password)
    agent = TouristAgent(memory_service=memory_service, graph_memory_service=graph_memory_service)

    try:
        state = AgentState(user_id=user_id, query=payload.query, tool_context={"location": payload.user_location or "city"})
        result = await agent.run(state)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="agent_failed") from exc
    finally:
        await graph_memory_service.close()

    response = ChatResponse(response=result.answer or "", route=result.route or "unknown")
    await cache_service.set_success(cache_key, response.model_dump(), ttl_seconds=300)
    return response
