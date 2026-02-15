"""Formatting utilities for MCP tool responses."""

from typing import Any, Dict, List, Union


def format_bytes(bytes_val: Union[int, float, str, None]) -> str:
    """Format bytes to human readable format."""
    try:
        bytes_val = float(bytes_val) if bytes_val is not None else 0.0
    except (ValueError, TypeError):
        return "N/A"
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_val < 1024.0:
            return f"{bytes_val:.2f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.2f} PB"


def format_system_resources(data: Dict[str, Any]) -> str:
    """Format system resource data."""
    def safe_int(value: Any, default: int = 0) -> int:
        try:
            return int(value) if value is not None else default
        except (ValueError, TypeError):
            return default
    
    total_mem = safe_int(data.get('total-memory', 0))
    free_mem = safe_int(data.get('free-memory', 0))
    used_mem = total_mem - free_mem
    
    total_disk = safe_int(data.get('total-hdd-space', 0))
    free_disk = safe_int(data.get('free-hdd-space', 0))
    
    return f"""🖥️ **System Resources**

**Platform**: {data.get('board-name', 'N/A')}
**Version**: {data.get('version', 'N/A')}
**Architecture**: {data.get('architecture-name', 'N/A')}

**CPU**: {data.get('cpu', 'N/A')} ({data.get('cpu-count', 'N/A')} cores)
**CPU Load**: {data.get('cpu-load', 'N/A')}%

**Memory**:
  - Total: {format_bytes(total_mem)}
  - Free: {format_bytes(free_mem)}
  - Used: {format_bytes(used_mem)}

**Disk**:
  - Total: {format_bytes(total_disk)}
  - Free: {format_bytes(free_disk)}

**Uptime**: {data.get('uptime', 'N/A')}
"""


def format_interfaces(interfaces: List[Dict[str, Any]]) -> str:
    """Format interface list."""
    lines = ["📡 **Network Interfaces**\n"]
    
    for iface in interfaces:
        status = "🟢" if iface.get("running") else "🔴"
        lines.append(f"{status} **{iface.get('name', 'N/A')}**")
        lines.append(f"   Type: {iface.get('type', 'N/A')}")
        lines.append(f"   Status: {'Running' if iface.get('running') else 'Disabled'}")
        if iface.get('mac-address'):
            lines.append(f"   MAC: {iface.get('mac-address')}")
        lines.append("")
    
    return "\n".join(lines)


def format_ip_addresses(addresses: List[Dict[str, Any]]) -> str:
    """Format IP address list."""
    lines = ["🌐 **IP Addresses**\n"]
    
    for addr in addresses:
        status = "✓" if not addr.get("invalid") and not addr.get("disabled") else "✗"
        lines.append(f"{status} {addr.get('address', 'N/A')} → {addr.get('interface', 'N/A')}")
        if addr.get('network'):
            lines.append(f"   Network: {addr.get('network')}")
        lines.append("")
    
    return "\n".join(lines)


def format_dhcp_leases(leases: List[Dict[str, Any]]) -> str:
    """Format DHCP lease list."""
    lines = ["📋 **DHCP Leases**\n"]
    
    active = [l for l in leases if l.get('status') == 'bound']
    static = [l for l in leases if l.get('dynamic') == False]
    
    lines.append(f"Active: {len(active)} | Static: {len(static)}\n")
    
    for lease in leases:
        status = "🟢" if lease.get('status') == 'bound' else "⚪"
        lease_type = "📌 Static" if not lease.get('dynamic') else "🔄 Dynamic"
        
        lines.append(f"{status} {lease.get('address', 'N/A')}")
        lines.append(f"   {lease_type}")
        if lease.get('mac-address'):
            lines.append(f"   MAC: {lease.get('mac-address')}")
        if lease.get('host-name'):
            lines.append(f"   Hostname: {lease.get('host-name')}")
        lines.append("")
    
    return "\n".join(lines)


def format_logs(logs: List[Dict[str, Any]]) -> str:
    """Format system logs."""
    lines = ["📜 **System Logs**\n"]
    
    for log in logs:
        time = log.get('time', 'N/A')
        topics = log.get('topics', 'N/A')
        message = log.get('message', 'N/A')
        
        lines.append(f"[{time}] {topics}: {message}")
    
    return "\n".join(lines)


def format_firewall_rules(rules: List[Dict[str, Any]]) -> str:
    """Format firewall rules."""
    lines = ["🛡️ **Firewall Filter Rules**\n"]
    
    for idx, rule in enumerate(rules, 1):
        status = "✓" if not rule.get("disabled") else "✗"
        lines.append(f"{idx}. {status} [{rule.get('chain', 'N/A')}] {rule.get('action', 'N/A').upper()}")
        
        if rule.get('protocol'):
            lines.append(f"   Protocol: {rule.get('protocol')}")
        if rule.get('src-address'):
            lines.append(f"   Source: {rule.get('src-address')}")
        if rule.get('dst-address'):
            lines.append(f"   Destination: {rule.get('dst-address')}")
        if rule.get('dst-port'):
            lines.append(f"   Port: {rule.get('dst-port')}")
        if rule.get('comment'):
            lines.append(f"   💬 {rule.get('comment')}")
        
        lines.append("")
    
    return "\n".join(lines)


def format_routes(routes: List[Dict[str, Any]]) -> str:
    """Format routing table."""
    lines = ["🗺️ **Routing Table**\n"]
    
    for route in routes:
        status = "✓" if route.get('active') else "✗"
        dst = route.get('dst-address', 'N/A')
        gateway = route.get('gateway', 'N/A')
        distance = route.get('distance', 'N/A')
        
        lines.append(f"{status} {dst} via {gateway} (distance: {distance})")
        if route.get('comment'):
            lines.append(f"   💬 {route.get('comment')}")
        lines.append("")
    
    return "\n".join(lines)
