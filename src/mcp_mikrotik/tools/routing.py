"""Routing management tools for Mikrotik RouterOS."""

from typing import Any, List
from mcp.types import Tool, TextContent

from .formatters import format_routes
from ..validators import Validator
from ..constants import Endpoint
from ..exceptions import ValidationError


# Tool definitions
ROUTING_TOOLS = [
    Tool(
        name="get_routes",
        description="Get routing table entries",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="add_static_route",
        description="Add a new static route",
        inputSchema={
            "type": "object",
            "properties": {
                "dst_address": {
                    "type": "string",
                    "description": "Destination network in CIDR notation (e.g., 192.168.1.0/24)"
                },
                "gateway": {
                    "type": "string",
                    "description": "Gateway IP address or interface name"
                },
                "distance": {
                    "type": "number",
                    "description": "Route distance/metric (default: 1)"
                },
                "comment": {
                    "type": "string",
                    "description": "Optional comment for the route"
                }
            },
            "required": ["dst_address", "gateway"]
        }
    ),
    Tool(
        name="delete_route",
        description="Delete a static route by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "route_id": {
                    "type": "string",
                    "description": "The .id of the route to delete"
                }
            },
            "required": ["route_id"]
        }
    ),
]


async def handle_routing_tool(name: str, arguments: Any, client) -> List[TextContent]:
    """Handle routing tool calls with validation and proper error handling."""

    try:
        if name == "get_routes":
            result = await client.get_routes()
            return [TextContent(
                type="text",
                text=format_routes(result)
            )]

        elif name == "add_static_route":
            # Validate destination address
            dst_address = Validator.validate_ip_address(arguments["dst_address"])
            gateway = arguments["gateway"]

            # Validate gateway if it's an IP (not an interface name)
            if not gateway.isalpha():
                gateway = Validator.validate_ip_address(gateway)

            # Build route data
            route_data = {
                "dst-address": dst_address,
                "gateway": gateway
            }

            # Add optional fields
            if "distance" in arguments:
                route_data["distance"] = str(arguments["distance"])
            if "comment" in arguments and arguments["comment"]:
                route_data["comment"] = Validator.sanitize_string(arguments["comment"])

            # Use constant for endpoint
            result = await client.post(f"{Endpoint.IP_ROUTE}/add", route_data)
            return [TextContent(
                type="text",
                text=f"✅ Static route added successfully!\n\nRoute ID: {result.get('ret', 'N/A')}\nDestination: {dst_address}\nGateway: {gateway}"
            )]

        elif name == "delete_route":
            route_id = arguments["route_id"]
            # Use constant for endpoint
            await client.delete(f"{Endpoint.IP_ROUTE}/{route_id}")
            return [TextContent(
                type="text",
                text=f"✅ Route {route_id} deleted successfully!"
            )]

        else:
            return [TextContent(
                type="text",
                text=f"❌ Unknown routing tool: {name}"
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
