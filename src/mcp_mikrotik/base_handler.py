"""Base handler class with common functionality for all tool handlers."""

from typing import List, Optional, Dict, Any, Callable, Awaitable, Tuple
from mcp.types import TextContent
from .mikrotik_client import MikrotikClient


class BaseHandler:
    """Base class for tool handlers with common functionality."""
    
    def __init__(self, client: MikrotikClient):
        """
        Initialize base handler.
        
        Args:
            client: MikrotikClient instance for API calls
        """
        self.client = client
    
    def handle_error(self, error: Exception, operation: str = "operation") -> List[TextContent]:
        """
        Standardized error handling with consistent formatting.
        
        Args:
            error: The exception that occurred
            operation: Description of the operation that failed
            
        Returns:
            List containing error message as TextContent
        """
        error_msg = f"❌ Error during {operation}: {str(error)}"
        return [TextContent(type="text", text=error_msg)]
    
    def create_response(self, content: str) -> List[TextContent]:
        """
        Create standardized MCP response.
        
        Args:
            content: The response content to send
            
        Returns:
            List containing content as TextContent
        """
        return [TextContent(type="text", text=content)]
    
    def success_message(self, message: str) -> List[TextContent]:
        """
        Create success message with emoji.
        
        Args:
            message: Success message to send
            
        Returns:
            List containing formatted success message
        """
        return self.create_response(f"✅ {message}")
    
    def format_table_row(self, data: Dict[str, Any], fields: List[str]) -> str:
        """
        Format a single table row from dict data.
        
        Args:
            data: Dictionary containing the data
            fields: List of field keys to include
            
        Returns:
            Formatted string for the row
        """
        values = [str(data.get(field, "N/A")) for field in fields]
        return " | ".join(values)
    
    def format_list(
        self,
        items: List[Dict[str, Any]],
        title: str,
        empty_message: str = "No items found",
        max_items: Optional[int] = None
    ) -> str:
        """
        Format a list of items with title and optional limit.
        
        Args:
            items: List of items to format
            title: Title for the list
            empty_message: Message to show when list is empty
            max_items: Optional limit on number of items to show
            
        Returns:
            Formatted string representation
        """
        if not items:
            return empty_message
        
        output = [f"{title}\n"]
        
        display_items = items[:max_items] if max_items else items
        
        for item in display_items:
            output.append(str(item))
        
        if max_items and len(items) > max_items:
            output.append(f"\n... and {len(items) - max_items} more items")
        
        return "\n".join(output)
    
    def format_key_value(self, data: Dict[str, Any], indent: str = "  ") -> str:
        """
        Format dictionary as key-value pairs.
        
        Args:
            data: Dictionary to format
            indent: Indentation string for each line
            
        Returns:
            Formatted key-value string
        """
        lines = []
        for key, value in data.items():
            formatted_key = key.replace("-", " ").replace("_", " ").title()
            lines.append(f"{indent}{formatted_key}: {value}")
        return "\n".join(lines)
    
    def safe_get(self, data: Dict[str, Any], key: str, default: str = "N/A") -> str:
        """
        Safely get value from dict with default.
        
        Args:
            data: Dictionary to get value from
            key: Key to retrieve
            default: Default value if key not found
            
        Returns:
            Value from dict or default
        """
        value = data.get(key, default)
        return str(value) if value is not None else default
    
    async def safe_api_call(
        self,
        operation: str,
        api_func: Callable[..., Awaitable[Any]],
        *args: Any,
        **kwargs: Any
    ) -> Tuple[bool, Any]:
        """
        Safely execute API call with error handling.

        Args:
            operation: Description of the operation
            api_func: Async function to call
            *args: Positional arguments for api_func
            **kwargs: Keyword arguments for api_func

        Returns:
            Tuple of (success: bool, result: Any or error message)
        """
        try:
            result = await api_func(*args, **kwargs)
            return True, result
        except Exception as e:
            return False, f"Error during {operation}: {str(e)}"
    
    def format_boolean(self, value: Any, true_label: str = "Yes", false_label: str = "No") -> str:
        """
        Format boolean values consistently.
        
        Args:
            value: Value to format
            true_label: Label for true values
            false_label: Label for false values
            
        Returns:
            Formatted boolean string
        """
        if isinstance(value, bool):
            return true_label if value else false_label
        if isinstance(value, str):
            return true_label if value.lower() in ["true", "yes"] else false_label
        return false_label
    
    def format_status_icon(self, disabled: bool = False, offline: bool = False) -> str:
        """
        Get status icon based on state.
        
        Args:
            disabled: Whether item is disabled
            offline: Whether item is offline
            
        Returns:
            Emoji status icon
        """
        if offline:
            return "⚫"
        return "🔴" if disabled else "🟢"
