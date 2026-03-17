from neo4j import AsyncGraphDatabase


class GraphMemoryService:
    def __init__(self, uri: str, username: str, password: str) -> None:
        self._driver = AsyncGraphDatabase.driver(uri, auth=(username, password))

    async def close(self) -> None:
        await self._driver.close()

    async def write_interest(self, user_id: str, interest: str) -> None:
        query = """
        MERGE (u:User {id: $user_id})
        MERGE (i:Interest {name: $interest})
        MERGE (u)-[:LIKES]->(i)
        """
        async with self._driver.session() as session:
            await session.run(query, user_id=user_id, interest=interest)
