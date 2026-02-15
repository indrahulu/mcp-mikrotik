"""System management tools for Mikrotik RouterOS."""

from typing import Optional
from mcp.types import Tool, TextContent
from ..mikrotik_client import MikrotikClient
from ..base_handler import BaseHandler

# Tool definitions
SYSTEM_TOOLS = [
    Tool(
        name="reboot_system",
        description="⚠️ Reboot the Mikrotik router (WARNING: Will restart router immediately!)",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="get_scheduler",
        description="Get scheduler configuration (scheduled tasks)",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="add_scheduler",
        description="Add a new scheduled task",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Task name"},
                "on_event": {"type": "string", "description": "Script to execute or script name"},
                "start_time": {"type": "string", "description": "Start time (e.g., startup, 00:00:00)", "default": "startup"},
                "interval": {"type": "string", "description": "Repeat interval (e.g., 1d, 1h, 30m)"},
                "comment": {"type": "string", "description": "Optional comment"}
            },
            "required": ["name", "on_event"]
        }
    ),
    Tool(
        name="delete_scheduler",
        description="Delete a scheduled task by ID",
        inputSchema={
            "type": "object",
            "properties": {
                "task_id": {"type": "string", "description": "Task ID to delete (e.g., *A)"}
            },
            "required": ["task_id"]
        }
    ),
    Tool(
        name="get_ntp_client",
        description="Get NTP client configuration",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="update_ntp_client",
        description="Update NTP client configuration",
        inputSchema={
            "type": "object",
            "properties": {
                "servers": {"type": "string", "description": "NTP servers (comma-separated)"},
                "enabled": {"type": "boolean", "description": "Enable NTP client", "default": True}
            },
            "required": ["servers"]
        }
    ),
    Tool(
        name="get_watchdog",
        description="Get watchdog configuration",
        inputSchema={"type": "object", "properties": {}}
    ),
    Tool(
        name="update_watchdog",
        description="Update watchdog configuration",
        inputSchema={
            "type": "object",
            "properties": {
                "watchdog_timer": {"type": "boolean", "description": "Enable watchdog timer", "default": True},
                "automatic_supout": {"type": "boolean", "description": "Enable automatic support output", "default": True}
            }
        }
    )
]


