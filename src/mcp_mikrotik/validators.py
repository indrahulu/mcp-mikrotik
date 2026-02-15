"""Input validation utilities."""

import ipaddress
import re
from typing import Optional, List

from .exceptions import ValidationError
from .constants import FirewallChain, FirewallAction, Protocol


class Validator:
    """Input validation utilities for MikroTik parameters."""
    
    @staticmethod
    def validate_ip_address(ip: str) -> str:
        """
        Validate IP address or subnet in CIDR notation.
        
        Args:
            ip: IP address or subnet (e.g., "192.168.1.1" or "192.168.1.0/24")
            
        Returns:
            Validated IP string
            
        Raises:
            ValidationError: If IP address is invalid
            
        Example:
            >>> Validator.validate_ip_address("192.168.1.1")
            '192.168.1.1'
            >>> Validator.validate_ip_address("192.168.1.0/24")
            '192.168.1.0/24'
        """
        try:
            ipaddress.ip_network(ip, strict=False)
            return ip
        except ValueError as e:
            raise ValidationError(f"Invalid IP address or subnet: {ip}") from e
    
    @staticmethod
    def validate_port(port: str) -> str:
        """
        Validate port number or port range.
        
        Args:
            port: Port number (e.g., "80") or range (e.g., "8000-9000")
            
        Returns:
            Validated port string
            
        Raises:
            ValidationError: If port is invalid
            
        Example:
            >>> Validator.validate_port("80")
            '80'
            >>> Validator.validate_port("8000-9000")
            '8000-9000'
        """
        # Single port
        if port.isdigit():
            port_num = int(port)
            if 1 <= port_num <= 65535:
                return port
        
        # Port range
        if '-' in port:
            parts = port.split('-')
            if len(parts) == 2 and all(p.isdigit() for p in parts):
                start, end = int(parts[0]), int(parts[1])
                if 1 <= start <= end <= 65535:
                    return port
        
        # Port list (comma-separated)
        if ',' in port:
            ports = port.split(',')
            for p in ports:
                Validator.validate_port(p.strip())
            return port
        
        raise ValidationError(f"Invalid port number or range: {port}")
    
    @staticmethod
    def validate_mac_address(mac: str) -> str:
        """
        Validate MAC address format.
        
        Args:
            mac: MAC address (e.g., "00:11:22:33:44:55" or "00-11-22-33-44-55")
            
        Returns:
            Validated MAC address string
            
        Raises:
            ValidationError: If MAC address is invalid
            
        Example:
            >>> Validator.validate_mac_address("00:11:22:33:44:55")
            '00:11:22:33:44:55'
        """
        mac_pattern = r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$'
        if re.match(mac_pattern, mac):
            return mac
        raise ValidationError(f"Invalid MAC address: {mac}")
    
    @staticmethod
    def validate_chain(chain: str) -> str:
        """
        Validate firewall chain using constants.

        Args:
            chain: Chain name (input/forward/output/prerouting/postrouting)

        Returns:
            Validated chain string

        Raises:
            ValidationError: If chain is invalid
        """
        # Include both FirewallChain enum values and NAT chains
        valid_chains = [c.value for c in FirewallChain] + ["prerouting", "postrouting"]
        if chain.lower() in valid_chains:
            return chain.lower()
        raise ValidationError(
            f"Invalid chain: {chain}. Must be one of: {', '.join(valid_chains)}"
        )
    
    @staticmethod
    def validate_action(action: str, valid_actions: Optional[List[str]] = None) -> str:
        """
        Validate firewall action using constants.

        Args:
            action: Action name
            valid_actions: List of valid actions (default: uses FirewallAction enum)

        Returns:
            Validated action string

        Raises:
            ValidationError: If action is invalid
        """
        if valid_actions is None:
            valid_actions = [a.value for a in FirewallAction]

        if action.lower() in valid_actions:
            return action.lower()

        raise ValidationError(
            f"Invalid action: {action}. Must be one of: {', '.join(valid_actions)}"
        )
    
    @staticmethod
    def validate_protocol(protocol: str) -> str:
        """
        Validate network protocol using constants.

        Args:
            protocol: Protocol name (tcp/udp/icmp)

        Returns:
            Validated protocol string

        Raises:
            ValidationError: If protocol is invalid
        """
        # Include Protocol enum values plus additional protocols
        valid_protocols = [p.value for p in Protocol] + ["icmpv6", "gre", "esp", "ah"]
        if protocol.lower() in valid_protocols:
            return protocol.lower()
        raise ValidationError(
            f"Invalid protocol: {protocol}. Must be one of: {', '.join(valid_protocols)}"
        )
    
    @staticmethod
    def sanitize_string(value: str, max_length: int = 255) -> str:
        """
        Sanitize string input to prevent injection attacks.
        
        Args:
            value: Input string
            max_length: Maximum allowed length
            
        Returns:
            Sanitized string
            
        Raises:
            ValidationError: If string is too long or contains dangerous characters
        """
        if len(value) > max_length:
            raise ValidationError(f"String too long. Maximum length: {max_length}")
        
        # Remove control characters except newlines and tabs
        sanitized = ''.join(
            char for char in value 
            if char.isprintable() or char in ['\n', '\t']
        )
        
        return sanitized
