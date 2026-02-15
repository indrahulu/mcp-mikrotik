"""MCP Tools for Mikrotik RouterOS management."""

from .monitoring import (
    MONITORING_TOOLS,
    handle_monitoring_tool
)
from .firewall import (
    FIREWALL_TOOLS,
    handle_firewall_tool
)
from .routing import (
    ROUTING_TOOLS,
    handle_routing_tool
)
from .users import (
    USER_TOOLS,
    handle_user_tool
)
from .queue import (
    QUEUE_TOOLS,
    handle_queue_tool
)
from .vpn import (
    VPN_TOOLS,
    handle_vpn_tool
)
from .dhcp import (
    DHCP_TOOLS,
    handle_dhcp_tool
)
from .firewall_nat import (
    FIREWALL_NAT_TOOLS,
    handle_firewall_nat_tool
)
from .firewall_address_list import (
    FIREWALL_ADDRESS_LIST_TOOLS,
    handle_firewall_address_list_tool
)
from .wireguard import (
    WIREGUARD_TOOLS,
    handle_wireguard_tool
)
from .services import (
    SERVICES_TOOLS,
    handle_services_tool
)
from .dns import (
    DNS_TOOLS,
    handle_dns_tool
)
from .system import (
    SYSTEM_TOOLS,
    handle_system_tool
)
from .firewall_mangle import (
    FIREWALL_MANGLE_TOOLS,
    handle_firewall_mangle_tool
)
from .firewall_raw import (
    FIREWALL_RAW_TOOLS,
    handle_firewall_raw_tool
)
from .layer7 import (
    LAYER7_TOOLS,
    handle_layer7_tool
)
from .traffic_flow import (
    TRAFFIC_FLOW_TOOLS,
    handle_traffic_flow_tool
)
from .routing_rules import (
    ROUTING_RULES_TOOLS,
    handle_routing_rules_tool
)

__all__ = [
    'MONITORING_TOOLS',
    'FIREWALL_TOOLS',
    'ROUTING_TOOLS',
    'USER_TOOLS',
    'QUEUE_TOOLS',
    'VPN_TOOLS',
    'DHCP_TOOLS',
    'FIREWALL_NAT_TOOLS',
    'FIREWALL_ADDRESS_LIST_TOOLS',
    'WIREGUARD_TOOLS',
    'SERVICES_TOOLS',
    'DNS_TOOLS',
    'SYSTEM_TOOLS',
    'FIREWALL_MANGLE_TOOLS',
    'FIREWALL_RAW_TOOLS',
    'LAYER7_TOOLS',
    'TRAFFIC_FLOW_TOOLS',
    'ROUTING_RULES_TOOLS',
    'handle_monitoring_tool',
    'handle_firewall_tool',
    'handle_routing_tool',
    'handle_user_tool',
    'handle_queue_tool',
    'handle_vpn_tool',
    'handle_dhcp_tool',
    'handle_firewall_nat_tool',
    'handle_firewall_address_list_tool',
    'handle_wireguard_tool',
    'handle_services_tool',
    'handle_dns_tool',
    'handle_system_tool',
    'handle_firewall_mangle_tool',
    'handle_firewall_raw_tool',
    'handle_layer7_tool',
    'handle_traffic_flow_tool',
    'handle_routing_rules_tool',
]

# Combine all tools
ALL_TOOLS = (
    MONITORING_TOOLS + 
    FIREWALL_TOOLS + 
    ROUTING_TOOLS + 
    USER_TOOLS + 
    QUEUE_TOOLS + 
    VPN_TOOLS + 
    DHCP_TOOLS +
    FIREWALL_NAT_TOOLS +
    FIREWALL_ADDRESS_LIST_TOOLS +
    WIREGUARD_TOOLS +
    SERVICES_TOOLS +
    DNS_TOOLS +
    SYSTEM_TOOLS +
    FIREWALL_MANGLE_TOOLS +
    FIREWALL_RAW_TOOLS +
    LAYER7_TOOLS +
    TRAFFIC_FLOW_TOOLS +
    ROUTING_RULES_TOOLS
)

