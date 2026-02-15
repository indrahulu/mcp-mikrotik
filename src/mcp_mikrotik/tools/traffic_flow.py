"""Traffic Flow (NetFlow/IPFIX) management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient

# Tool definitions
TRAFFIC_FLOW_TOOLS = [
    Tool(
        name="get_traffic_flow",
        description="Get Traffic Flow (NetFlow) configuration",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="get_traffic_flow_targets",
        description="Get Traffic Flow target (collector) configuration",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="update_traffic_flow",
        description="Update Traffic Flow configuration",
        inputSchema={
            "type": "object",
            "properties": {
                "enabled": {"type": "boolean", "description": "Enable traffic flow", "default": True},
                "interfaces": {"type": "string", "description": "Interfaces to monitor (comma-separated or 'all')", "default": "all"}
            }
        }
    ),
    Tool(
        name="add_traffic_flow_target",
        description="Add a Traffic Flow target (collector)",
        inputSchema={
            "type": "object",
            "properties": {
                "address": {"type": "string", "description": "Collector IP address"},
                "port": {"type": "integer", "description": "Collector port", "default": 2055},
                "version": {"type": "string", "description": "NetFlow version (5, 9, or ipfix)", "default": "9"}
            },
            "required": ["address"]
        }
    ),
    Tool(
        name="delete_traffic_flow_target",
        description="Delete a Traffic Flow target by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "target_id": {"type": "string", "description": "Target ID to delete (e.g., *A)"}
            },
            "required": ["target_id"]
        }
    )
]


async def get_traffic_flow(client: MikrotikClient) -> str:
    """
    Get Traffic Flow (NetFlow) configuration.
    
    Args:
        client: Mikrotik client instance
        
    Returns:
        Formatted traffic flow information
    """
    try:
        flow = await client.get("/ip/traffic-flow")
        
        if not flow:
            return "No traffic flow configuration found."
        
        settings = flow[0] if isinstance(flow, list) else flow
        
        enabled = settings.get("enabled", "false")
        interfaces = settings.get("interfaces", "all")
        cache_entries = settings.get("cache-entries", "N/A")
        active_flow_timeout = settings.get("active-flow-timeout", "N/A")
        inactive_flow_timeout = settings.get("inactive-flow-timeout", "N/A")
        
        status = "ENABLED" if enabled in ["true", True] else "DISABLED"
        
        output = [f"Traffic Flow [{status}]:\n"]
        output.append(f"  Interfaces: {interfaces}")
        output.append(f"  Cache Entries: {cache_entries}")
        output.append(f"  Active Flow Timeout: {active_flow_timeout}")
        output.append(f"  Inactive Flow Timeout: {inactive_flow_timeout}")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting traffic flow: {str(e)}"


async def get_traffic_flow_targets(client: MikrotikClient) -> str:
    """
    Get Traffic Flow target (collector) configuration.
    
    Args:
        client: Mikrotik client instance
        
    Returns:
        Formatted traffic flow target information
    """
    try:
        targets = await client.get("/ip/traffic-flow/target")
        
        if not targets:
            return "No traffic flow targets configured."
        
        output = [f"Traffic Flow Targets ({len(targets)}):\n"]
        
        for target in targets:
            target_id = target.get(".id", "N/A")
            address = target.get("address", "N/A")
            port = target.get("port", "N/A")
            version = target.get("version", "N/A")
            disabled = target.get("disabled", "false")
            
            status = "DISABLED" if disabled in ["true", True] else "ACTIVE"
            
            output.append(f"Target ID: {target_id} [{status}]")
            output.append(f"  Address: {address}:{port}")
            output.append(f"  Version: {version}")
            output.append("")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting traffic flow targets: {str(e)}"


async def update_traffic_flow(
    client: MikrotikClient,
    enabled: bool = True,
    interfaces: str = "all"
) -> str:
    """
    Update Traffic Flow configuration.
    
    Args:
        client: Mikrotik client instance
        enabled: Enable traffic flow
        interfaces: Interfaces to monitor (comma-separated or "all")
        
    Returns:
        Success or error message
    """
    try:
        data = {
            "enabled": "yes" if enabled else "no",
            "interfaces": interfaces
        }
        
        # Use set_config for singleton resource
        await client.set_config("/ip/traffic-flow", data)
        
        return f"Traffic flow updated: enabled={enabled}, interfaces={interfaces}"
        
    except Exception as e:
        return f"Error updating traffic flow: {str(e)}"


async def add_traffic_flow_target(
    client: MikrotikClient,
    address: str,
    port: int = 2055,
    version: str = "9"
) -> str:
    """
    Add a Traffic Flow target (collector).
    
    Args:
        client: Mikrotik client instance
        address: Collector IP address
        port: Collector port (default: 2055)
        version: NetFlow version (5, 9, or ipfix)
        
    Returns:
        Success message with target ID
    """
    try:
        data = {
            "dst-address": address,
            "port": str(port),
            "version": version
        }
        
        result = await client.post("/ip/traffic-flow/target/add", data)
        target_id = result.get("ret", "unknown")
        
        return f"Traffic flow target added successfully with ID: {target_id}"
        
    except Exception as e:
        return f"Error adding traffic flow target: {str(e)}"


async def delete_traffic_flow_target(client: MikrotikClient, target_id: str) -> str:
    """
    Delete a Traffic Flow target by ID.
    
    Args:
        client: Mikrotik client instance
        target_id: Target ID to delete (e.g., "*A")
        
    Returns:
        Success or error message
    """
    try:
        await client.delete(f"/ip/traffic-flow/target/{target_id}")
        return f"Traffic flow target {target_id} deleted successfully."
    except Exception as e:
        return f"Error deleting traffic flow target: {str(e)}"


async def handle_traffic_flow_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle traffic flow tool calls."""
    from mcp.types import TextContent
    
    if name == "get_traffic_flow":
        result = await get_traffic_flow(client)
        return [TextContent(type="text", text=result)]
    elif name == "get_traffic_flow_targets":
        result = await get_traffic_flow_targets(client)
        return [TextContent(type="text", text=result)]
    elif name == "update_traffic_flow":
        result = await update_traffic_flow(
            client,
            arguments.get("enabled", True),
            arguments.get("interfaces", "all")
        )
        return [TextContent(type="text", text=result)]
    elif name == "add_traffic_flow_target":
        result = await add_traffic_flow_target(
            client,
            arguments["address"],
            arguments.get("port", 2055),
            arguments.get("version", "9")
        )
        return [TextContent(type="text", text=result)]
    elif name == "delete_traffic_flow_target":
        result = await delete_traffic_flow_target(client, arguments["target_id"])
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
