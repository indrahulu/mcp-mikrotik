"""Tests for Firewall Address List management tools."""

import pytest
from src.mcp_mikrotik.mikrotik_client import MikrotikClient
from src.mcp_mikrotik.tools.firewall_address_list import (
    get_address_lists,
    add_address_list,
    delete_address_list,
    toggle_address_list
)


@pytest.mark.asyncio
async def test_get_address_lists(mikrotik_client: MikrotikClient):
    """Test getting address lists."""
    result = await get_address_lists(mikrotik_client)
    assert isinstance(result, str)
    assert "Address Lists" in result or "No address lists" in result


@pytest.mark.asyncio
async def test_add_and_delete_address_list(mikrotik_client: MikrotikClient):
    """Test adding and deleting an address list entry."""
    # Add an address to a list
    add_result = await add_address_list(
        mikrotik_client,
        list_name="MCP_TEST_LIST",
        address="192.168.100.50",
        comment="MCP_TEST_ADDR_DELETE_ME"
    )
    assert "added to list" in add_result
    assert "*" in add_result  # Should return ID
    
    # Extract entry ID
    entry_id = add_result.split("ID: ")[1].strip()
    
    # Verify it exists
    get_result = await get_address_lists(mikrotik_client, list_name="MCP_TEST_LIST")
    assert "MCP_TEST_LIST" in get_result
    assert "192.168.100.50" in get_result
    
    # Delete the entry
    delete_result = await delete_address_list(mikrotik_client, entry_id)
    assert "deleted successfully" in delete_result
    
    # Verify it's gone
    get_result_after = await get_address_lists(mikrotik_client, list_name="MCP_TEST_LIST")
    assert "192.168.100.50" not in get_result_after or "No address lists" in get_result_after


@pytest.mark.asyncio
async def test_add_address_with_timeout(mikrotik_client: MikrotikClient):
    """Test adding an address list entry with timeout."""
    add_result = await add_address_list(
        mikrotik_client,
        list_name="MCP_TEST_TEMP",
        address="10.0.0.100",
        timeout="1h",
        comment="MCP_TEST_TIMEOUT_DELETE_ME"
    )
    assert "added to list" in add_result
    
    entry_id = add_result.split("ID: ")[1].strip()
    
    try:
        # Verify it exists with timeout
        get_result = await get_address_lists(mikrotik_client)
        assert "MCP_TEST_TEMP" in get_result
        assert "10.0.0.100" in get_result
    finally:
        # Cleanup
        await delete_address_list(mikrotik_client, entry_id)


@pytest.mark.asyncio
async def test_toggle_address_list(mikrotik_client: MikrotikClient):
    """Test enabling/disabling an address list entry."""
    # Add an entry first
    add_result = await add_address_list(
        mikrotik_client,
        list_name="MCP_TEST_TOGGLE",
        address="172.16.0.100",
        comment="MCP_TEST_TOGGLE_DELETE_ME"
    )
    entry_id = add_result.split("ID: ")[1].strip()
    
    try:
        # Disable the entry
        disable_result = await toggle_address_list(mikrotik_client, entry_id, enable=False)
        assert "disabled successfully" in disable_result
        
        # Verify it's disabled
        get_result = await get_address_lists(mikrotik_client)
        assert "MCP_TEST_TOGGLE_DELETE_ME" in get_result
        assert "DISABLED" in get_result
        
        # Enable the entry
        enable_result = await toggle_address_list(mikrotik_client, entry_id, enable=True)
        assert "enabled successfully" in enable_result
        
    finally:
        # Cleanup
        await delete_address_list(mikrotik_client, entry_id)


@pytest.mark.asyncio
async def test_add_subnet_to_address_list(mikrotik_client: MikrotikClient):
    """Test adding a subnet to address list."""
    add_result = await add_address_list(
        mikrotik_client,
        list_name="MCP_TEST_SUBNET",
        address="10.10.0.0/16",
        comment="MCP_TEST_SUBNET_DELETE_ME"
    )
    assert "added to list" in add_result
    
    entry_id = add_result.split("ID: ")[1].strip()
    
    try:
        # Verify subnet was added
        get_result = await get_address_lists(mikrotik_client, list_name="MCP_TEST_SUBNET")
        assert "10.10.0.0/16" in get_result
    finally:
        # Cleanup
        await delete_address_list(mikrotik_client, entry_id)
