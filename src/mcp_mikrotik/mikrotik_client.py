"""Mikrotik RouterOS REST API client wrapper."""

import httpx
from typing import Any, Optional, Dict, List, Union
import logging
from urllib.parse import urljoin

from .exceptions import (
    MikrotikError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ConnectionError,
    TimeoutError
)
from .rate_limiter import RateLimiter
from .constants import HTTPStatus

logger = logging.getLogger(__name__)


class MikrotikClient:
    """Client for interacting with Mikrotik RouterOS REST API."""
    
    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        port: int = 443,
        use_ssl: bool = True,
        verify_ssl: bool = True,
        ca_cert_path: Optional[str] = None,
        timeout: float = 10.0,
        max_connections: int = 100,
        max_keepalive: int = 20,
        enable_rate_limit: bool = True,
        rate_limit_requests: int = 100,
        rate_limit_window: float = 60.0
    ):
        """
        Initialize Mikrotik client.

        Args:
            host: Router IP address or hostname
            username: API username
            password: API password (not stored, used only for auth)
            port: API port (default 443 for HTTPS)
            use_ssl: Use HTTPS instead of HTTP
            verify_ssl: Verify SSL certificates (default True for security).
                Set to False only in development or with self-signed certs.
            ca_cert_path: Path to custom CA certificate file for SSL verification
            timeout: Request timeout in seconds
            max_connections: Maximum number of connections in pool
            max_keepalive: Maximum number of keepalive connections
            enable_rate_limit: Enable rate limiting
            rate_limit_requests: Maximum requests per time window
            rate_limit_window: Time window for rate limiting in seconds

        Security Note:
            SSL verification (verify_ssl=True) is enabled by default.
            Only disable in trusted development environments.
            Password is used for authentication but not stored in instance.
        """
        self.host = host
        self.port = port
        self.use_ssl = use_ssl
        self.verify_ssl = verify_ssl

        # Build base URL (must end with / for urljoin to work correctly)
        protocol = "https" if use_ssl else "http"
        self.base_url = f"{protocol}://{host}:{port}/rest/"

        # Determine SSL verification
        if ca_cert_path:
            ssl_verify: Union[bool, str] = ca_cert_path
        else:
            ssl_verify = verify_ssl

        # Connection pool limits for better performance
        limits = httpx.Limits(
            max_connections=max_connections,
            max_keepalive_connections=max_keepalive,
            keepalive_expiry=30.0
        )

        # Create async HTTP client with connection pooling
        # Note: Password is used for HTTP Basic Auth, which is secure over HTTPS
        # but the credentials are base64 encoded in the Authorization header
        self.client = httpx.AsyncClient(
            auth=(username, password),
            verify=ssl_verify,
            timeout=httpx.Timeout(timeout, connect=5.0),
            limits=limits,
            headers={"Content-Type": "application/json"},
            http2=True  # Enable HTTP/2 for better performance
        )
        
        # Initialize rate limiter
        self.rate_limiter = RateLimiter(
            max_requests=rate_limit_requests,
            time_window=rate_limit_window,
            enabled=enable_rate_limit
        )
        
    async def __aenter__(self):
        """Async context manager entry."""
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
        
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
        
    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None
    ) -> Union[Dict[str, Any], List[Dict[str, Any]], None]:
        """
        Make HTTP request to Mikrotik API with rate limiting and better error handling.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, PATCH)
            endpoint: API endpoint path (e.g., "/system/resource")
            params: Query parameters
            json_data: JSON body data
            
        Returns:
            Response data (dict, list, or None)
            
        Raises:
            AuthenticationError: If authentication fails
            NotFoundError: If resource not found
            RateLimitError: If rate limit exceeded
            ConnectionError: If connection fails
            TimeoutError: If request times out
            MikrotikError: For other API errors
        """
        # Apply rate limiting
        await self.rate_limiter.acquire(timeout=30.0)
        
        url = urljoin(self.base_url, endpoint.lstrip('/'))
        
        try:
            # Enhanced logging with sanitized details
            log_parts = [f"{method} {url}"]
            if params:
                log_parts.append(f"params={params}")
            if json_data:
                # Sanitize sensitive data in logs
                safe_data = {k: "***" if k in ["password", "secret", "key"] else v
                            for k, v in json_data.items()}
                log_parts.append(f"body={safe_data}")
            logger.debug(" - ".join(log_parts))

            response = await self.client.request(
                method=method,
                url=url,
                params=params,
                json=json_data
            )
            
            # Handle different HTTP status codes
            if response.status_code == HTTPStatus.UNAUTHORIZED:
                raise AuthenticationError(
                    "Authentication failed. Check username and password.",
                    status_code=HTTPStatus.UNAUTHORIZED
                )
            elif response.status_code == HTTPStatus.NOT_FOUND:
                raise NotFoundError(
                    f"Resource not found: {endpoint}",
                    status_code=HTTPStatus.NOT_FOUND
                )
            elif response.status_code == HTTPStatus.TOO_MANY_REQUESTS:
                raise RateLimitError(
                    "Rate limit exceeded. Please try again later.",
                    status_code=HTTPStatus.TOO_MANY_REQUESTS
                )
            elif response.status_code >= 400:
                error_msg = f"API error: {response.text}"
                logger.error(f"[{response.status_code}] {error_msg}")
                raise MikrotikError(
                    error_msg,
                    status_code=response.status_code,
                    response=response.text
                )
                
            # Return JSON response
            if response.content:
                return response.json()
            return None
            
        except httpx.TimeoutException as e:
            error_msg = f"Request timeout after {self.client.timeout.read}s"
            logger.error(error_msg)
            raise TimeoutError(error_msg) from e
        except httpx.ConnectError as e:
            error_msg = f"Failed to connect to {self.host}:{self.port}"
            logger.error(error_msg)
            raise ConnectionError(error_msg) from e
        except httpx.HTTPError as e:
            error_msg = f"HTTP error: {str(e)}"
            logger.error(error_msg)
            raise MikrotikError(error_msg) from e
            
    async def get(
        self, 
        endpoint: str, 
        params: Optional[Dict[str, Any]] = None
    ) -> Union[Dict[str, Any], List[Dict[str, Any]], None]:
        """GET request."""
        return await self._request("GET", endpoint, params=params)
        
    async def post(
        self, 
        endpoint: str, 
        data: Dict[str, Any]
    ) -> Union[Dict[str, Any], List[Dict[str, Any]], None]:
        """POST request."""
        return await self._request("POST", endpoint, json_data=data)
        
    async def put(
        self, 
        endpoint: str, 
        data: Dict[str, Any]
    ) -> Union[Dict[str, Any], List[Dict[str, Any]], None]:
        """PUT request."""
        return await self._request("PUT", endpoint, json_data=data)
        
    async def patch(
        self, 
        endpoint: str, 
        data: Dict[str, Any]
    ) -> Union[Dict[str, Any], List[Dict[str, Any]], None]:
        """PATCH request."""
        return await self._request("PATCH", endpoint, json_data=data)
        
    async def delete(
        self, 
        endpoint: str
    ) -> Union[Dict[str, Any], List[Dict[str, Any]], None]:
        """DELETE request."""
        return await self._request("DELETE", endpoint)
        
    async def set_config(self, endpoint: str, data: Dict[str, Any]) -> Any:
        """
        Set configuration for singleton resources.
        
        For singleton resources (DNS, NTP, Watchdog, etc.) that don't have IDs,
        RouterOS REST API requires POST to /set endpoint.
        
        Args:
            endpoint: Base endpoint (e.g., "/ip/dns")
            data: Configuration data
            
        Returns:
            Response data
            
        Example:
            await client.set_config("/ip/dns", {"servers": "8.8.8.8,8.8.4.4"})
        """
        set_endpoint = f"{endpoint.rstrip('/')}/set"
        return await self._request("POST", set_endpoint, json_data=data)
        
    # Helper methods for common operations
    
    async def get_system_resource(self) -> Dict[str, Any]:
        """Get system resource information."""
        return await self.get("/system/resource")
        
    async def get_interfaces(self) -> List[Dict[str, Any]]:
        """Get all network interfaces."""
        return await self.get("/interface")
        
    async def get_ip_addresses(self) -> List[Dict[str, Any]]:
        """Get IP address configuration."""
        return await self.get("/ip/address")
        
    async def get_dhcp_leases(self) -> List[Dict[str, Any]]:
        """Get DHCP server leases."""
        return await self.get("/ip/dhcp-server/lease")
        
    async def get_firewall_filter(self) -> List[Dict[str, Any]]:
        """Get firewall filter rules."""
        return await self.get("/ip/firewall/filter")
        
    async def get_routes(self) -> List[Dict[str, Any]]:
        """Get routing table."""
        return await self.get("/ip/route")
        
    async def get_users(self) -> List[Dict[str, Any]]:
        """Get user accounts."""
        return await self.get("/user")
        
    async def get_logs(self) -> List[Dict[str, Any]]:
        """Get system logs."""
        return await self.get("/log")
        
    async def get_queue_simple(self) -> List[Dict[str, Any]]:
        """Get simple queues."""
        return await self.get("/queue/simple")
