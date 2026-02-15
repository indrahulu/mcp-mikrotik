"""Constants and enums for MikroTik RouterOS management."""

from enum import Enum


class FirewallChain(str, Enum):
    """Firewall chain types."""
    INPUT = "input"
    FORWARD = "forward"
    OUTPUT = "output"


class FirewallAction(str, Enum):
    """Firewall actions."""
    ACCEPT = "accept"
    DROP = "drop"
    REJECT = "reject"


class Protocol(str, Enum):
    """Network protocols."""
    TCP = "tcp"
    UDP = "udp"
    ICMP = "icmp"


class NATAction(str, Enum):
    """NAT actions."""
    MASQUERADE = "masquerade"
    DST_NAT = "dst-nat"
    SRC_NAT = "src-nat"
    NETMAP = "netmap"


class MangleAction(str, Enum):
    """Mangle actions."""
    MARK_PACKET = "mark-packet"
    MARK_CONNECTION = "mark-connection"
    MARK_ROUTING = "mark-routing"
    CHANGE_TTL = "change-ttl"
    CHANGE_MSS = "change-mss"


class Endpoint:
    """REST API endpoints."""
    
    # System
    SYSTEM_RESOURCE = "/system/resource"
    SYSTEM_REBOOT = "/system/reboot"
    SYSTEM_SCHEDULER = "/system/scheduler"
    SYSTEM_IDENTITY = "/system/identity"
    
    # Network
    INTERFACE = "/interface"
    IP_ADDRESS = "/ip/address"
    IP_ROUTE = "/ip/route"
    IP_DHCP_SERVER = "/ip/dhcp-server"
    IP_DHCP_SERVER_LEASE = "/ip/dhcp-server/lease"
    IP_DNS = "/ip/dns"
    IP_SERVICE = "/ip/service"
    
    # Firewall
    FIREWALL_FILTER = "/ip/firewall/filter"
    FIREWALL_NAT = "/ip/firewall/nat"
    FIREWALL_MANGLE = "/ip/firewall/mangle"
    FIREWALL_RAW = "/ip/firewall/raw"
    FIREWALL_ADDRESS_LIST = "/ip/firewall/address-list"
    FIREWALL_LAYER7_PROTOCOL = "/ip/firewall/layer7-protocol"
    
    # VPN
    PPP_ACTIVE = "/ppp/active"
    PPP_SECRET = "/ppp/secret"
    INTERFACE_WIREGUARD = "/interface/wireguard"
    INTERFACE_WIREGUARD_PEERS = "/interface/wireguard/peers"
    
    # Queue
    QUEUE_SIMPLE = "/queue/simple"
    
    # Routing
    ROUTING_RULE = "/routing/rule"
    
    # Users
    USER = "/user"
    
    # Monitoring
    LOG = "/log"
    IP_TRAFFIC_FLOW = "/ip/traffic-flow"
    IP_TRAFFIC_FLOW_TARGET = "/ip/traffic-flow/target"
    
    # System
    SYSTEM_NTP_CLIENT = "/system/ntp/client"
    SYSTEM_WATCHDOG = "/system/watchdog"


class HTTPStatus:
    """HTTP status codes."""
    OK = 200
    CREATED = 201
    NO_CONTENT = 204
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    CONFLICT = 409
    TOO_MANY_REQUESTS = 429
    INTERNAL_SERVER_ERROR = 500
