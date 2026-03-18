from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class TravelPlanRequest(BaseModel):
    user_id: str
    session_id: str
    query: str
    preferences: dict[str, str] = Field(default_factory=dict)
    travel_history: list[str] = Field(default_factory=list)
    chat_history: list[ChatMessage] = Field(default_factory=list)


class HotelBookingAction(BaseModel):
    user_id: str
    session_id: str
    itinerary_id: str
    hotel_id: str
    requires_confirmation: bool = True
    is_confirmed: bool = False


class TravelPlanResponse(BaseModel):
    destination: str
    flights: list[dict[str, str]]
    hotels: list[dict[str, str]]
    activities: list[dict[str, str]]
    weather_summary: str
    citations: list[str] = Field(default_factory=list)
