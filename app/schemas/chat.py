from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str = Field(min_length=2)
    user_location: str | None = None
    budget: str | None = None


class ChatResponse(BaseModel):
    response: str
    route: str
