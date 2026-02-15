"""Firewall Layer 7 Protocol management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient

# Tool definitions
LAYER7_TOOLS = [
    Tool(
        name="get_layer7_protocols",
        description="Get Layer 7 protocol definitions (application-layer protocol matching)",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="add_layer7_protocol",
        description="Add a new Layer 7 protocol definition using regex",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Protocol name"},
                "regexp": {"type": "string", "description": "Regular expression to match packet data"},
                "comment": {"type": "string", "description": "Optional comment"}
            },
            "required": ["name", "regexp"]
        }
    ),
    Tool(
        name="delete_layer7_protocol",
        description="Delete a Layer 7 protocol by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "protocol_id": {"type": "string", "description": "Protocol ID to delete (e.g., *A)"}
            },
            "required": ["protocol_id"]
        }
    )
]


async def get_layer7_protocols(client: MikrotikClient) -> str:
    """
    Get Layer 7 protocol definitions.
    
    Args:
        client: Mikrotik client instance
        
    Returns:
        Formatted Layer 7 protocol information
    """
    try:
        protocols = await client.get("/ip/firewall/layer7-protocol")
        
        if not protocols:
            return "No Layer 7 protocols defined."
        
        output = [f"Layer 7 Protocols ({len(protocols)}):\n"]
        
        for proto in protocols:
            proto_id = proto.get(".id", "N/A")
            name = proto.get("name", "N/A")
            regexp = proto.get("regexp", "N/A")
            comment = proto.get("comment", "")
            
            output.append(f"Protocol: {name}")
            output.append(f"  ID: {proto_id}")
            output.append(f"  Regexp: {regexp}")
            if comment:
                output.append(f"  Comment: {comment}")
            output.append("")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting Layer 7 protocols: {str(e)}"


async def add_layer7_protocol(
    client: MikrotikClient,
    name: str,
    regexp: str,
    comment: Optional[str] = None
) -> str:
    """
    Add a new Layer 7 protocol definition.
    
    Layer 7 protocols use regular expressions to match packet data.
    Useful for detecting and filtering application-layer protocols.
    
    Args:
        client: Mikrotik client instance
        name: Protocol name
        regexp: Regular expression to match packet data
        comment: Optional comment
        
    Returns:
        Success message with protocol ID
    """
    try:
        data = {
            "name": name,
            "regexp": regexp
        }
        
        if comment:
            data["comment"] = comment
        
        result = await client.post("/ip/firewall/layer7-protocol/add", data)
        proto_id = result.get("ret", "unknown")
        
        return f"Layer 7 protocol '{name}' added successfully with ID: {proto_id}"
        
    except Exception as e:
        return f"Error adding Layer 7 protocol: {str(e)}"


async def delete_layer7_protocol(client: MikrotikClient, protocol_id: str) -> str:
    """
    Delete a Layer 7 protocol by ID.
    
    Args:
        client: Mikrotik client instance
        protocol_id: Protocol ID to delete (e.g., "*A")
        
    Returns:
        Success or error message
    """
    try:
        await client.delete(f"/ip/firewall/layer7-protocol/{protocol_id}")
        return f"Layer 7 protocol {protocol_id} deleted successfully."
    except Exception as e:
        return f"Error deleting Layer 7 protocol: {str(e)}"


async def handle_layer7_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle Layer 7 protocol tool calls."""
    from mcp.types import TextContent
    
    if name == "get_layer7_protocols":
        result = await get_layer7_protocols(client)
        return [TextContent(type="text", text=result)]
    elif name == "add_layer7_protocol":
        result = await add_layer7_protocol(
            client,
            arguments["name"],
            arguments["regexp"],
            arguments.get("comment")
        )
        return [TextContent(type="text", text=result)]
    elif name == "delete_layer7_protocol":
        result = await delete_layer7_protocol(client, arguments["protocol_id"])
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
