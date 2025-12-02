from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import time
from collections import defaultdict

class SecurityMiddleware(BaseHTTPMiddleware):
    """Security middleware for rate limiting and headers"""
    
    def __init__(self, app):
        super().__init__(app)
        self.rate_limit = defaultdict(list)
        self.max_requests = 100
        self.window = 60  # seconds
    
    async def dispatch(self, request: Request, call_next):
        # Rate limiting
        client_ip = request.client.host
        now = time.time()
        
        # Clean old requests
        self.rate_limit[client_ip] = [
            req_time for req_time in self.rate_limit[client_ip]
            if now - req_time < self.window
        ]
        
        # Check rate limit
        if len(self.rate_limit[client_ip]) >= self.max_requests:
            return Response("Rate limit exceeded", status_code=429)
        
        self.rate_limit[client_ip].append(now)
        
        # Process request
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        return response
