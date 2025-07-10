# Test Organization Guide

This directory contains the reorganized test suite for the Commit Helper MCP project. The tests are now organized into a clear, maintainable structure that separates concerns and promotes reusability.

## Directory Structure

```
tests/
├── conftest.py              # Global pytest configuration and shared fixtures
├── fixtures/                # Reusable test fixtures
│   ├── __init__.py
│   ├── git_repositories.py  # Git repository fixtures
│   ├── commitizen_configs.py # Commitizen configuration fixtures
│   ├── mock_services.py     # Mock service fixtures
│   └── test_data.py         # Sample test data
├── utils/                   # Test utilities and helpers
│   ├── __init__.py
│   ├── assertions.py        # Custom assertion functions
│   ├── helpers.py           # Helper functions for tests
│   └── mocks.py            # Mock creation utilities
├── unit/                    # Unit tests (isolated components)
│   ├── __init__.py
│   ├── services/           # Service unit tests
│   │   ├── __init__.py
│   │   ├── test_commitizen_core.py
│   │   ├── test_gitpython_core.py
│   │   ├── test_commit_orchestrator.py
│   │   ├── test_repository_manager.py
│   │   └── test_validation_service.py
│   ├── server/             # Server unit tests
│   │   ├── __init__.py
│   │   ├── test_message_tools.py
│   │   ├── test_git_tools.py
│   │   ├── test_workflow_tools.py
│   │   ├── test_enhanced_tools.py
│   │   └── test_resources.py
│   ├── config/             # Configuration unit tests
│   │   ├── __init__.py
│   │   ├── test_settings.py
│   │   ├── test_repository_config.py
│   │   └── test_plugin_config.py
│   └── test_plugin_adapters.py
├── integration/             # Integration tests (component interactions)
│   ├── __init__.py
│   ├── git_operations/     # Git operation integration tests
│   │   ├── __init__.py
│   │   ├── test_git_service_integration.py
│   │   ├── test_commit_workflows.py
│   │   └── test_repository_targeting.py
│   ├── mcp_protocol/       # MCP protocol integration tests
│   │   ├── __init__.py
│   │   ├── test_mcp_tools_integration.py
│   │   ├── test_mcp_resources_integration.py
│   │   └── test_server_lifecycle.py
│   └── end_to_end/         # End-to-end tests
│       ├── __init__.py
│       ├── test_complete_workflows.py
│       ├── test_multi_repository.py
│       └── test_error_scenarios.py
└── README.md               # This file
```

## Test Categories

### Unit Tests (`unit/`)
- Test individual components in isolation
- Mock all external dependencies
- Fast execution (< 30 seconds total)
- Focus on single responsibility

### Integration Tests (`integration/`)
- Test component interactions
- May use real services with test data
- Moderate execution time (< 2 minutes)
- Verify correct integration between components

### End-to-End Tests (`integration/end_to_end/`)
- Test complete workflows
- Use minimal mocking
- May be slower to execute
- Verify system behavior from user perspective

## Running Tests

### Run All Tests
```bash
uv run pytest
```

### Run by Category
```bash
# Run only unit tests
uv run pytest -m unit

# Run only integration tests
uv run pytest -m integration

# Run only end-to-end tests
uv run pytest -m e2e

# Run all except slow tests
uv run pytest -m "not slow"

# Run git-related tests
uv run pytest -m git
```

### Run Specific Test Directories
```bash
# Run service unit tests
uv run pytest tests/unit/services/

# Run git integration tests
uv run pytest tests/integration/git_operations/

# Run a specific test file
uv run pytest tests/unit/services/test_commitizen_core.py
```

### Run with Coverage
```bash
# Generate coverage report
uv run pytest --cov=src/commit_helper_mcp

# Generate HTML coverage report
uv run pytest --cov=src/commit_helper_mcp --cov-report=html
```

## Test Markers

The following pytest markers are available:

- `@pytest.mark.unit` - Unit tests (automatically applied to tests in `unit/`)
- `@pytest.mark.integration` - Integration tests (automatically applied to tests in `integration/`)
- `@pytest.mark.e2e` - End-to-end tests (automatically applied to tests in `integration/end_to_end/`)
- `@pytest.mark.slow` - Tests that take significant time to run
- `@pytest.mark.git` - Tests that require git operations

## Writing New Tests

### 1. Choose the Right Location
- Unit test for a service? → `unit/services/test_<service_name>.py`
- Integration test for git operations? → `integration/git_operations/test_<feature>.py`
- End-to-end workflow test? → `integration/end_to_end/test_<workflow>.py`

### 2. Use Shared Fixtures
```python
def test_with_git_repo(temp_git_repo):
    """Test using the temp_git_repo fixture."""
    assert temp_git_repo.working_dir.exists()
```

### 3. Use Test Utilities
```python
from tests.utils.assertions import assert_valid_commit_message

def test_message_format():
    message = "feat: add new feature"
    assert_valid_commit_message(message)
```

### 4. Follow Naming Conventions
- Test files: `test_<module_name>.py`
- Test classes: `Test<ClassName>`
- Test methods: `test_<what_is_being_tested>`

## Migration Status

### Completed
- ✅ Created new test structure
- ✅ Set up shared fixtures and utilities
- ✅ Created example unit and integration tests
- ✅ Configured pytest with markers

### To Be Migrated
The following test files need to be migrated to the new structure:
- `test_enhanced_mcp_tools.py` → `integration/mcp_protocol/`
- `test_environment_variable_solution.py` → `integration/git_operations/`
- `test_git_integration.py` → `integration/git_operations/`
- `test_git_mcp_tools.py` → `integration/mcp_protocol/`
- `test_gitpython_complete.py` → `unit/services/`
- `test_gitpython_service.py` → `unit/services/`
- `test_integration.py` → Split across appropriate categories
- `test_mcp_server_problem_demonstration.py` → `integration/mcp_protocol/`
- `test_mcp_tools.py` → `unit/server/`
- `test_repository_targeting.py` → `integration/git_operations/`
- `test_signoff_enforcement.py` → `unit/services/`
- `test_signoff_integration.py` → `integration/git_operations/`
- `commit_helper_mcp/test_commitizen_server.py` → `unit/server/`
- `commit_helper_mcp/test_commitizen_service.py` → `unit/services/`
- `commit_helper_mcp/test_plugin_adapters.py` → `unit/`

## Benefits of New Structure

1. **Maintainability**: Clear organization makes it easy to find and update tests
2. **Performance**: Run only the tests you need with markers
3. **Reusability**: Shared fixtures and utilities reduce duplication
4. **Scalability**: Easy to add new tests in the right location
5. **Team Development**: Multiple developers can work on different test areas
6. **CI/CD Efficiency**: Run different test suites at different stages

## Next Steps

1. Gradually migrate existing tests to the new structure
2. Update CI/CD pipelines to use test markers
3. Add performance benchmarks
4. Set up test coverage monitoring
5. Create test writing guidelines for the team
