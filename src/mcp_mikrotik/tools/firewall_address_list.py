"""Firewall Address List management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient

# Tool definitions
FIREWALL_ADDRESS_LIST_TOOLS = [
    Tool(
        name="get_address_lists",
        description="Get firewall address lists. Can filter by list name.",
        inputSchema={
            "type": "object",
            "properties": {
                "list_name": {
                    "type": "string",
                    "description": "Optional filter by list name"
                }
            }
        }
    ),
    Tool(
        name="add_address_list",
        description="Add an address to a firewall address list",
        inputSchema={
            "type": "object",
            "properties": {
                "list_name": {"type": "string", "description": "Name of the address list"},
                "address": {"type": "string", "description": "IP address or subnet (e.g., 192.168.1.10 or 10.0.0.0/8)"},
                "timeout": {"type": "string", "description": "Optional timeout (e.g., 1h, 30m, 1d)"},
                "comment": {"type": "string", "description": "Optional comment"}
            },
            "required": ["list_name", "address"]
        }
    ),
    Tool(
        name="delete_address_list",
        description="Delete an entry from firewall address list by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "entry_id": {"type": "string", "description": "Address list entry ID to delete (e.g., *A)"}
            },
            "required": ["entry_id"]
        }
    ),
    Tool(
        name="toggle_address_list",
        description="Enable or disable an address list entry",
        inputSchema={
            "type": "object",
            "properties": {
                "entry_id": {"type": "string", "description": "Address list entry ID to toggle (e.g., *A)"},
                "enable": {"type": "boolean", "description": "True to enable, False to disable", "default": True}
            },
            "required": ["entry_id"]
        }
    )
]


async def get_address_lists(client: MikrotikClient, list_name: Optional[str] = None) -> str:
    """
    Get firewall address lists.
    
    Args:
        client: Mikrotik client instance
        list_name: Optional filter by list name
        
    Returns:
        Formatted address list information
    """
    try:
        # Get address lists
        lists = await client.get("/ip/firewall/address-list")
        
        # Filter by list name if specified
        if list_name:
            lists = [l for l in lists if l.get("list") == list_name]
        
        if not lists:
            return f"No address lists found{f' for list {list_name}' if list_name else ''}."
        
        # Group by list name
        grouped = {}
        for item in lists:
            list_key = item.get("list", "unknown")
            if list_key not in grouped:
                grouped[list_key] = []
            grouped[list_key].append(item)
        
        # Format output
        output = [f"Address Lists ({len(lists)} entries in {len(grouped)} lists):\n"]
        
        for list_key, entries in grouped.items():
            output.append(f"List: {list_key} ({len(entries)} entries)")
            for entry in entries:
                entry_id = entry.get(".id", "N/A")
                address = entry.get("address", "N/A")
                timeout = entry.get("timeout", "")
                disabled = entry.get("disabled", "false")
                comment = entry.get("comment", "")
                
                status = "DISABLED" if disabled in ["true", True] else "ACTIVE"
                
                output.append(f"  ID: {entry_id} [{status}]")
                output.append(f"    Address: {address}")
                if timeout:
                    output.append(f"    Timeout: {timeout}")
                if comment:
                    output.append(f"    Comment: {comment}")
            output.append("")
        
        return "\n".join(output)
        
    except Exception as e:
        return f"Error getting address lists: {str(e)}"


async def add_address_list(
    client: MikrotikClient,
    list_name: str,
    address: str,
    timeout: Optional[str] = None,
    comment: Optional[str] = None
) -> str:
    """
    Add an address to a firewall address list.
    
    Args:
        client: Mikrotik client instance
        list_name: Name of the address list
        address: IP address or subnet (e.g., 192.168.1.10 or 10.0.0.0/8)
        timeout: Optional timeout (e.g., 1h, 30m, 1d)
        comment: Optional comment
        
    Returns:
        Success message with entry ID
    """
    try:
        data = {
            "list": list_name,
            "address": address
        }
        
        if timeout:
            data["timeout"] = timeout
        if comment:
            data["comment"] = comment
        
        result = await client.post("/ip/firewall/address-list/add", data)
        entry_id = result.get("ret", "unknown")
        
        return f"Address {address} added to list '{list_name}' with ID: {entry_id}"
        
    except Exception as e:
        return f"Error adding address to list: {str(e)}"


async def delete_address_list(client: MikrotikClient, entry_id: str) -> str:
    """
    Delete an entry from firewall address list by ID.
    
    Args:
        client: Mikrotik client instance
        entry_id: Address list entry ID to delete (e.g., "*A")
        
    Returns:
        Success or error message
    """
    try:
        await client.delete(f"/ip/firewall/address-list/{entry_id}")
        return f"Address list entry {entry_id} deleted successfully."
    except Exception as e:
        return f"Error deleting address list entry: {str(e)}"


async def toggle_address_list(client: MikrotikClient, entry_id: str, enable: bool = True) -> str:
    """
    Enable or disable an address list entry.
    
    Args:
        client: Mikrotik client instance
        entry_id: Address list entry ID to toggle (e.g., "*A")
        enable: True to enable, False to disable
        
    Returns:
        Success or error message
    """
    try:
        data = {"disabled": "false" if enable else "true"}
        await client.patch(f"/ip/firewall/address-list/{entry_id}", data)
        
        action = "enabled" if enable else "disabled"
        return f"Address list entry {entry_id} {action} successfully."
    except Exception as e:
        return f"Error toggling address list entry: {str(e)}"


async def handle_firewall_address_list_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle firewall address list tool calls."""
    from mcp.types import TextContent
    
    if name == "get_address_lists":
        result = await get_address_lists(client, arguments.get("list_name"))
        return [TextContent(type="text", text=result)]
    elif name == "add_address_list":
        result = await add_address_list(
            client,
            arguments["list_name"],
            arguments["address"],
            arguments.get("timeout"),
            arguments.get("comment")
        )
        return [TextContent(type="text", text=result)]
    elif name == "delete_address_list":
        result = await delete_address_list(client, arguments["entry_id"])
        return [TextContent(type="text", text=result)]
    elif name == "toggle_address_list":
        result = await toggle_address_list(client, arguments["entry_id"], arguments.get("enable", True))
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
