"""Rate limiting functionality."""

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict
import asyncio


class RateLimiter:
    """In-memory rate limiter for API requests."""

    def __init__(self):
        """Initialize rate limiter."""
        self.minute_requests: Dict[str, list] = defaultdict(list)
        self.hour_requests: Dict[str, list] = defaultdict(list)
        self._lock = asyncio.Lock()

    async def check_rate_limit(
        self,
        key: str,
        limit_per_minute: int = 60,
        limit_per_hour: int = 1000
    ) -> tuple[bool, str]:
        """
        Check if request is within rate limits.

        Args:
            key: Unique key for the requester (API key ID or IP)
            limit_per_minute: Maximum requests per minute
            limit_per_hour: Maximum requests per hour

        Returns:
            tuple: (is_allowed, message)
        """
        async with self._lock:
            now = datetime.utcnow()
            minute_ago = now - timedelta(minutes=1)
            hour_ago = now - timedelta(hours=1)

            # Clean old entries
            self.minute_requests[key] = [
                req_time for req_time in self.minute_requests[key]
                if req_time > minute_ago
            ]
            self.hour_requests[key] = [
                req_time for req_time in self.hour_requests[key]
                if req_time > hour_ago
            ]

            # Check limits
            minute_count = len(self.minute_requests[key])
            hour_count = len(self.hour_requests[key])

            if minute_count >= limit_per_minute:
                return False, f"Rate limit exceeded: {limit_per_minute} requests per minute"

            if hour_count >= limit_per_hour:
                return False, f"Rate limit exceeded: {limit_per_hour} requests per hour"

            # Add current request
            self.minute_requests[key].append(now)
            self.hour_requests[key].append(now)

            return True, "OK"

    def get_stats(self, key: str) -> Dict[str, int]:
        """
        Get rate limit statistics for a key.

        Args:
            key: Unique key for the requester

        Returns:
            Dictionary with request counts
        """
        now = datetime.utcnow()
        minute_ago = now - timedelta(minutes=1)
        hour_ago = now - timedelta(hours=1)

        minute_count = sum(1 for req_time in self.minute_requests.get(key, []) if req_time > minute_ago)
        hour_count = sum(1 for req_time in self.hour_requests.get(key, []) if req_time > hour_ago)

        return {
            "requests_last_minute": minute_count,
            "requests_last_hour": hour_count
        }


# Global rate limiter instance
rate_limiter = RateLimiter()
