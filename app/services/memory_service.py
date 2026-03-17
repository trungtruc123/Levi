from mem0 import AsyncMemory


class MemoryService:
    def __init__(self, collection_name: str, postgres_dsn: str) -> None:
        self._memory = AsyncMemory.from_config(
            {
                "vector_store": {
                    "provider": "pgvector",
                    "config": {"collection_name": collection_name, "connection_string": postgres_dsn},
                }
            }
        )

    async def add_memory(self, user_id: str, text: str) -> None:
        await self._memory.add(text, user_id=user_id)

    async def search_memories(self, user_id: str, query: str) -> list[str]:
        records = await self._memory.search(query, user_id=user_id)
        return [item.get("memory", "") for item in records if item.get("memory")]
