"""Tests for IP Services management tools."""

import pytest
from src.mcp_mikrotik.mikrotik_client import MikrotikClient
from src.mcp_mikrotik.tools.services import (
    get_ip_services,
    toggle_service,
    update_service_port
)


@pytest.mark.asyncio
async def test_get_ip_services(mikrotik_client: MikrotikClient):
    """Test getting IP services."""
    result = await get_ip_services(mikrotik_client)
    assert isinstance(result, str)
    assert "IP Services" in result
    # Should have at least some default services
    assert "ssh" in result.lower() or "www" in result.lower() or "api" in result.lower()


@pytest.mark.asyncio
async def test_toggle_service(mikrotik_client: MikrotikClient):
    """Test enabling/disabling an IP service.
    
    We'll use the 'telnet' service for testing as it's usually safe to disable temporarily.
    """
    # Get services to find telnet service ID
    services_result = await get_ip_services(mikrotik_client)
    
    # Extract telnet service ID
    import re
    # Look for: "Service: telnet [ENABLED/DISABLED]" followed by "  ID: *X"
    match = re.search(r'Service: telnet.*?\n\s+ID: (\*[A-F0-9]+)', services_result, re.IGNORECASE)
    if not match:
        pytest.skip("Telnet service not found - skipping toggle test")
    
    service_id = match.group(1)
    
    # Get current state
    is_currently_enabled = "Service: telnet [ENABLED]" in services_result or \
                          "Service: Telnet [ENABLED]" in services_result
    
    try:
        if is_currently_enabled:
            # Disable it
            disable_result = await toggle_service(mikrotik_client, service_id, enable=False)
            assert "disabled successfully" in disable_result
            
            # Verify it's disabled
            verify_result = await get_ip_services(mikrotik_client)
            # Should show as DISABLED
            assert "telnet [DISABLED]" in verify_result.lower() or "telnet [disabled]" in verify_result
            
            # Enable it back
            enable_result = await toggle_service(mikrotik_client, service_id, enable=True)
            assert "enabled successfully" in enable_result
        else:
            # Enable it
            enable_result = await toggle_service(mikrotik_client, service_id, enable=True)
            assert "enabled successfully" in enable_result
            
            # Verify it's enabled
            verify_result = await get_ip_services(mikrotik_client)
            assert "telnet [ENABLED]" in verify_result or "Telnet [ENABLED]" in verify_result
            
            # Disable it back to original state
            disable_result = await toggle_service(mikrotik_client, service_id, enable=False)
            assert "disabled successfully" in disable_result
    
    except Exception as e:
        # Try to restore original state
        if is_currently_enabled:
            await toggle_service(mikrotik_client, service_id, enable=True)
        else:
            await toggle_service(mikrotik_client, service_id, enable=False)
        raise e


@pytest.mark.asyncio
async def test_update_service_port(mikrotik_client: MikrotikClient):
    """Test updating service port.
    
    We'll use the 'telnet' service and temporarily change its port,
    then restore it.
    """
    # Get services to find telnet
    services_result = await get_ip_services(mikrotik_client)
    
    import re
    # Extract telnet service ID and current port
    # Looking for pattern: "Service: telnet [STATUS]\n  ID: *X\n  Port: YYYY"
    match = re.search(
        r'Service: telnet.*?\n\s+ID: (\*[A-F0-9]+).*?\n\s+Port: (\d+)',
        services_result,
        re.IGNORECASE | re.DOTALL
    )
    if not match:
        pytest.skip("Telnet service not found - skipping port update test")
    
    service_id = match.group(1)
    original_port = int(match.group(2))
    test_port = 2300  # Test port (unlikely to conflict)
    
    try:
        # Update to test port
        update_result = await update_service_port(mikrotik_client, service_id, test_port)
        assert "updated" in update_result
        assert f"port={test_port}" in update_result
        
        # Verify port changed
        verify_result = await get_ip_services(mikrotik_client)
        assert str(test_port) in verify_result
        
    finally:
        # Restore original port
        restore_result = await update_service_port(mikrotik_client, service_id, original_port)
        assert "updated" in restore_result


@pytest.mark.asyncio
async def test_update_service_with_address_restriction(mikrotik_client: MikrotikClient):
    """Test updating service with address restriction."""
    # Get telnet service
    services_result = await get_ip_services(mikrotik_client)
    
    import re
    match = re.search(
        r'Service: telnet.*?\n\s+ID: (\*[A-F0-9]+).*?\n\s+Port: (\d+)',
        services_result,
        re.IGNORECASE | re.DOTALL
    )
    if not match:
        pytest.skip("Telnet service not found")
    
    service_id = match.group(1)
    current_port = int(match.group(2))
    
    try:
        # Update with address restriction
        update_result = await update_service_port(
            mikrotik_client,
            service_id,
            current_port,
            address="192.168.88.0/24"
        )
        assert "updated" in update_result
        assert "address=192.168.88.0/24" in update_result
        
        # Verify address restriction
        verify_result = await get_ip_services(mikrotik_client)
        assert "192.168.88.0/24" in verify_result
        
    finally:
        # Remove address restriction (set back to empty/any)
        # Note: Might need to use empty string or specific API call
        # This is a simplified cleanup
        pass
