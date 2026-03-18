from pydantic import BaseModel, Field


class TravelGraphState(BaseModel):
    user_id: str
    session_id: str
    query: str
    preferences: dict[str, str] = Field(default_factory=dict)
    travel_history: list[str] = Field(default_factory=list)
    chat_history: list[dict[str, str]] = Field(default_factory=list)

    destination: str = ''
    flights: list[dict[str, str]] = Field(default_factory=list)
    hotels: list[dict[str, str]] = Field(default_factory=list)
    activities: list[dict[str, str]] = Field(default_factory=list)
    weather_summary: str = ''

    pending_hotel_action: dict[str, str] | None = None
    needs_human_confirmation: bool = False
    policy_context: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
