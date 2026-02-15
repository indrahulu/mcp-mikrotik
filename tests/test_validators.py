"""Tests for input validation utilities."""

import pytest
from src.mcp_mikrotik.validators import Validator
from src.mcp_mikrotik.exceptions import ValidationError


class TestIPAddressValidation:
    """Tests for IP address validation."""

    def test_valid_ipv4_address(self) -> None:
        """Test valid IPv4 addresses."""
        assert Validator.validate_ip_address("192.168.1.1") == "192.168.1.1"
        assert Validator.validate_ip_address("10.0.0.1") == "10.0.0.1"
        assert Validator.validate_ip_address("172.16.0.1") == "172.16.0.1"

    def test_valid_ipv4_subnet(self) -> None:
        """Test valid IPv4 subnets in CIDR notation."""
        assert Validator.validate_ip_address("192.168.1.0/24") == "192.168.1.0/24"
        assert Validator.validate_ip_address("10.0.0.0/8") == "10.0.0.0/8"
        assert Validator.validate_ip_address("172.16.0.0/16") == "172.16.0.0/16"

    def test_valid_ipv6_address(self) -> None:
        """Test valid IPv6 addresses."""
        assert Validator.validate_ip_address("2001:db8::1") == "2001:db8::1"
        assert Validator.validate_ip_address("::1") == "::1"
        assert Validator.validate_ip_address("fe80::1") == "fe80::1"

    def test_invalid_ip_address(self) -> None:
        """Test invalid IP addresses."""
        with pytest.raises(ValidationError, match="Invalid IP address"):
            Validator.validate_ip_address("999.999.999.999")

        with pytest.raises(ValidationError, match="Invalid IP address"):
            Validator.validate_ip_address("not.an.ip.addr")

        with pytest.raises(ValidationError, match="Invalid IP address"):
            Validator.validate_ip_address("192.168.1")


class TestPortValidation:
    """Tests for port validation."""

    def test_valid_single_port(self) -> None:
        """Test valid single port numbers."""
        assert Validator.validate_port("80") == "80"
        assert Validator.validate_port("443") == "443"
        assert Validator.validate_port("8080") == "8080"
        assert Validator.validate_port("1") == "1"
        assert Validator.validate_port("65535") == "65535"

    def test_valid_port_range(self) -> None:
        """Test valid port ranges."""
        assert Validator.validate_port("8000-9000") == "8000-9000"
        assert Validator.validate_port("1-1024") == "1-1024"
        assert Validator.validate_port("49152-65535") == "49152-65535"

    def test_valid_port_list(self) -> None:
        """Test valid port lists."""
        assert Validator.validate_port("80,443,8080") == "80,443,8080"
        assert Validator.validate_port("22,23,24") == "22,23,24"

    def test_invalid_port_too_high(self) -> None:
        """Test port number too high."""
        with pytest.raises(ValidationError, match="Invalid port"):
            Validator.validate_port("65536")

        with pytest.raises(ValidationError, match="Invalid port"):
            Validator.validate_port("99999")

    def test_invalid_port_zero(self) -> None:
        """Test port number zero."""
        with pytest.raises(ValidationError, match="Invalid port"):
            Validator.validate_port("0")

    def test_invalid_port_format(self) -> None:
        """Test invalid port format."""
        with pytest.raises(ValidationError, match="Invalid port"):
            Validator.validate_port("abc")

        with pytest.raises(ValidationError, match="Invalid port"):
            Validator.validate_port("80-")


class TestMACAddressValidation:
    """Tests for MAC address validation."""

    def test_valid_mac_colon_format(self) -> None:
        """Test valid MAC addresses with colon separator."""
        assert Validator.validate_mac_address("00:11:22:33:44:55") == "00:11:22:33:44:55"
        assert Validator.validate_mac_address("AA:BB:CC:DD:EE:FF") == "AA:BB:CC:DD:EE:FF"

    def test_valid_mac_dash_format(self) -> None:
        """Test valid MAC addresses with dash separator."""
        assert Validator.validate_mac_address("00-11-22-33-44-55") == "00-11-22-33-44-55"
        assert Validator.validate_mac_address("AA-BB-CC-DD-EE-FF") == "AA-BB-CC-DD-EE-FF"

    def test_invalid_mac_format(self) -> None:
        """Test invalid MAC address formats."""
        with pytest.raises(ValidationError, match="Invalid MAC address"):
            Validator.validate_mac_address("00:11:22:33:44")  # Too short

        with pytest.raises(ValidationError, match="Invalid MAC address"):
            Validator.validate_mac_address("00:11:22:33:44:55:66")  # Too long

        with pytest.raises(ValidationError, match="Invalid MAC address"):
            Validator.validate_mac_address("not-a-mac-addr")


