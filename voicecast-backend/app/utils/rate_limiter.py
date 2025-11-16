from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.status import HTTP_429_TOO_MANY_REQUESTS
import time
from typing import Dict, Tuple, Optional, Callable
import logging

logger = logging.getLogger(__name__)

class RateLimiter(BaseHTTPMiddleware):
    """
    Rate limiting middleware to prevent API abuse
    
    Limits requests based on client IP address
    """
    def __init__(self, app, requests_limit: int = 100, window_seconds: int = 60):
        """
        Initialize rate limiter
        
        Args:
            app: FastAPI application
            requests_limit (int): Maximum number of requests allowed in the time window
            window_seconds (int): Time window in seconds
        """
        super().__init__(app)
        self.requests_limit = requests_limit
        self.window_seconds = window_seconds
        self.clients: Dict[str, Tuple[int, float]] = {}  # {ip: (request_count, window_start)}
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process the request and apply rate limiting
        
        Args:
            request (Request): FastAPI request object
            call_next (Callable): Next middleware or endpoint handler
            
        Returns:
            Response: FastAPI response object
        """
        # Get client IP
        client_ip = self._get_client_ip(request)
        
        # Check if client is rate limited
        if self._is_rate_limited(client_ip):
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            return Response(
                content='{"error":"Too many requests","detail":"Rate limit exceeded"}',
                status_code=HTTP_429_TOO_MANY_REQUESTS,
                media_type="application/json"
            )
        
        # Process the request
        response = await call_next(request)
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """
        Get client IP address from request
        
        Args:
            request (Request): FastAPI request object
            
        Returns:
            str: Client IP address
        """
        # Try to get IP from X-Forwarded-For header (for proxies)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # Get the first IP in the chain
            return forwarded_for.split(",")[0].strip()
        
        # Fall back to client.host
        return request.client.host if request.client else "unknown"
    
    def _is_rate_limited(self, client_ip: str) -> bool:
        """
        Check if client is rate limited
        
        Args:
            client_ip (str): Client IP address
            
        Returns:
            bool: True if rate limited, False otherwise
        """
        current_time = time.time()
        
        # If client is not in the dictionary, add it
        if client_ip not in self.clients:
            self.clients[client_ip] = (1, current_time)
            return False
        
        # Get client's request count and window start time
        request_count, window_start = self.clients[client_ip]
        
        # If the window has expired, reset the counter
        if current_time - window_start > self.window_seconds:
            self.clients[client_ip] = (1, current_time)
            return False
        
        # If the client has exceeded the limit, rate limit them
        if request_count >= self.requests_limit:
            return True
        
        # Increment the request count
        self.clients[client_ip] = (request_count + 1, window_start)
        return False


def setup_rate_limiter(app, requests_limit: int = 100, window_seconds: int = 60):
    """
    Set up rate limiter middleware for the FastAPI application
    
    Args:
        app: FastAPI application instance
        requests_limit (int): Maximum number of requests allowed in the time window
        window_seconds (int): Time window in seconds
    """
    app.add_middleware(RateLimiter, requests_limit=requests_limit, window_seconds=window_seconds)