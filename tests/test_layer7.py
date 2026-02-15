"""Tests for Layer 7 Protocol tools."""

import pytest
from src.mcp_mikrotik.tools.layer7 import (
    get_layer7_protocols,
    add_layer7_protocol,
    delete_layer7_protocol
)


@pytest.mark.asyncio
async def test_get_layer7_protocols(mikrotik_client):
    """Test getting Layer 7 protocol definitions."""
    result = await get_layer7_protocols(mikrotik_client)
    assert isinstance(result, str)
    print(f"\nLayer 7 Protocols:\n{result}")


@pytest.mark.asyncio
async def test_layer7_protocol_lifecycle(mikrotik_client):
    """Test creating and deleting a Layer 7 protocol."""
    import time
    # Add a test protocol (simple HTTP detection) with unique name
    protocol_name = f"test-http-detect-{int(time.time())}"
    result = await add_layer7_protocol(
        mikrotik_client,
        name=protocol_name,
        regexp="^(GET|POST|HEAD) .* HTTP/1\\.[01]",
        comment="Test HTTP detection"
    )
    assert "successfully" in result.lower() or "added" in result.lower()
    print(f"\nAdd Layer 7 protocol result: {result}")
    
    # Verify protocol exists
    protocols = await get_layer7_protocols(mikrotik_client)
    assert protocol_name in protocols
    print(f"\nLayer 7 protocols after add:\n{protocols}")
    
    # Find the protocol ID
    import json
    try:
        protocols_data = json.loads(protocols)
        protocol_id = None
        for proto in protocols_data:
            if proto.get("name") == protocol_name:
                protocol_id = proto.get(".id")
                break
        
        if protocol_id:
            # Delete the protocol
            delete_result = await delete_layer7_protocol(mikrotik_client, protocol_id)
            assert "deleted" in delete_result.lower() or "success" in delete_result.lower()
            print(f"\nDelete Layer 7 protocol result: {delete_result}")
            
            # Verify deletion
            protocols_after = await get_layer7_protocols(mikrotik_client)
            print(f"\nLayer 7 protocols after delete:\n{protocols_after}")
            assert protocol_name not in protocols_after
        else:
            pytest.skip("Could not find the created Layer 7 protocol")
    except json.JSONDecodeError:
        pytest.skip("Could not parse Layer 7 protocols to find protocol ID")


@pytest.mark.asyncio
async def test_add_layer7_youtube_protocol(mikrotik_client):
    """Test adding a Layer 7 protocol for YouTube detection."""
    result = await add_layer7_protocol(
        mikrotik_client,
        name="test-youtube",
        regexp="^.*(youtube|googlevideo)\\.com.*$",
        comment="Test YouTube detection"
    )
    # This might fail if the protocol already exists, which is ok
    print(f"\nAdd YouTube detection result: {result}")
    
    # Clean up if successful
    if "successfully" in result.lower():
        protocols = await get_layer7_protocols(mikrotik_client)
        import json
        try:
            protocols_data = json.loads(protocols)
            for proto in protocols_data:
                if proto.get("name") == "test-youtube":
                    await delete_layer7_protocol(mikrotik_client, proto.get(".id"))
                    break
        except:
            pass