# Tool handler mapping
TOOL_HANDLERS = {
    # Monitoring tools
    'get_system_resources': handle_monitoring_tool,
    'get_interfaces': handle_monitoring_tool,
    'get_ip_addresses': handle_monitoring_tool,
    'get_dhcp_leases': handle_monitoring_tool,
    'get_logs': handle_monitoring_tool,
    
    # Firewall tools
    'get_firewall_rules': handle_firewall_tool,
    'add_firewall_rule': handle_firewall_tool,
    'delete_firewall_rule': handle_firewall_tool,
    'toggle_firewall_rule': handle_firewall_tool,
    
    # Routing tools
    'get_routes': handle_routing_tool,
    'add_static_route': handle_routing_tool,
    'delete_route': handle_routing_tool,
    
    # User management tools
    'list_users': handle_user_tool,
    'add_user': handle_user_tool,
    'delete_user': handle_user_tool,
    
    # Queue management tools
    'get_simple_queues': handle_queue_tool,
    'add_simple_queue': handle_queue_tool,
    'delete_simple_queue': handle_queue_tool,
    
    # VPN management tools
    'get_ppp_active': handle_vpn_tool,
    'get_ppp_secrets': handle_vpn_tool,
    'disconnect_ppp': handle_vpn_tool,
    
    # DHCP management tools
    'get_dhcp_server': handle_dhcp_tool,
    'add_dhcp_lease': handle_dhcp_tool,
    'remove_dhcp_lease': handle_dhcp_tool,
    
    # Firewall NAT tools (Phase 4A)
    'get_nat_rules': handle_firewall_nat_tool,
    'add_nat_rule': handle_firewall_nat_tool,
    'delete_nat_rule': handle_firewall_nat_tool,
    'toggle_nat_rule': handle_firewall_nat_tool,
    
    # Firewall Address List tools (Phase 4A)
    'get_address_lists': handle_firewall_address_list_tool,
    'add_address_list': handle_firewall_address_list_tool,
    'delete_address_list': handle_firewall_address_list_tool,
    'toggle_address_list': handle_firewall_address_list_tool,
    
    # WireGuard tools (Phase 4A)
    'get_wireguard_interfaces': handle_wireguard_tool,
    'get_wireguard_peers': handle_wireguard_tool,
    'add_wireguard_peer': handle_wireguard_tool,
    'delete_wireguard_peer': handle_wireguard_tool,
    'toggle_wireguard_peer': handle_wireguard_tool,
    
    # IP Services tools (Phase 4A)
    'get_ip_services': handle_services_tool,
    'toggle_service': handle_services_tool,
    'update_service_port': handle_services_tool,
    
    # DNS tools (Phase 4B)
    'get_dns_settings': handle_dns_tool,
    'update_dns_servers': handle_dns_tool,
    'get_dns_cache': handle_dns_tool,
    'flush_dns_cache': handle_dns_tool,
    
    # System tools (Phase 4B)
    'reboot_system': handle_system_tool,
    'get_scheduler': handle_system_tool,
    'add_scheduler': handle_system_tool,
    'delete_scheduler': handle_system_tool,
    'get_ntp_client': handle_system_tool,
    'update_ntp_client': handle_system_tool,
    'get_watchdog': handle_system_tool,
    'update_watchdog': handle_system_tool,
    
    # Firewall Mangle tools (Phase 4C)
    'get_mangle_rules': handle_firewall_mangle_tool,
    'add_mangle_rule': handle_firewall_mangle_tool,
    'delete_mangle_rule': handle_firewall_mangle_tool,
    'toggle_mangle_rule': handle_firewall_mangle_tool,
    
    # Firewall Raw tools (Phase 4C)
    'get_raw_rules': handle_firewall_raw_tool,
    'add_raw_rule': handle_firewall_raw_tool,
    'delete_raw_rule': handle_firewall_raw_tool,
    'toggle_raw_rule': handle_firewall_raw_tool,
    
    # Layer 7 Protocol tools (Phase 4C)
    'get_layer7_protocols': handle_layer7_tool,
    'add_layer7_protocol': handle_layer7_tool,
    'delete_layer7_protocol': handle_layer7_tool,
    
    # Traffic Flow tools (Phase 4C)
    'get_traffic_flow': handle_traffic_flow_tool,
    'get_traffic_flow_targets': handle_traffic_flow_tool,
    'update_traffic_flow': handle_traffic_flow_tool,
    'add_traffic_flow_target': handle_traffic_flow_tool,
    'delete_traffic_flow_target': handle_traffic_flow_tool,
    
    # Routing Rules tools (Phase 4C)
    'get_routing_rules': handle_routing_rules_tool,
    'add_routing_rule': handle_routing_rules_tool,
    'delete_routing_rule': handle_routing_rules_tool,
    'toggle_routing_rule': handle_routing_rules_tool,
}
