from fastapi import Depends, Header, HTTPException, status

from app.core.config import Settings, get_settings


async def get_current_session(
    x_user_id: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> dict:
    if not x_user_id: raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="missing_user")
    return {"user_id": x_user_id, "session_id": f"session_{x_user_id}", "alg": settings.jwt_algorithm}