class SystemHandler(BaseHandler):
    """Handler for system operations."""
    
    async def reboot_system(self) -> str:
        """
        Reboot the Mikrotik router.
        
        ⚠️ WARNING: This will immediately reboot the router!
        
        Returns:
            Success or error message
        """
        try:
            await self.client.post("/system/reboot", {})
            return "Router reboot initiated. The router will restart now."
        except Exception as e:
            return f"Error rebooting system: {str(e)}"
    
    async def get_scheduler(self) -> str:
        """
        Get scheduler configuration (scheduled tasks).
        
        Returns:
            Formatted scheduler information
        """
        try:
            tasks = await self.client.get("/system/scheduler")
            
            if not tasks:
                return "No scheduled tasks found."
            
            output = [f"Scheduled Tasks ({len(tasks)}):\n"]
            
            for task in tasks:
                task_id = self.safe_get(task, ".id")
                name = self.safe_get(task, "name")
                on_event = self.safe_get(task, "on-event")
                start_date = self.safe_get(task, "start-date")
                start_time = self.safe_get(task, "start-time")
                interval = task.get("interval", "none")
                disabled = task.get("disabled", "false")
                run_count = task.get("run-count", "0")
                next_run = self.safe_get(task, "next-run")
                comment = task.get("comment", "")
                
                status = "DISABLED" if disabled in ["true", True] else "ACTIVE"
                
                output.append(f"Task: {name} [{status}]")
                output.append(f"  ID: {task_id}")
                output.append(f"  Start: {start_date} {start_time}")
                output.append(f"  Interval: {interval}")
                output.append(f"  Next Run: {next_run}")
                output.append(f"  Run Count: {run_count}")
                output.append(f"  Script: {on_event}")
                if comment:
                    output.append(f"  Comment: {comment}")
                output.append("")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Error getting scheduler: {str(e)}"
    
    async def add_scheduler(self, name: str, on_event: str, start_time: str = "startup",
                          interval: Optional[str] = None, comment: Optional[str] = None) -> str:
        """
        Add a new scheduled task.
        
        Args:
            name: Task name
            on_event: Script to execute or script name
            start_time: Start time (e.g., "startup", "00:00:00")
            interval: Repeat interval (e.g., "1d", "1h", "30m")
            comment: Optional comment
            
        Returns:
            Success message with task ID
        """
        try:
            data = {
                "name": name,
                "on-event": on_event,
                "start-time": start_time
            }
            
            if interval:
                data["interval"] = interval
            if comment:
                data["comment"] = comment
            
            result = await self.client.post("/system/scheduler/add", data)
            task_id = result.get("ret", "unknown")
            
            return f"Scheduled task '{name}' added successfully with ID: {task_id}"
            
        except Exception as e:
            return f"Error adding scheduled task: {str(e)}"
    
    async def delete_scheduler(self, task_id: str) -> str:
        """
        Delete a scheduled task by ID.
        
        Args:
            task_id: Task ID to delete (e.g., "*A")
            
        Returns:
            Success or error message
        """
        try:
            await self.client.delete(f"/system/scheduler/{task_id}")
            return f"Scheduled task {task_id} deleted successfully."
        except Exception as e:
            return f"Error deleting scheduled task: {str(e)}"
    
    async def get_ntp_client(self) -> str:
        """
        Get NTP client configuration.
        
        Returns:
            Formatted NTP client information
        """
        try:
            ntp = await self.client.get("/system/ntp/client")
            
            if not ntp:
                return "No NTP client configuration found."
            
            settings = ntp[0] if isinstance(ntp, list) else ntp
            
            enabled = settings.get("enabled", "false")
            servers = self.safe_get(settings, "servers", "none")
            mode = self.safe_get(settings, "mode")
            
            status = "ENABLED" if enabled in ["true", True] else "DISABLED"
            
            output = [f"NTP Client [{status}]:\n"]
            output.append(f"  Servers: {servers}")
            output.append(f"  Mode: {mode}")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Error getting NTP client: {str(e)}"
    
    async def update_ntp_client(self, servers: str, enabled: bool = True) -> str:
        """
        Update NTP client configuration.
        
        Args:
            servers: NTP servers (comma-separated, e.g., "0.pool.ntp.org,1.pool.ntp.org")
            enabled: Enable NTP client
            
        Returns:
            Success or error message
        """
        try:
            data = {
                "enabled": "yes" if enabled else "no",
                "servers": servers
            }
            
            await self.client.set_config("/system/ntp/client", data)
            
            return f"NTP client updated successfully: servers={servers}, enabled={enabled}"
            
        except Exception as e:
            return f"Error updating NTP client: {str(e)}"
    
    async def get_watchdog(self) -> str:
        """
        Get watchdog configuration.
        
        Returns:
            Formatted watchdog information
        """
        try:
            watchdog = await self.client.get("/system/watchdog")
            
            if not watchdog:
                return "No watchdog configuration found."
            
            settings = watchdog[0] if isinstance(watchdog, list) else watchdog
            
            output = ["Watchdog Configuration:\n"]
            output.append(f"  Watchdog Timer: {self.safe_get(settings, 'watchdog-timer')}")
            output.append(f"  Automatic Supout: {self.safe_get(settings, 'automatic-supout')}")
            output.append(f"  Auto Send Supout: {self.safe_get(settings, 'auto-send-supout')}")
            output.append(f"  No Ping Delay: {self.safe_get(settings, 'no-ping-delay')}")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Error getting watchdog: {str(e)}"
    
    async def update_watchdog(self, watchdog_timer: bool = True, automatic_supout: bool = True) -> str:
        """
        Update watchdog configuration.
        
        Args:
            watchdog_timer: Enable watchdog timer
            automatic_supout: Enable automatic support output
            
        Returns:
            Success or error message
        """
        try:
            data = {
                "watchdog-timer": "yes" if watchdog_timer else "no",
                "automatic-supout": "yes" if automatic_supout else "no"
            }
            
            await self.client.set_config("/system/watchdog", data)
            
            return f"Watchdog updated successfully"
            
        except Exception as e:
            return f"Error updating watchdog: {str(e)}"


