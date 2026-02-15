# Test Suite Documentation

Modular test suite untuk MCP Mikrotik Server dengan pytest.

## 📁 Structure

```
tests/
├── __init__.py              # Package marker
├── conftest.py              # Pytest fixtures (shared client)
├── pytest.ini               # Pytest configuration
├── run_all_tests.py         # Test runner script
├── test_monitoring.py       # Phase 1: Monitoring tools (7 tests)
├── test_firewall.py         # Phase 2: Firewall management (3 tests)
├── test_routing.py          # Phase 2: Routing management (2 tests)
├── test_users.py            # Phase 3: User management (3 tests)
├── test_queue.py            # Phase 3: Queue management (3 tests)
├── test_vpn.py              # Phase 3: VPN management (2 tests)
└── test_dhcp.py             # Phase 3: DHCP advanced (3 tests)
```

**Total**: 23 tests across 8 test modules

## 🚀 Running Tests

### Run All Tests

```bash
python tests/run_all_tests.py
```

Atau dengan pytest directly:

```bash
pytest tests/ -v
```

### Run Specific Module

```bash
pytest tests/test_monitoring.py -v
pytest tests/test_firewall.py -v
pytest tests/test_users.py -v
```

### Run Specific Test

```bash
pytest tests/test_monitoring.py::test_get_system_resources -v
pytest tests/test_users.py::test_add_user -v
```

### Run with Output

```bash
pytest tests/ -v -s  # Show print statements
```

## 📊 Test Categories

### Phase 1: Monitoring (Read-Only)
- `test_monitoring.py` - 7 tests
  - System resources
  - Network interfaces
  - IP addresses
  - Routes
  - DHCP leases
  - Firewall rules
  - System logs

### Phase 2: Management (Firewall & Routing)
- `test_firewall.py` - 3 tests
  - Add firewall rule
  - Toggle firewall rule (enable/disable)
  - Delete firewall rule

- `test_routing.py` - 2 tests
  - Add static route
  - Delete route

### Phase 3: Advanced Management
- `test_users.py` - 3 tests
  - List users
  - Add user
  - Delete user

- `test_queue.py` - 3 tests
  - Get simple queues
  - Add queue
  - Delete queue

- `test_vpn.py` - 2 tests
  - Get active VPN sessions
  - Get VPN user accounts

- `test_dhcp.py` - 3 tests
  - Get DHCP server config
  - Add static DHCP lease
  - Remove DHCP lease

## 🔧 Configuration

### Environment Variables
Tests menggunakan environment variables dari `.env`:

```env
MIKROTIK_HOST=172.16.0.1
MIKROTIK_PORT=8000
MIKROTIK_USERNAME=admin
MIKROTIK_PASSWORD=your_password
MIKROTIK_USE_SSL=false
```

### Pytest Configuration
File `pytest.ini` sudah dikonfigurasi untuk:
- Auto-discovery test files
- Async mode
- Verbose output
- Short traceback format

## ✅ Testing Strategy

### Safe Production Testing
Semua write operations:
1. Create test entry dengan comment `MCP_TEST_DELETE_ME`
2. Perform operation (create, modify, delete)
3. Verify result
4. Automatic cleanup (even if test fails)

### Fixtures
`conftest.py` menyediakan:
- `mikrotik_client` - Async client fixture dengan auto context management
- Scope: `function` (new client per test untuk isolation)

## 📈 Expected Results

```
✅ 23 tests passed

Phase 1: 7 monitoring tests
Phase 2: 5 management tests (firewall & routing)
Phase 3: 11 advanced tests (user, queue, VPN, DHCP)
```

## 🐛 Troubleshooting

### Connection Errors
- Verify `.env` configuration
- Check router REST API enabled
- Verify firewall not blocking port

### Event Loop Errors
- Ensure pytest-asyncio installed: `pip install pytest-asyncio`
- Check pytest.ini has `asyncio_mode = auto`

### Individual Test Failures
```bash
# Run with more verbose output
pytest tests/test_firewall.py::test_add_firewall_rule -v -s --tb=long
```

## 📝 Adding New Tests

1. Create new test file: `tests/test_newfeature.py`
2. Import fixture: `from conftest import mikrotik_client`
3. Write async test functions:

```python
@pytest.mark.asyncio
async def test_my_feature(mikrotik_client):
    result = await mikrotik_client.get("my/endpoint")
    assert result is not None
    # Add cleanup if needed
```

4. Run: `pytest tests/test_newfeature.py -v`

## 🎯 Best Practices

1. **Isolation**: Each test should be independent
2. **Cleanup**: Always cleanup created test entries
3. **Assertions**: Use clear assertion messages
4. **Comments**: Mark test entries clearly (e.g., `MCP_TEST_*`)
5. **Async**: Use `@pytest.mark.asyncio` for async tests
6. **Fixtures**: Leverage shared fixtures from `conftest.py`

---

**Happy Testing!** 🧪
