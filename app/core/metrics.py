from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter('travel_api_request_count', 'total api requests', ['path', 'method', 'status'])
AGENT_DURATION = Histogram('travel_agent_duration_seconds', 'duration of langgraph runs', ['node'])
BOOKING_CONFIRMATIONS = Counter('travel_booking_confirmations_total', 'count of booking confirmations', ['result'])
