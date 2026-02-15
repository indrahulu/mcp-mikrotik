"""Monitoring tools for Mikrotik RouterOS."""

from typing import Any, List
from mcp.types import Tool, TextContent
from ..base_handler import BaseHandler
from ..exceptions import MikrotikError

from .formatters import (
    format_system_resources,
    format_interfaces,
    format_ip_addresses,
    format_dhcp_leases,
    format_logs
)


# Tool definitions
MONITORING_TOOLS = [
    Tool(
        name="get_system_resources",
        description="Get system resource information (CPU, memory, uptime, version) from Mikrotik router",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="get_interfaces",
        description="Get list of all network interfaces with their status, type, and statistics",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="get_ip_addresses",
        description="Get IP address configuration for all interfaces",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="get_dhcp_leases",
        description="Get DHCP server leases (active and static)",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="get_logs",
        description="Get system logs",
        inputSchema={
            "type": "object",
            "properties": {
                "limit": {
                    "type": "number",
                    "description": "Maximum number of log entries to return (default: 50)"
                }
            },
            "required": []
        }
    ),
]


class MonitoringHandler(BaseHandler):
    """Handler for monitoring operations."""

    async def get_system_resources(self) -> List[TextContent]:
        """Get system resource information."""
        result = await self.client.get_system_resource()
        return self.create_response(format_system_resources(result))

    async def get_interfaces(self) -> List[TextContent]:
        """Get list of all network interfaces."""
        result = await self.client.get_interfaces()
        return self.create_response(format_interfaces(result))

    async def get_ip_addresses(self) -> List[TextContent]:
        """Get IP address configuration."""
        result = await self.client.get_ip_addresses()
        return self.create_response(format_ip_addresses(result))

    async def get_dhcp_leases(self) -> List[TextContent]:
        """Get DHCP server leases."""
        result = await self.client.get_dhcp_leases()
        return self.create_response(format_dhcp_leases(result))

    async def get_logs(self, limit: int = 50) -> List[TextContent]:
        """Get system logs."""
        result = await self.client.get_logs()
        result = result[:limit] if len(result) > limit else result
        return self.create_response(format_logs(result))


async def handle_monitoring_tool(name: str, arguments: Any, client) -> List[TextContent]:
    """Handle monitoring tool calls with proper error handling."""
    handler = MonitoringHandler(client)

    try:
        if name == "get_system_resources":
            return await handler.get_system_resources()
        elif name == "get_interfaces":
            return await handler.get_interfaces()
        elif name == "get_ip_addresses":
            return await handler.get_ip_addresses()
        elif name == "get_dhcp_leases":
            return await handler.get_dhcp_leases()
        elif name == "get_logs":
            return await handler.get_logs(arguments.get("limit", 50))
        else:
            return handler.create_response(f"❌ Unknown monitoring tool: {name}")

    except MikrotikError as e:
        return handler.handle_error(e, f"monitoring operation '{name}'")
    except Exception as e:
        return handler.handle_error(e, f"monitoring operation '{name}'")
