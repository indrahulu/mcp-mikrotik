"""Rate limiting for API requests."""

import asyncio
import time
from collections import deque
from typing import Optional

from .exceptions import RateLimitError


class RateLimiter:
    """
    Rate limiter using sliding window algorithm.
    
    Limits the number of requests within a time window to prevent
    overwhelming the MikroTik router API.
    """
    
    def __init__(
        self, 
        max_requests: int = 100, 
        time_window: float = 60.0,
        enabled: bool = True
    ):
        """
        Initialize rate limiter.
        
        Args:
            max_requests: Maximum number of requests allowed in time window
            time_window: Time window in seconds
            enabled: Whether rate limiting is enabled
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.enabled = enabled
        self._requests: deque = deque()
        self._lock = asyncio.Lock()
    
    async def acquire(self, timeout: Optional[float] = None) -> None:
        """
        Acquire permission to make a request.

        Blocks if rate limit would be exceeded, until a slot becomes available.
        Optimized to release lock during sleep to prevent bottlenecks.

        Args:
            timeout: Maximum time to wait in seconds (None = wait forever)

        Raises:
            RateLimitError: If timeout is exceeded
        """
        if not self.enabled:
            return

        start_time = time.time()

        while True:
            # Acquire lock only for checking/modifying state
            async with self._lock:
                now = time.time()

                # Remove old requests outside the time window
                while self._requests and now - self._requests[0] >= self.time_window:
                    self._requests.popleft()

                # Check if we can make a request
                if len(self._requests) < self.max_requests:
                    self._requests.append(now)
                    return

                # Check timeout
                if timeout is not None and (now - start_time) >= timeout:
                    raise RateLimitError(
                        f"Rate limit exceeded: {self.max_requests} requests per "
                        f"{self.time_window}s. Please try again later."
                    )

                # Calculate wait time
                oldest_request = self._requests[0]
                wait_time = self.time_window - (now - oldest_request)

            # Release lock during sleep to allow other requests to proceed
            await asyncio.sleep(min(wait_time + 0.1, 1.0))
    
    def get_stats(self) -> dict:
        """
        Get current rate limiter statistics.
        
        Returns:
            Dictionary with current usage stats
        """
        now = time.time()
        
        # Count requests in current window
        current_requests = sum(
            1 for req_time in self._requests 
            if now - req_time < self.time_window
        )
        
        return {
            "max_requests": self.max_requests,
            "time_window": self.time_window,
            "current_requests": current_requests,
            "available_requests": self.max_requests - current_requests,
            "enabled": self.enabled
        }
    
    def reset(self) -> None:
        """Reset the rate limiter, clearing all request history."""
        self._requests.clear()
