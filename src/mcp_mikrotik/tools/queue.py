"""Queue management tools for Mikrotik RouterOS."""

from typing import Any, List, Dict
from mcp.types import Tool, TextContent

from ..validators import Validator
from ..constants import Endpoint
from ..exceptions import ValidationError


# Tool definitions
QUEUE_TOOLS = [
    Tool(
        name="get_simple_queues",
        description="Get list of simple queues (bandwidth limits)",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="add_simple_queue",
        description="Add a new simple queue for bandwidth management",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Queue name/identifier"
                },
                "target": {
                    "type": "string",
                    "description": "Target IP address or subnet (e.g., 192.168.1.100/32)"
                },
                "max_limit": {
                    "type": "string",
                    "description": "Max upload/download limit (e.g., '10M/10M' for 10Mbps)"
                },
                "comment": {
                    "type": "string",
                    "description": "Optional comment/description"
                }
            },
            "required": ["name", "target", "max_limit"]
        }
    ),
    Tool(
        name="delete_simple_queue",
        description="Delete a simple queue by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "queue_id": {
                    "type": "string",
                    "description": "The .id of the queue to delete"
                }
            },
            "required": ["queue_id"]
        }
    ),
]


def format_queues(queues: List[Dict[str, Any]]) -> str:
    """Format queue list."""
    lines = ["🚦 **Simple Queues**\n"]
    
    if not queues:
        lines.append("No queues configured")
        return "\n".join(lines)
    
    for queue in queues:
        name = queue.get('name', 'N/A')
        target = queue.get('target', 'N/A')
        max_limit = queue.get('max-limit', 'N/A')
        disabled = queue.get('disabled', False)
        
        status = "🔴" if disabled else "🟢"
        lines.append(f"{status} **{name}**")
        lines.append(f"   Target: {target}")
        lines.append(f"   Max Limit: {max_limit}")
        
        if queue.get('comment'):
            lines.append(f"   💬 {queue.get('comment')}")
        
        # Show statistics if available
        if queue.get('bytes'):
            lines.append(f"   📊 Bytes: {queue.get('bytes')}")
        if queue.get('packets'):
            lines.append(f"   📦 Packets: {queue.get('packets')}")
        
        lines.append("")
    
    return "\n".join(lines)


async def handle_queue_tool(name: str, arguments: Any, client) -> List[TextContent]:
    """Handle queue management tool calls with validation and proper error handling."""

    try:
        if name == "get_simple_queues":
            # Use constant for endpoint
            result = await client.get(Endpoint.QUEUE_SIMPLE)
            return [TextContent(
                type="text",
                text=format_queues(result)
            )]

        elif name == "add_simple_queue":
            # Validate target IP address
            target = Validator.validate_ip_address(arguments["target"])
            name_val = Validator.sanitize_string(arguments["name"])

            # Build queue data
            queue_data = {
                "name": name_val,
                "target": target,
                "max-limit": arguments["max_limit"]
            }

            if "comment" in arguments and arguments["comment"]:
                queue_data["comment"] = Validator.sanitize_string(arguments["comment"])

            # Use constant for endpoint
            result = await client.post(f"{Endpoint.QUEUE_SIMPLE}/add", queue_data)
            return [TextContent(
                type="text",
                text=f"✅ Simple queue created successfully!\n\nName: {name_val}\nTarget: {target}\nMax Limit: {arguments['max_limit']}\nQueue ID: {result.get('ret', 'N/A')}"
            )]

        elif name == "delete_simple_queue":
            queue_id = arguments["queue_id"]
            # Use constant for endpoint
            await client.delete(f"{Endpoint.QUEUE_SIMPLE}/{queue_id}")
            return [TextContent(
                type="text",
                text=f"✅ Queue {queue_id} deleted successfully!"
            )]

        else:
            return [TextContent(
                type="text",
                text=f"❌ Unknown queue tool: {name}"
            )]

    except ValidationError as e:
        return [TextContent(
            type="text",
            text=f"❌ Validation Error: {str(e)}"
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"❌ Error in {name}: {str(e)}"
        )]
