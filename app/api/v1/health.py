from fastapi import APIRouter, Request
from slowapi import Limiter
from slowapi.util import get_remote_address


router = APIRouter(tags=['health'])
limiter = Limiter(key_func=get_remote_address)


@router.get('/health')
@limiter.limit('60/minute')
async def health_check(request: Request) -> dict[str, str]:
    _ = request
    return {'status': 'ok'}
