"""DHCP advanced management tools for Mikrotik RouterOS."""

from typing import Any
from mcp.types import Tool, TextContent
from ..base_handler import BaseHandler


# Tool definitions
DHCP_TOOLS = [
    Tool(
        name="get_dhcp_server",
        description="Get DHCP server configuration",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="add_dhcp_lease",
        description="Add a static DHCP lease",
        inputSchema={
            "type": "object",
            "properties": {
                "address": {
                    "type": "string",
                    "description": "IP address to assign"
                },
                "mac_address": {
                    "type": "string",
                    "description": "MAC address of the client"
                },
                "server": {
                    "type": "string",
                    "description": "DHCP server name (default: dhcp1)"
                },
                "comment": {
                    "type": "string",
                    "description": "Optional comment/description"
                }
            },
            "required": ["address", "mac_address"]
        }
    ),
    Tool(
        name="remove_dhcp_lease",
        description="Remove a DHCP lease by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "lease_id": {
                    "type": "string",
                    "description": "The .id of the lease to remove"
                }
            },
            "required": ["lease_id"]
        }
    ),
]


class DHCPHandler(BaseHandler):
    """Handler for DHCP operations."""
    
    def format_dhcp_servers(self, servers: list) -> str:
        """Format DHCP server list."""
        lines = ["📡 **DHCP Servers**\n"]
        
        if not servers:
            lines.append("No DHCP servers configured")
            return "\n".join(lines)
        
        for server in servers:
            name = self.safe_get(server, 'name')
            interface = self.safe_get(server, 'interface')
            address_pool = self.safe_get(server, 'address-pool')
            disabled = server.get('disabled', False)
            
            status = self.format_status_icon(disabled=disabled)
            lines.append(f"{status} **{name}**")
            lines.append(f"   Interface: {interface}")
            lines.append(f"   Address Pool: {address_pool}")
            
            if server.get('lease-time'):
                lines.append(f"   Lease Time: {server.get('lease-time')}")
            
            lines.append("")
        
        return "\n".join(lines)
    
    async def get_dhcp_server(self) -> list[TextContent]:
        """Get DHCP server configuration."""
        result = await self.client.get("ip/dhcp-server")
        return self.create_response(self.format_dhcp_servers(result))
    
    async def add_dhcp_lease(self, address: str, mac_address: str, 
                           server: str = "dhcp1", comment: str = None) -> list[TextContent]:
        """Add a static DHCP lease."""
        lease_data = {
            "address": address,
            "mac-address": mac_address,
            "server": server
        }
        
        if comment:
            lease_data["comment"] = comment
        
        result = await self.client.post("ip/dhcp-server/lease/add", lease_data)
        message = f"Static DHCP lease added successfully!\n\nIP: {address}\nMAC: {mac_address}\nLease ID: {result.get('ret', 'N/A')}"
        return self.success_message(message)
    
    async def remove_dhcp_lease(self, lease_id: str) -> list[TextContent]:
        """Remove a DHCP lease by ID."""
        await self.client.delete(f"ip/dhcp-server/lease/{lease_id}")
        return self.success_message(f"DHCP lease {lease_id} removed successfully!")


def format_dhcp_servers(servers: list) -> str:
    """Format DHCP server list."""
    from ..mikrotik_client import MikrotikClient
    # Note: This is a compatibility wrapper, actual formatting done in DHCPHandler
    handler = DHCPHandler(MikrotikClient("", "", 0))  # Dummy client for formatting only
    return handler.format_dhcp_servers(servers)


async def handle_dhcp_tool(name: str, arguments: Any, client) -> list[TextContent]:
    """Handle DHCP management tool calls."""
    handler = DHCPHandler(client)
    
    if name == "get_dhcp_server":
        return await handler.get_dhcp_server()
    
    elif name == "add_dhcp_lease":
        return await handler.add_dhcp_lease(
            address=arguments["address"],
            mac_address=arguments["mac_address"],
            server=arguments.get("server", "dhcp1"),
            comment=arguments.get("comment")
        )
    
    elif name == "remove_dhcp_lease":
        return await handler.remove_dhcp_lease(arguments["lease_id"])
    
    else:
        return handler.create_response(f"❌ Unknown DHCP tool: {name}")