class TestChainValidation:
    """Tests for firewall chain validation."""

    def test_valid_filter_chains(self) -> None:
        """Test valid firewall filter chains."""
        assert Validator.validate_chain("input") == "input"
        assert Validator.validate_chain("forward") == "forward"
        assert Validator.validate_chain("output") == "output"

    def test_valid_nat_chains(self) -> None:
        """Test valid NAT chains."""
        assert Validator.validate_chain("prerouting") == "prerouting"
        assert Validator.validate_chain("postrouting") == "postrouting"

    def test_case_insensitive(self) -> None:
        """Test chain validation is case-insensitive."""
        assert Validator.validate_chain("INPUT") == "input"
        assert Validator.validate_chain("Forward") == "forward"

    def test_invalid_chain(self) -> None:
        """Test invalid chain names."""
        with pytest.raises(ValidationError, match="Invalid chain"):
            Validator.validate_chain("invalid")

        with pytest.raises(ValidationError, match="Invalid chain"):
            Validator.validate_chain("drop")


class TestActionValidation:
    """Tests for firewall action validation."""

    def test_valid_actions(self) -> None:
        """Test valid firewall actions."""
        assert Validator.validate_action("accept") == "accept"
        assert Validator.validate_action("drop") == "drop"
        assert Validator.validate_action("reject") == "reject"

    def test_case_insensitive(self) -> None:
        """Test action validation is case-insensitive."""
        assert Validator.validate_action("ACCEPT") == "accept"
        assert Validator.validate_action("Drop") == "drop"

    def test_custom_valid_actions(self) -> None:
        """Test custom action list."""
        assert Validator.validate_action("log", ["log", "passthrough"]) == "log"
        assert Validator.validate_action("passthrough", ["log", "passthrough"]) == "passthrough"

    def test_invalid_action(self) -> None:
        """Test invalid action names."""
        with pytest.raises(ValidationError, match="Invalid action"):
            Validator.validate_action("invalid")

        with pytest.raises(ValidationError, match="Invalid action"):
            Validator.validate_action("allow")  # Not a valid RouterOS action


class TestProtocolValidation:
    """Tests for network protocol validation."""

    def test_valid_protocols(self) -> None:
        """Test valid network protocols."""
        assert Validator.validate_protocol("tcp") == "tcp"
        assert Validator.validate_protocol("udp") == "udp"
        assert Validator.validate_protocol("icmp") == "icmp"

    def test_additional_protocols(self) -> None:
        """Test additional supported protocols."""
        assert Validator.validate_protocol("icmpv6") == "icmpv6"
        assert Validator.validate_protocol("gre") == "gre"
        assert Validator.validate_protocol("esp") == "esp"
        assert Validator.validate_protocol("ah") == "ah"

    def test_case_insensitive(self) -> None:
        """Test protocol validation is case-insensitive."""
        assert Validator.validate_protocol("TCP") == "tcp"
        assert Validator.validate_protocol("Udp") == "udp"

    def test_invalid_protocol(self) -> None:
        """Test invalid protocol names."""
        with pytest.raises(ValidationError, match="Invalid protocol"):
            Validator.validate_protocol("invalid")

        with pytest.raises(ValidationError, match="Invalid protocol"):
            Validator.validate_protocol("http")  # Not a protocol layer


class TestStringSanitization:
    """Tests for string sanitization."""

    def test_normal_string(self) -> None:
        """Test sanitization of normal strings."""
        assert Validator.sanitize_string("normal text") == "normal text"
        assert Validator.sanitize_string("with-dashes_and_underscores") == "with-dashes_and_underscores"

    def test_max_length(self) -> None:
        """Test maximum length enforcement."""
        short_string = "a" * 100
        assert Validator.sanitize_string(short_string) == short_string

        long_string = "a" * 300
        with pytest.raises(ValidationError, match="String too long"):
            Validator.sanitize_string(long_string)

    def test_custom_max_length(self) -> None:
        """Test custom maximum length."""
        assert Validator.sanitize_string("test", max_length=10) == "test"

        with pytest.raises(ValidationError, match="String too long"):
            Validator.sanitize_string("very long string", max_length=5)

    def test_control_characters_removed(self) -> None:
        """Test that control characters are removed."""
        # Tabs and newlines should be kept
        assert "\t" in Validator.sanitize_string("text\twith\ttabs")
        assert "\n" in Validator.sanitize_string("text\nwith\nnewlines")

        # Other control characters should be removed
        result = Validator.sanitize_string("text\x00with\x01control")
        assert "\x00" not in result
        assert "\x01" not in result
        assert "textwithcontrol" == result

    def test_unicode_characters(self) -> None:
        """Test handling of unicode characters."""
        assert Validator.sanitize_string("emoji 🚀 test") == "emoji 🚀 test"
        assert Validator.sanitize_string("中文字符") == "中文字符"


class TestEdgeCases:
    """Tests for edge cases and error conditions."""

    def test_empty_string_validation(self) -> None:
        """Test validation with empty strings."""
        with pytest.raises(ValidationError):
            Validator.validate_ip_address("")

        with pytest.raises(ValidationError):
            Validator.validate_port("")

    def test_none_handling(self) -> None:
        """Test handling of None values."""
        # These should raise TypeErrors or ValidationErrors
        with pytest.raises((TypeError, ValidationError)):
            Validator.validate_ip_address(None)  # type: ignore

    def test_special_characters_in_comments(self) -> None:
        """Test sanitization handles special characters."""
        comment = "Test with special chars: @#$%^&*()"
        sanitized = Validator.sanitize_string(comment)
        assert "@#$%^&*()" in sanitized  # Printable special chars should remain
