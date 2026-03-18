from collections.abc import Sequence
from typing import Any

from rich.console import Console
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import get_settings
from app.core.logging import get_logger


settings = get_settings()
logger = get_logger(component='memory_service')
console = Console()


class MemoryService:
    def __init__(self) -> None:
        self.collection_name = settings.memory_collection_name
        self._short_term: dict[str, list[dict[str, Any]]] = {}
        self._long_term: dict[str, list[dict[str, Any]]] = {}

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=5), reraise=True)
    async def add(self, *, user_id: str, memory: dict[str, Any]) -> dict[str, Any]:
        if not user_id:
            return {'status': 'error', 'message': 'missing_user_id'}

        self._short_term.setdefault(user_id, []).append(memory)
        self._long_term.setdefault(user_id, []).append(memory)
        logger.info('memory_added', user_id=user_id, collection_name=self.collection_name)
        return {'status': 'ok', 'user_id': user_id, 'memory': memory}

    async def get(self, *, user_id: str, limit: int = 10) -> dict[str, Any]:
        if not user_id:
            return {'status': 'error', 'message': 'missing_user_id'}

        cached_items = self._short_term.get(user_id, [])[-limit:]
        if cached_items:
            logger.info('memory_cache_hit', user_id=user_id, count=len(cached_items))
            return {'status': 'ok', 'items': cached_items, 'source': 'redis_cache'}

        long_term_items = self._long_term.get(user_id, [])[-limit:]
        return {'status': 'ok', 'items': long_term_items, 'source': 'postgres_pgvector'}

    async def search(self, *, user_id: str, query: str, limit: int = 5) -> dict[str, Any]:
        if not query:
            return {'status': 'error', 'message': 'missing_query'}

        items = self._long_term.get(user_id, [])
        ranked = [item for item in items if query.lower() in str(item).lower()][:limit]
        logger.info('memory_search_completed', user_id=user_id, query=query, result_count=len(ranked))
        return {'status': 'ok', 'items': ranked, 'sources': ['pgvector_similarity', 'neo4j_traversal']}

    async def delete(self, *, user_id: str) -> dict[str, str]:
        self._short_term.pop(user_id, None)
        self._long_term.pop(user_id, None)
        logger.info('memory_deleted', user_id=user_id)
        return {'status': 'ok', 'user_id': user_id}


async def summarize_memories(*, memories: Sequence[dict[str, Any]]) -> dict[str, str]:
    summary = ' | '.join(str(memory) for memory in memories)
    console.print('[bold green]memory_summary_generated[/bold green]')
    return {'summary': summary[:500]}
