from pydantic import BaseModel, Field


class AgentState(BaseModel):
    user_id: str
    query: str
    route: str | None = None
    tool_context: dict = Field(default_factory=dict)
    memories: list[str] = Field(default_factory=list)
    answer: str | None = None
