from collections.abc import Callable
from time import perf_counter
from typing import Any

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from app.core.logging import get_logger
from app.core.metrics import AGENT_DURATION
from app.schemas.graph import TravelGraphState
from app.services.memory_service import MemoryService
from app.services.rag_service import HotelPolicyRagService


logger = get_logger(component='travel_graph')


class TravelPlannerAgent:
    def __init__(self, *, weather_client: Callable[[str], Any]) -> None:
        self.weather_client = weather_client
        self.memory_service = MemoryService()
        self.rag_service = HotelPolicyRagService()
        self.graph = self._build_graph()

    def _build_graph(self):
        builder = StateGraph(TravelGraphState)
        builder.add_node('load_memory', self.load_memory)
        builder.add_node('recommend_destination', self.recommend_destination)
        builder.add_node('plan_flights', self.plan_flights)
        builder.add_node('plan_hotels', self.plan_hotels)
        builder.add_node('plan_activities', self.plan_activities)
        builder.add_node('fetch_weather', self.fetch_weather)
        builder.add_node('validate_hotel_booking', self.validate_hotel_booking)

        builder.add_edge(START, 'load_memory')
        builder.add_edge('load_memory', 'recommend_destination')
        builder.add_edge('recommend_destination', 'plan_flights')
        builder.add_edge('plan_flights', 'plan_hotels')
        builder.add_edge('plan_hotels', 'plan_activities')
        builder.add_edge('plan_activities', 'fetch_weather')
        builder.add_edge('fetch_weather', 'validate_hotel_booking')
        builder.add_edge('validate_hotel_booking', END)
        return builder.compile()

    async def load_memory(self, state: TravelGraphState) -> dict[str, Any]:
        memories = await self.memory_service.get(user_id=state.user_id, limit=8)
        return {'chat_history': state.chat_history, 'errors': [] if memories['status'] == 'ok' else ['memory_unavailable']}

    async def recommend_destination(self, state: TravelGraphState) -> dict[str, str]:
        destination = state.preferences.get('destination') or 'tokyo'
        if 'beach' in state.query.lower():
            destination = 'phuket'
        return {'destination': destination}

    async def plan_flights(self, state: TravelGraphState) -> dict[str, list[dict[str, str]]]:
        flights = [
            {'provider': 'demo_air', 'from': 'home_city', 'to': state.destination, 'price': '450 usd'},
            {'provider': 'sample_skies', 'from': 'home_city', 'to': state.destination, 'price': '520 usd'},
        ]
        return {'flights': flights}

    async def plan_hotels(self, state: TravelGraphState) -> dict[str, Any]:
        hotels = [
            {'hotel_id': 'hotel_001', 'name': 'grand central', 'price_per_night': '120 usd'},
            {'hotel_id': 'hotel_002', 'name': 'sunset bay', 'price_per_night': '200 usd'},
        ]
        policy_info = await self.rag_service.answer_policy_question(
            hotel_id='hotel_001',
            question='what is the cancellation policy',
        )
        return {'hotels': hotels, 'policy_context': policy_info.get('citations', [])}

    async def plan_activities(self, state: TravelGraphState) -> dict[str, list[dict[str, str]]]:
        activities = [
            {'category': 'food', 'name': f'{state.destination}_street_food_tour'},
            {'category': 'culture', 'name': f'{state.destination}_temple_walk'},
        ]
        return {'activities': activities}

    async def fetch_weather(self, state: TravelGraphState) -> dict[str, str]:
        weather = await self.weather_client(state.destination)
        return {'weather_summary': weather.get('summary', 'weather_not_available')}

    async def validate_hotel_booking(self, state: TravelGraphState) -> Command:
        if not state.needs_human_confirmation:
            return Command(update={'pending_hotel_action': {'status': 'ready_for_confirmation'}}, goto=END)

        return Command(update={'pending_hotel_action': {'status': 'waiting_human_approval'}}, goto=END)

    async def run(self, *, state: TravelGraphState) -> TravelGraphState:
        started = perf_counter()
        result = await self.graph.ainvoke(state)
        elapsed = perf_counter() - started
        AGENT_DURATION.labels(node='full_graph').observe(elapsed)
        logger.info('travel_graph_completed', user_id=state.user_id, session_id=state.session_id, elapsed=elapsed)
        return TravelGraphState.model_validate(result)
