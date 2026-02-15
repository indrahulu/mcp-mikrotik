"""MCP Server for Mikrotik RouterOS management."""

import os
import logging
import re
from typing import Any, Optional
from dotenv import load_dotenv
from mcp.server import Server
from mcp.types import Tool, TextContent
import mcp.server.stdio

from .mikrotik_client import MikrotikClient
from .exceptions import MikrotikError
from .constants import HTTPStatus
from .tools import ALL_TOOLS, TOOL_HANDLERS

# Load environment variables
load_dotenv()


class SanitizingFormatter(logging.Formatter):
    """Custom log formatter that sanitizes sensitive information."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record with comprehensive sanitization."""
        msg = super().format(record)

        # Sanitize passwords from logs
        msg = re.sub(
            r'password["\']?\s*[:=]\s*["\']?[^"\',&\s]+',
            'password=***',
            msg,
            flags=re.IGNORECASE
        )

        # Sanitize API keys, tokens, secrets
        msg = re.sub(
            r'(api[_-]?key|token|secret|auth)["\']?\s*[:=]\s*["\']?[^"\',&\s]+',
            r'\1=***',
            msg,
            flags=re.IGNORECASE
        )

        # Sanitize private IP addresses (optional - be careful as this might hide useful info)
        # Uncomment if needed:
        # msg = re.sub(r'\b(10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})\b', 'IP.REDACTED', msg)

        # Sanitize WireGuard/VPN keys
        msg = re.sub(
            r'(private[_-]?key|public[_-]?key|preshared[_-]?key)["\']?\s*[:=]\s*["\']?[A-Za-z0-9+/=]{40,}',
            r'\1=***',
            msg,
            flags=re.IGNORECASE
        )

        return msg


# Setup logging with sanitization
handler = logging.StreamHandler()
handler.setFormatter(SanitizingFormatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
))

logger = logging.getLogger(__name__)
logger.addHandler(handler)
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))

# Create MCP server
server = Server("mikrotik")

# Global Mikrotik client (will be initialized on first use)
_mikrotik_client: Optional[MikrotikClient] = None


def get_mikrotik_client() -> MikrotikClient:
    """Get or create Mikrotik client instance."""
    global _mikrotik_client
    
    if _mikrotik_client is None:
        # Get configuration from environment
        host = os.getenv("MIKROTIK_HOST")
        username = os.getenv("MIKROTIK_USERNAME", "admin")
        password = os.getenv("MIKROTIK_PASSWORD")
        port = int(os.getenv("MIKROTIK_PORT", "443"))
        use_ssl = os.getenv("MIKROTIK_USE_SSL", "true").lower() == "true"
        # Note: Default verify_ssl=True for security. Set to 'false' only in development/trusted networks
        verify_ssl = os.getenv("MIKROTIK_VERIFY_SSL", "true").lower() == "true"
        ca_cert_path = os.getenv("MIKROTIK_CA_CERT_PATH")
        
        # Rate limiting configuration
        enable_rate_limit = os.getenv("MIKROTIK_RATE_LIMIT_ENABLED", "true").lower() == "true"
        rate_limit_requests = int(os.getenv("MIKROTIK_RATE_LIMIT_REQUESTS", "100"))
        rate_limit_window = float(os.getenv("MIKROTIK_RATE_LIMIT_WINDOW", "60.0"))
        
        if not host or not password:
            raise ValueError(
                "MIKROTIK_HOST and MIKROTIK_PASSWORD environment variables are required"
            )
        
        _mikrotik_client = MikrotikClient(
            host=host,
            username=username,
            password=password,  # Only used for auth, not stored
            port=port,
            use_ssl=use_ssl,
            verify_ssl=verify_ssl,
            ca_cert_path=ca_cert_path,
            enable_rate_limit=enable_rate_limit,
            rate_limit_requests=rate_limit_requests,
            rate_limit_window=rate_limit_window
        )

        # Log SSL verification warning
        if not verify_ssl and use_ssl:
            logger.warning(
                "⚠️  SSL certificate verification is DISABLED. "
                "This should only be used in development/trusted networks. "
                "Enable MIKROTIK_VERIFY_SSL=true for production."
            )

        logger.info(f"Initialized Mikrotik client for {host}:{port} (SSL: {use_ssl}, Verify: {verify_ssl}, Rate Limit: {enable_rate_limit})")
    
    return _mikrotik_client


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools."""
    return ALL_TOOLS


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    try:
        client: MikrotikClient = get_mikrotik_client()
        
        # Get appropriate handler for this tool
        handler = TOOL_HANDLERS.get(name)
        
        if handler:
            return await handler(name, arguments, client)
        else:
            return [TextContent(
                type="text",
                text=f"❌ Unknown tool: {name}"
            )]
            
    except MikrotikError as e:
        logger.error(f"Mikrotik error in {name}: {e}")
        return [TextContent(
            type="text",
            text=f"❌ Mikrotik API Error: {str(e)}"
        )]
    except Exception as e:
        logger.error(f"Error in {name}: {e}", exc_info=True)
        return [TextContent(
            type="text",
            text=f"❌ Error: {str(e)}"
        )]


async def cleanup():
    """Cleanup resources on shutdown."""
    global _mikrotik_client
    if _mikrotik_client:
        logger.info("Closing Mikrotik client connection...")
        await _mikrotik_client.close()
        _mikrotik_client = None


async def main():
    """Main entry point for MCP server."""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        try:
            logger.info("Starting Mikrotik MCP Server...")
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options()
            )
        finally:
            await cleanup()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
