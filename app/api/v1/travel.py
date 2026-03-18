from fastapi import APIRouter, Depends, HTTPException, Request, status
from langfuse.callback import CallbackHandler
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.langgraph.graph import TravelPlannerAgent
from app.core.logging import get_logger
from app.core.metrics import BOOKING_CONFIRMATIONS
from app.schemas.api import HotelBookingAction, TravelPlanRequest, TravelPlanResponse
from app.schemas.graph import TravelGraphState


logger = get_logger(component='travel_routes')
router = APIRouter(prefix='/travel', tags=['travel'])
limiter = Limiter(key_func=get_remote_address)
langfuse_handler = CallbackHandler()


async def fake_weather_client(destination: str) -> dict[str, str]:
    return {'summary': f'mild_weather_expected_in_{destination}'}


def get_agent() -> TravelPlannerAgent:
    return TravelPlannerAgent(weather_client=fake_weather_client)


@router.post('/plan', response_model=TravelPlanResponse)
@limiter.limit('20/minute')
async def create_travel_plan(request: Request, payload: TravelPlanRequest, agent: TravelPlannerAgent = Depends(get_agent)) -> TravelPlanResponse:
    _ = request
    if not payload.query.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail='query_required')

    logger.info('travel_plan_request_received', user_id=payload.user_id, session_id=payload.session_id)
    graph_state = TravelGraphState(
        user_id=payload.user_id,
        session_id=payload.session_id,
        query=payload.query,
        preferences=payload.preferences,
        travel_history=payload.travel_history,
        chat_history=[message.model_dump() for message in payload.chat_history],
    )
    _ = langfuse_handler
    result = await agent.run(state=graph_state)
    return TravelPlanResponse(
        destination=result.destination,
        flights=result.flights,
        hotels=result.hotels,
        activities=result.activities,
        weather_summary=result.weather_summary,
        citations=result.policy_context,
    )


@router.post('/book-hotel/confirm')
@limiter.limit('10/minute')
async def confirm_hotel_booking(request: Request, payload: HotelBookingAction) -> dict[str, str]:
    _ = request
    if not payload.requires_confirmation:
        BOOKING_CONFIRMATIONS.labels(result='auto_approved').inc()
        return {'status': 'approved_without_confirmation', 'hotel_id': payload.hotel_id}

    if not payload.is_confirmed:
        BOOKING_CONFIRMATIONS.labels(result='rejected').inc()
        return {'status': 'pending_user_confirmation', 'hotel_id': payload.hotel_id}

    BOOKING_CONFIRMATIONS.labels(result='approved').inc()
    logger.info('hotel_booking_confirmed', user_id=payload.user_id, session_id=payload.session_id, hotel_id=payload.hotel_id)
    return {'status': 'booking_confirmed', 'hotel_id': payload.hotel_id}
