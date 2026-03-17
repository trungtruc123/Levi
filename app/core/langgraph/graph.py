from time import perf_counter

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from app.core.logging import get_logger
from app.core.metrics import AGENT_DURATION
from app.core.langgraph.tools import poi_tool, weather_tool
from app.schemas.graph import AgentState
from app.services.graph_memory_service import GraphMemoryService
from app.services.memory_service import MemoryService

logger = get_logger(__name__)


class TouristAgent:
    def __init__(self, memory_service: MemoryService, graph_memory_service: GraphMemoryService) -> None:
        self._memory_service = memory_service
        self._graph_memory_service = graph_memory_service
        self._graph = self._build_graph().compile()

    def _build_graph(self):
        workflow = StateGraph(AgentState)
        workflow.add_node("router", self.route_node)
        workflow.add_node("weather", self.weather_node)
        workflow.add_node("poi", self.poi_node)
        workflow.add_node("finalize", self.finalize_node)
        workflow.add_edge(START, "router")
        workflow.add_edge("weather", "finalize")
        workflow.add_edge("poi", "finalize")
        workflow.add_edge("finalize", END)
        return workflow

    async def route_node(self, state: AgentState) -> Command:
        lowered = state.query.lower()
        route = "weather" if "weather" in lowered else "poi"
        logger.info("agent_route_selected", user_id=state.user_id, route=route)
        return Command(goto=route, update={"route": route})

    async def weather_node(self, state: AgentState) -> dict:
        context = await weather_tool({"location": state.tool_context.get("location")})
        return {"tool_context": {**state.tool_context, **context}}

    async def poi_node(self, state: AgentState) -> dict:
        context = await poi_tool({"location": state.tool_context.get("location")})
        return {"tool_context": {**state.tool_context, **context}}

    async def finalize_node(self, state: AgentState) -> dict:
        memories = await self._memory_service.search_memories(state.user_id, state.query)
        answer = f"route={state.route}; suggestions={state.tool_context}; memories={memories[:3]}"
        await self._memory_service.add_memory(state.user_id, state.query)
        await self._graph_memory_service.write_interest(state.user_id, state.query)
        return {"answer": answer, "memories": memories}

    async def run(self, payload: AgentState) -> AgentState:
        started_at = perf_counter()
        try:
            result = await self._graph.ainvoke(payload)
            return AgentState.model_validate(result)
        except Exception:
            logger.exception("agent_execution_failed", user_id=payload.user_id)
            raise
        finally:
            AGENT_DURATION.labels("chat_recommendation").observe(perf_counter() - started_at)
