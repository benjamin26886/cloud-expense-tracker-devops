"""
Redis cache wrapper for caching expensive summary aggregation queries.

Note: Caching summary stats in Redis for 60s to reduce repetitive GROUP BY load on AWS RDS.
Includes a graceful try/except fallback so that if Redis is temporarily down or unreachable
(e.g., during local unit tests in GitHub Actions), the API logs a warning and falls back to the DB
instead of crashing with a 500 error!
"""

import json
import logging
from typing import Optional
import redis

from app.config import settings

logger = logging.getLogger(__name__)

SUMMARY_CACHE_KEY = "expenses:summary:stats"

# Initialize Redis client with short socket timeouts so a down cache never blocks API requests
redis_client = redis.Redis.from_url(
    settings.REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=1.5,
    socket_timeout=1.5,
)


def check_redis_health() -> str:
    """
    Ping Redis to report cache health status in the /health endpoint.
    Returns 'connected' if reachable, or 'unavailable (fallback active)' if not.
    """
    try:
        if redis_client.ping():
            return "connected"
    except Exception as exc:
        logger.debug("Redis health ping failed (using DB fallback): %s", exc)
    return "unavailable"


def get_cached_summary() -> Optional[dict]:
    """Attempt to fetch the pre-calculated expense summary from Redis."""
    try:
        raw_data = redis_client.get(SUMMARY_CACHE_KEY)
        if raw_data:
            data = json.loads(raw_data)
            data["cached"] = True
            return data
    except Exception as exc:
        logger.warning("Redis read failed, falling back to primary database: %s", exc)
    return None


def set_cached_summary(data: dict, ttl: int = 60) -> None:
    """
    Store the summary stats dictionary in Redis with a TTL (default 60 seconds).
    """
    try:
        payload = dict(data)
        payload["cached"] = True
        redis_client.setex(SUMMARY_CACHE_KEY, ttl, json.dumps(payload))
    except Exception as exc:
        logger.warning("Failed to write summary cache to Redis: %s", exc)


def invalidate_summary_cache() -> None:
    """
    Delete the cached summary key whenever a new expense is created or deleted
    so users never see stale totals after mutating data.
    """
    try:
        redis_client.delete(SUMMARY_CACHE_KEY)
    except Exception as exc:
        logger.warning("Failed to invalidate Redis summary cache: %s", exc)