async def reboot_system(client: MikrotikClient) -> str:
    """Reboot the Mikrotik router."""
    handler = SystemHandler(client)
    return await handler.reboot_system()


async def get_scheduler(client: MikrotikClient) -> str:
    """Get scheduler configuration (scheduled tasks)."""
    handler = SystemHandler(client)
    return await handler.get_scheduler()


async def add_scheduler(client: MikrotikClient, name: str, on_event: str,
                       start_time: str = "startup", interval: Optional[str] = None,
                       comment: Optional[str] = None) -> str:
    """Add a new scheduled task."""
    handler = SystemHandler(client)
    return await handler.add_scheduler(name, on_event, start_time, interval, comment)


async def delete_scheduler(client: MikrotikClient, task_id: str) -> str:
    """Delete a scheduled task by ID."""
    handler = SystemHandler(client)
    return await handler.delete_scheduler(task_id)


async def get_ntp_client(client: MikrotikClient) -> str:
    """Get NTP client configuration."""
    handler = SystemHandler(client)
    return await handler.get_ntp_client()


async def update_ntp_client(client: MikrotikClient, servers: str, enabled: bool = True) -> str:
    """Update NTP client configuration."""
    handler = SystemHandler(client)
    return await handler.update_ntp_client(servers, enabled)


async def get_watchdog(client: MikrotikClient) -> str:
    """Get watchdog configuration."""
    handler = SystemHandler(client)
    return await handler.get_watchdog()


async def update_watchdog(client: MikrotikClient, watchdog_timer: bool = True,
                         automatic_supout: bool = True) -> str:
    """Update watchdog configuration."""
    handler = SystemHandler(client)
    return await handler.update_watchdog(watchdog_timer, automatic_supout)


async def handle_system_tool(name: str, arguments: dict, client: MikrotikClient) -> list[TextContent]:
    """Handle system tool calls."""
    from mcp.types import TextContent
    handler = SystemHandler(client)
    
    if name == "reboot_system":
        result = await handler.reboot_system()
        return [TextContent(type="text", text=result)]
    elif name == "get_scheduler":
        result = await handler.get_scheduler()
        return [TextContent(type="text", text=result)]
    elif name == "add_scheduler":
        result = await handler.add_scheduler(
            arguments["name"],
            arguments["on_event"],
            arguments.get("start_time", "startup"),
            arguments.get("interval"),
            arguments.get("comment")
        )
        return [TextContent(type="text", text=result)]
    elif name == "delete_scheduler":
        result = await handler.delete_scheduler(arguments["task_id"])
        return [TextContent(type="text", text=result)]
    elif name == "get_ntp_client":
        result = await handler.get_ntp_client()
        return [TextContent(type="text", text=result)]
    elif name == "update_ntp_client":
        result = await handler.update_ntp_client(
            arguments["servers"],
            arguments.get("enabled", True)
        )
        return [TextContent(type="text", text=result)]
    elif name == "get_watchdog":
        result = await handler.get_watchdog()
        return [TextContent(type="text", text=result)]
    elif name == "update_watchdog":
        result = await handler.update_watchdog(
            arguments.get("watchdog_timer", True),
            arguments.get("automatic_supout", True)
        )
        return [TextContent(type="text", text=result)]
    else:
        return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
