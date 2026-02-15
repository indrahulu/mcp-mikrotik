"""Tests for Phase 3 queue management tools."""

import pytest


@pytest.mark.asyncio
async def test_get_simple_queues(mikrotik_client):
    """Test listing simple queues."""
    queues = await mikrotik_client.get("queue/simple")
    
    assert isinstance(queues, list)
    
    print(f"✓ Found {len(queues)} queue(s)")
    if queues:
        q = queues[0]
        print(f"   Sample: {q.get('name')} - Target: {q.get('target')}")


@pytest.mark.asyncio
async def test_add_simple_queue(mikrotik_client):
    """Test adding a simple queue."""
    test_queue = {
        "name": "mcp_test_queue",
        "target": "192.168.88.250/32",
        "max-limit": "10M/10M",
        "comment": "MCP_TEST_DELETE_ME"
    }
    
    result = await mikrotik_client.post("queue/simple/add", test_queue)
    queue_id = result.get('ret')
    
    assert queue_id is not None
    assert queue_id.startswith('*')
    
    print(f"✓ Created test queue ID: {queue_id}")
    print(f"   Name: {test_queue['name']}")
    print(f"   Target: {test_queue['target']}")
    print(f"   Max Limit: {test_queue['max-limit']}")
    
    # Cleanup
    await mikrotik_client.delete(f"queue/simple/{queue_id}")


@pytest.mark.asyncio
async def test_delete_simple_queue(mikrotik_client):
    """Test deleting a simple queue."""
    # Create test queue first
    test_queue = {
        "name": "mcp_test_delete_queue",
        "target": "192.168.88.251/32",
        "max-limit": "5M/5M",
        "comment": "MCP_TEST_DELETE_NOW"
    }
    
    result = await mikrotik_client.post("queue/simple/add", test_queue)
    queue_id = result.get('ret')
    
    # Delete it
    await mikrotik_client.delete(f"queue/simple/{queue_id}")
    
    # Verify deletion
    queues = await mikrotik_client.get("queue/simple")
    deleted = not any(q.get('.id') == queue_id for q in queues)
    
    assert deleted
    print(f"✓ Queue deleted successfully")
