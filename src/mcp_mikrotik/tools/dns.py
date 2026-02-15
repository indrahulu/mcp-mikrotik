"""IP DNS management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient
from ..base_handler import BaseHandler

# Tool definitions
DNS_TOOLS = [
    Tool(
        name="get_dns_settings",
        description="Get DNS settings from Mikrotik router",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="update_dns_servers",
        description="Update DNS server configuration",
        inputSchema={
            "type": "object",
            "properties": {
                "servers": {"type": "string", "description": "DNS servers (comma-separated, e.g., 8.8.8.8,8.8.4.4)"},
                "allow_remote_requests": {"type": "boolean", "description": "Allow remote DNS requests"}
            },
            "required": ["servers"]
        }
    ),
    Tool(
        name="get_dns_cache",
        description="Get DNS cache entries. Can filter by domain name.",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Optional filter by domain name"}
            }
        }
    ),
    Tool(
        name="flush_dns_cache",
        description="Flush DNS cache",
        inputSchema={"type": "object", "properties": {}}
    )
]


class DNSHandler(BaseHandler):
    """Handler for DNS operations."""
    
    async def get_dns_settings(self) -> str:
        """
        Get DNS settings from Mikrotik router.
        
        Returns:
            Formatted DNS settings information
        """
        try:
            dns = await self.client.get("/ip/dns")
            
            if not dns:
                return "No DNS settings found."
            
            # DNS returns a single object, not a list
            settings = dns[0] if isinstance(dns, list) else dns
            
            output = ["DNS Settings:\n"]
            output.append(f"  Static Servers: {self.safe_get(settings, 'servers', 'none')}")
            output.append(f"  Dynamic Servers: {self.safe_get(settings, 'dynamic-servers', 'none')}")
            output.append(f"  Allow Remote Requests: {self.safe_get(settings, 'allow-remote-requests', 'false')}")
            output.append(f"  Cache Size: {self.safe_get(settings, 'cache-size')} KiB")
            output.append(f"  Cache Used: {self.safe_get(settings, 'cache-used')} KiB")
            output.append(f"  Cache Max TTL: {self.safe_get(settings, 'cache-max-ttl')}")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Error getting DNS settings: {str(e)}"
    
    async def update_dns_servers(self, servers: str, allow_remote_requests: Optional[bool] = None) -> str:
        """
        Update DNS server configuration.
        
        Args:
            servers: DNS servers (comma-separated, e.g., "8.8.8.8,8.8.4.4")
            allow_remote_requests: Allow remote DNS requests (True/False)
            
        Returns:
            Success or error message
        """
        try:
            data = {"servers": servers}
            
            if allow_remote_requests is not None:
                data["allow-remote-requests"] = "yes" if allow_remote_requests else "no"
            
            # Use set_config for singleton resource
            await self.client.set_config("/ip/dns", data)
            
            return f"DNS servers updated successfully to: {servers}"
            
        except Exception as e:
            return f"Error updating DNS servers: {str(e)}"
    
    async def get_dns_cache(self, name: Optional[str] = None) -> str:
        """
        Get DNS cache entries.
        
        Args:
            name: Optional filter by domain name
            
        Returns:
            Formatted DNS cache information
        """
        try:
            cache = await self.client.get("/ip/dns/cache")
            
            if name:
                cache = [c for c in cache if name.lower() in c.get("name", "").lower()]
            
            if not cache:
                return f"No DNS cache entries found{f' for name {name}' if name else ''}."
            
            output = [f"DNS Cache ({len(cache)} entries):\n"]
            
            for entry in cache[:50]:  # Limit to 50 entries
                entry_name = self.safe_get(entry, "name")
                entry_type = self.safe_get(entry, "type")
                data = entry.get("data", entry.get("address", "N/A"))
                ttl = self.safe_get(entry, "ttl")
                static = entry.get("static", "false")
                
                cache_type = "STATIC" if static in ["true", True] else "DYNAMIC"
                
                output.append(f"Name: {entry_name} [{cache_type}]")
                output.append(f"  Type: {entry_type}")
                output.append(f"  Data: {data}")
                output.append(f"  TTL: {ttl}")
                output.append("")
            
            if len(cache) > 50:
                output.append(f"... and {len(cache) - 50} more entries")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Error getting DNS cache: {str(e)}"
    
    async def flush_dns_cache(self) -> str:
        """
        Flush DNS cache.
        
        Returns:
            Success or error message
        """
        try:
            await self.client.post("/ip/dns/cache/flush", {})
            return "DNS cache flushed successfully."
        except Exception as e:
            return f"Error flushing DNS cache: {str(e)}"


async def get_dns_settings(client: MikrotikClient) -> str:
    """
    Get DNS settings from Mikrotik router.
    
    Args:
        client: Mikrotik client instance
        
    Returns:
        Formatted DNS settings information
    """
    handler = DNSHandler(client)
    return await handler.get_dns_settings()


async def update_dns_servers(
    client: MikrotikClient,
    servers: str,
    allow_remote_requests: Optional[bool] = None
) -> str:
    """
    Update DNS server configuration.
    
    Args:
        client: Mikrotik client instance
        servers: DNS servers (comma-separated, e.g., "8.8.8.8,8.8.4.4")
        allow_remote_requests: Allow remote DNS requests (True/False)
        
    Returns:
        Success or error message
    """
    handler = DNSHandler(client)
    return await handler.update_dns_servers(servers, allow_remote_requests)


async def get_dns_cache(client: MikrotikClient, name: Optional[str] = None) -> str:
    """
    Get DNS cache entries.
    
    Args:
        client: Mikrotik client instance
        name: Optional filter by domain name
        
    Returns:
        Formatted DNS cache information
    """
    handler = DNSHandler(client)
    return await handler.get_dns_cache(name)


async def flush_dns_cache(client: MikrotikClient) -> str:
    """
    Flush DNS cache.
    
    Args:
        client: Mikrotik client instance
        
    Returns:
        Success or error message
    """
    handler = DNSHandler(client)
    return await handler.flush_dns_cache()


async def handle_dns_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle DNS tool calls."""
    from mcp.types import TextContent
    handler = DNSHandler(client)
    
    if name == "get_dns_settings":
        result = await handler.get_dns_settings()
        return [TextContent(type="text", text=result)]
    elif name == "update_dns_servers":
        result = await handler.update_dns_servers(
            arguments["servers"],
            arguments.get("allow_remote_requests")
        )
        return [TextContent(type="text", text=result)]
    elif name == "get_dns_cache":
        result = await handler.get_dns_cache(arguments.get("name"))
        return [TextContent(type="text", text=result)]
    elif name == "flush_dns_cache":
        result = await handler.flush_dns_cache()
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
