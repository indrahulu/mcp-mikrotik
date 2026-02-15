"""User management tools for Mikrotik RouterOS."""

from typing import Any
from mcp.types import Tool, TextContent
from ..base_handler import BaseHandler


# Tool definitions
USER_TOOLS = [
    Tool(
        name="list_users",
        description="List all user accounts on the router",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="add_user",
        description="Add a new user account",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Username for the new account"
                },
                "password": {
                    "type": "string",
                    "description": "Password for the new account"
                },
                "group": {
                    "type": "string",
                    "description": "User group (default: read)",
                    "enum": ["full", "write", "read"]
                },
                "comment": {
                    "type": "string",
                    "description": "Optional comment/description"
                }
            },
            "required": ["name", "password"]
        }
    ),
    Tool(
        name="delete_user",
        description="Delete a user account by name",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Username to delete"
                }
            },
            "required": ["name"]
        }
    ),
]


class UserHandler(BaseHandler):
    """Handler for user management operations."""
    
    def format_users(self, users: list) -> str:
        """Format user list."""
        lines = ["👥 **User Accounts**\n"]
        
        for user in users:
            name = self.safe_get(user, 'name')
            group = self.safe_get(user, 'group')
            disabled = user.get('disabled', False)
            
            status = self.format_status_icon(disabled=disabled)
            lines.append(f"{status} **{name}**")
            lines.append(f"   Group: {group}")
            
            if user.get('comment'):
                lines.append(f"   💬 {user.get('comment')}")
            
            lines.append("")
        
        return "\n".join(lines)
    
    async def list_users(self) -> list[TextContent]:
        """List all user accounts."""
        result = await self.client.get("user")
        return self.create_response(self.format_users(result))
    
    async def add_user(self, name: str, password: str, group: str = "read", 
                      comment: str = None) -> list[TextContent]:
        """Add a new user account."""
        user_data = {
            "name": name,
            "password": password,
            "group": group
        }
        
        if comment:
            user_data["comment"] = comment
        
        result = await self.client.post("user/add", user_data)
        message = f"User created successfully!\n\nUsername: {name}\nGroup: {group}\nUser ID: {result.get('ret', 'N/A')}"
        return self.success_message(message)
    
    async def delete_user(self, name: str) -> list[TextContent]:
        """Delete a user account by name."""
        # Find user by name
        users = await self.client.get("user")
        user = next((u for u in users if u.get('name') == name), None)
        
        if not user:
            return self.create_response(f"❌ User '{name}' not found")
        
        user_id = user.get('.id')
        await self.client.delete(f"user/{user_id}")
        
        return self.success_message(f"User '{name}' deleted successfully!")


def format_users(users: list) -> str:
    """Format user list."""
    from ..mikrotik_client import MikrotikClient
    handler = UserHandler(MikrotikClient("", "", 0))
    return handler.format_users(users)


async def handle_user_tool(name: str, arguments: Any, client) -> list[TextContent]:
    """Handle user management tool calls."""
    handler = UserHandler(client)
    
    if name == "list_users":
        return await handler.list_users()
    elif name == "add_user":
        return await handler.add_user(
            name=arguments["name"],
            password=arguments["password"],
            group=arguments.get("group", "read"),
            comment=arguments.get("comment")
        )
    elif name == "delete_user":
        return await handler.delete_user(arguments["name"])
    else:
        return handler.create_response(f"❌ Unknown user management tool: {name}")
