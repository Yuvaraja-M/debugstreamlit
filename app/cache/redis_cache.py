import json
import os
import redis
from dotenv import load_dotenv
load_dotenv()
# r = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)
# print(r.ping())  # True
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")
_client = redis.from_url(REDIS_URL, decode_responses=True)

def _make_cache_key(affected_service: str, error_message: str) -> str:
    return f"tracemind:incident:{affected_service}:{error_message}"

def get_cached_diagnosis(affected_service: str, error_message: str) -> dict | None:
    """Return cached diagnosis dict if present, else None (fail-open on Redis errors)."""
    try:
        raw = _client.get(_make_cache_key(affected_service,error_message))
        return json.loads(raw) if raw else None
    except redis.RedisError as error:
        print(f"Redis read skipped: {error}")
        return None
def set_cached_diagnosis(
    affected_service: str,
    error_message: str,
    diagnosis: dict,
    ttl_seconds: int = 300,
) -> None:
    """Store diagnosis dict in Redis with a TTL (fail-open on Redis errors)."""
    try:
        _client.setex(
            _make_cache_key(affected_service, error_message),
            ttl_seconds,
            json.dumps(diagnosis),
        )
    except redis.RedisError as error:
        print(f"Redis write skipped: {error}")