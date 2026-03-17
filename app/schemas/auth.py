from pydantic import BaseModel


class TokenPayload(BaseModel):
    sub: str
    session_id: str


class LoginRequest(BaseModel):
    user_id: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
