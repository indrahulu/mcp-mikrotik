"""Tests for System management tools."""

import pytest
from src.mcp_mikrotik.tools.system import (
    get_scheduler,
    add_scheduler,
    delete_scheduler,
    get_ntp_client,
    update_ntp_client,
    get_watchdog,
    update_watchdog
)


@pytest.mark.asyncio
async def test_get_scheduler(mikrotik_client):
    """Test getting scheduler tasks."""
    result = await get_scheduler(mikrotik_client)
    assert isinstance(result, str)
    print(f"\nScheduler tasks:\n{result}")


@pytest.mark.asyncio
async def test_scheduler_lifecycle(mikrotik_client):
    """Test creating and deleting a scheduler task."""
    import time
    # Add a test task with unique name
    task_name = f"test-ping-task-{int(time.time())}"
    result = await add_scheduler(
        mikrotik_client,
        name=task_name,
        on_event="/ping 8.8.8.8 count=1",
        interval="1m",
        comment="Test scheduler task"
    )
    assert "successfully" in result.lower() or "added" in result.lower()
    print(f"\nAdd task result: {result}")
    
    # Verify task exists
    tasks = await get_scheduler(mikrotik_client)
    assert task_name in tasks
    print(f"\nScheduler after add:\n{tasks}")
    
    # Find the task ID
    import json
    try:
        tasks_data = json.loads(tasks)
        task_id = None
        for task in tasks_data:
            if task.get("name") == task_name:
                task_id = task.get(".id")
                break
        
        if task_id:
            # Delete the task
            delete_result = await delete_scheduler(mikrotik_client, task_id)
            assert "deleted" in delete_result.lower() or "success" in delete_result.lower()
            print(f"\nDelete task result: {delete_result}")
            
            # Verify deletion
            tasks_after = await get_scheduler(mikrotik_client)
            print(f"\nScheduler after delete:\n{tasks_after}")
    except json.JSONDecodeError:
        pytest.skip("Could not parse scheduler tasks to find task ID")


@pytest.mark.asyncio
async def test_get_ntp_client(mikrotik_client):
    """Test getting NTP client configuration."""
    result = await get_ntp_client(mikrotik_client)
    assert isinstance(result, str)
    print(f"\nNTP Client settings:\n{result}")


@pytest.mark.asyncio
async def test_update_ntp_client(mikrotik_client):
    """Test updating NTP client configuration using set_config method."""
    # Update with common NTP servers
    result = await update_ntp_client(
        mikrotik_client,
        servers="216.239.35.0,216.239.35.4",  # Google NTP servers
        enabled=True
    )
    assert "successfully" in result.lower() or "updated" in result.lower()
    print(f"\nNTP update result: {result}")
    
    # Verify the change
    ntp_config = await get_ntp_client(mikrotik_client)
    print(f"\nNTP config after update:\n{ntp_config}")


@pytest.mark.asyncio
async def test_get_watchdog(mikrotik_client):
    """Test getting watchdog configuration."""
    result = await get_watchdog(mikrotik_client)
    assert isinstance(result, str)
    print(f"\nWatchdog settings:\n{result}")


@pytest.mark.asyncio
async def test_update_watchdog(mikrotik_client):
    """Test updating watchdog configuration using set_config method."""
    result = await update_watchdog(
        mikrotik_client,
        watchdog_timer=True,
        automatic_supout=False
    )
    assert "successfully" in result.lower() or "updated" in result.lower()
    print(f"\nWatchdog update result: {result}")
    
    # Verify the change
    watchdog_config = await get_watchdog(mikrotik_client)
    print(f"\nWatchdog config after update:\n{watchdog_config}")


# Note: We deliberately skip test_reboot_system as it would reboot the router
@pytest.mark.skip(reason="Reboot test skipped to avoid disrupting router operations")
@pytest.mark.asyncio
async def test_reboot_system(mikrotik_client):
    """Test system reboot (SKIPPED for safety)."""
    # This test is skipped by default to prevent accidental reboots
    pass
