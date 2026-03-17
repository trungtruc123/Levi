from typing import Any

from tenacity import retry, stop_after_attempt, wait_exponential


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
async def weather_tool(payload: dict[str, Any]) -> dict[str, Any]:
    location = payload.get("location") or "unknown"
    return {"forecast": f"clear sky in {location}", "best_time": "morning"}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
async def poi_tool(payload: dict[str, Any]) -> dict[str, Any]:
    location = payload.get("location") or "city center"
    return {"points_of_interest": [f"museum in {location}", f"park in {location}"]}
