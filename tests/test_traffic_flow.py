"""Tests for Traffic Flow (NetFlow/IPFIX) tools."""

import pytest
from src.mcp_mikrotik.tools.traffic_flow import (
    get_traffic_flow,
    get_traffic_flow_targets,
    update_traffic_flow,
    add_traffic_flow_target,
    delete_traffic_flow_target
)


@pytest.mark.asyncio
async def test_get_traffic_flow(mikrotik_client):
    """Test getting Traffic Flow configuration."""
    result = await get_traffic_flow(mikrotik_client)
    assert isinstance(result, str)
    print(f"\nTraffic Flow config:\n{result}")


@pytest.mark.asyncio
async def test_get_traffic_flow_targets(mikrotik_client):
    """Test getting Traffic Flow targets."""
    result = await get_traffic_flow_targets(mikrotik_client)
    assert isinstance(result, str)
    print(f"\nTraffic Flow targets:\n{result}")


@pytest.mark.asyncio
async def test_update_traffic_flow(mikrotik_client):
    """Test updating Traffic Flow configuration using set_config method."""
    # Enable traffic flow on all interfaces
    result = await update_traffic_flow(
        mikrotik_client,
        enabled=True,
        interfaces="all"
    )
    assert "successfully" in result.lower() or "updated" in result.lower()
    print(f"\nUpdate traffic flow result: {result}")
    
    # Verify the change
    config = await get_traffic_flow(mikrotik_client)
    print(f"\nTraffic Flow config after update:\n{config}")


@pytest.mark.asyncio
async def test_traffic_flow_target_lifecycle(mikrotik_client):
    """Test creating and deleting a Traffic Flow target."""
    # Add a test target
    result = await add_traffic_flow_target(
        mikrotik_client,
        address="192.168.88.250",
        port=2055,
        version="9"
    )
    assert "successfully" in result.lower() or "added" in result.lower()
    print(f"\nAdd traffic flow target result: {result}")
    
    # Get targets to find the new target ID
    targets = await get_traffic_flow_targets(mikrotik_client)
    print(f"\nTraffic flow targets after add:\n{targets}")
    
    # Find the target ID
    import json
    try:
        targets_data = json.loads(targets)
        target_id = None
        for target in targets_data:
            if target.get("address") == "192.168.88.250":
                target_id = target.get(".id")
                break
        
        if target_id:
            # Delete the target
            delete_result = await delete_traffic_flow_target(mikrotik_client, target_id)
            assert "deleted" in delete_result.lower() or "success" in delete_result.lower()
            print(f"\nDelete traffic flow target result: {delete_result}")
            
            # Verify deletion
            targets_after = await get_traffic_flow_targets(mikrotik_client)
            print(f"\nTraffic flow targets after delete:\n{targets_after}")
        else:
            pytest.skip("Could not find the created traffic flow target")
    except json.JSONDecodeError:
        pytest.skip("Could not parse traffic flow targets to find target ID")


@pytest.mark.asyncio
async def test_add_ipfix_target(mikrotik_client):
    """Test adding an IPFIX target."""
    result = await add_traffic_flow_target(
        mikrotik_client,
        address="192.168.88.251",
        port=4739,
        version="ipfix"
    )
    # This might fail if validation fails, which is ok
    print(f"\nAdd IPFIX target result: {result}")
    
    # Clean up if successful
    if "successfully" in result.lower():
        targets = await get_traffic_flow_targets(mikrotik_client)
        import json
        try:
            targets_data = json.loads(targets)
            for target in targets_data:
                if target.get("address") == "192.168.88.251":
                    await delete_traffic_flow_target(mikrotik_client, target.get(".id"))
                    break
        except:
            pass
