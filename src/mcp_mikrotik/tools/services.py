"""IP Services management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient
from ..base_handler import BaseHandler

# Tool definitions
SERVICES_TOOLS = [
    Tool(
        name="get_ip_services",
        description="Get IP services configuration (telnet, ssh, www, api, etc)",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="toggle_service",
        description="Enable or disable an IP service",
        inputSchema={
            "type": "object",
            "properties": {
                "service_id": {"type": "string", "description": "Service ID to toggle (e.g., *0)"},
                "enable": {"type": "boolean", "description": "True to enable, False to disable", "default": True}
            },
            "required": ["service_id"]
        }
    ),
    Tool(
        name="update_service_port",
        description="Update IP service port and optional address restriction",
        inputSchema={
            "type": "object",
            "properties": {
                "service_id": {"type": "string", "description": "Service ID to update (e.g., *0)"},
                "port": {"type": "integer", "description": "New port number"},
                "address": {"type": "string", "description": "Optional IP address restriction (e.g., 192.168.1.0/24)"}
            },
            "required": ["service_id", "port"]
        }
    )
]


class ServicesHandler(BaseHandler):
    """Handler for IP services operations."""
    
    async def get_ip_services(self) -> str:
        """
        Get IP services configuration (telnet, ssh, www, api, etc).
        
        Returns:
            Formatted IP services information
        """
        try:
            services = await self.client.get("/ip/service")
            
            if not services:
                return "No IP services found."
            
            output = [f"IP Services ({len(services)}):\n"]
            
            for svc in services:
                svc_id = self.safe_get(svc, ".id")
                name = self.safe_get(svc, "name")
                port = self.safe_get(svc, "port")
                disabled = svc.get("disabled", "false")
                address = svc.get("address", "any")
                certificate = svc.get("certificate", "none")
                
                status = "DISABLED" if disabled in ["true", True] else "ENABLED"
                
                output.append(f"Service: {name} [{status}]")
                output.append(f"  ID: {svc_id}")
                output.append(f"  Port: {port}")
                output.append(f"  Address: {address}")
                if certificate != "none":
                    output.append(f"  Certificate: {certificate}")
                output.append("")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Error getting IP services: {str(e)}"
    
    async def toggle_service(self, service_id: str, enable: bool = True) -> str:
        """
        Enable or disable an IP service.
        
        Args:
            service_id: Service ID to toggle (e.g., "*0")
            enable: True to enable, False to disable
            
        Returns:
            Success or error message
        """
        try:
            data = {"disabled": "false" if enable else "true"}
            await self.client.patch(f"/ip/service/{service_id}", data)
            
            action = "enabled" if enable else "disabled"
            return f"Service {service_id} {action} successfully."
        except Exception as e:
            return f"Error toggling service: {str(e)}"
    
    async def update_service_port(self, service_id: str, port: int, 
                                 address: Optional[str] = None) -> str:
        """
        Update IP service port and optional address restriction.
        
        Args:
            service_id: Service ID to update (e.g., "*0")
            port: New port number
            address: Optional IP address restriction (e.g., "192.168.1.0/24")
            
        Returns:
            Success or error message
        """
        try:
            data = {"port": str(port)}
            
            if address:
                data["address"] = address
            
            await self.client.patch(f"/ip/service/{service_id}", data)
            
            return f"Service {service_id} updated: port={port}" + (f", address={address}" if address else "")
            
        except Exception as e:
            return f"Error updating service: {str(e)}"


async def get_ip_services(client: MikrotikClient) -> str:
    """Get IP services configuration."""
    handler = ServicesHandler(client)
    return await handler.get_ip_services()


async def toggle_service(client: MikrotikClient, service_id: str, enable: bool = True) -> str:
    """Enable or disable an IP service."""
    handler = ServicesHandler(client)
    return await handler.toggle_service(service_id, enable)


async def update_service_port(client: MikrotikClient, service_id: str, port: int, 
                             address: Optional[str] = None) -> str:
    """Update IP service port and optional address restriction."""
    handler = ServicesHandler(client)
    return await handler.update_service_port(service_id, port, address)


async def handle_services_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle IP services tool calls."""
    from mcp.types import TextContent
    handler = ServicesHandler(client)
    
    if name == "get_ip_services":
        result = await handler.get_ip_services()
        return [TextContent(type="text", text=result)]
    elif name == "toggle_service":
        result = await handler.toggle_service(arguments["service_id"], arguments.get("enable", True))
        return [TextContent(type="text", text=result)]
    elif name == "update_service_port":
        result = await handler.update_service_port(arguments["service_id"], arguments["port"], arguments.get("address"))
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
