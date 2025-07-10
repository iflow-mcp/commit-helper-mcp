# Testing Guide for Commit Helper MCP

This directory contains the test suite for the Commit Helper MCP project. The tests are organized into different categories and use pytest as the testing framework.

## Test Structure

- `tests/unit/`: Unit tests for individual components
  - `tests/unit/services/`: Tests for service layer components
  - `tests/unit/config/`: Tests for configuration components
  - `tests/unit/server/`: Tests for MCP server components
- `tests/integration/`: Integration tests for component interactions
  - `tests/integration/git_operations/`: Tests for git operations
  - `tests/integration/mcp_protocol/`: Tests for MCP protocol integration
- `tests/fixtures/`: Shared test fixtures and test data
- `tests/utils/`: Test utilities and helper functions

## Running Tests

### Using the Makefile

The recommended way to run tests is using the Makefile:

```bash
# Run all tests
make test

# Run a specific test file
make test tests/unit/services/test_gitpython_core.py

# Run a specific test class
make test tests/unit/services/test_gitpython_core.py::TestSecurityFunctions

# Run a specific test method
make test tests/unit/services/test_gitpython_core.py::TestSecurityFunctions::test_validate_file_path_traversal

# Run tests matching a pattern
make test ARGS="-k validate"
```

### Using the Custom Test Runner

You can also run tests directly using the custom test runner script:

```bash
uv run python run_pytest.py tests/unit/services/test_gitpython_core.py -v
```

### Using Python Module

Alternatively, you can run tests using the Python module approach:

```bash
uv run python -m pytest tests/unit/services/test_gitpython_core.py -v
```

## Test Configuration

The test configuration is defined in `pyproject.toml` under the `[tool.pytest]` section:

```toml
[tool.pytest]
testpaths = ["tests"]
python_files = "test_*.py"
python_classes = "Test*"
python_functions = "test_*"
pythonpath = ["."]
filterwarnings = [
    "ignore::DeprecationWarning",
    "ignore::PendingDeprecationWarning",
]
markers = [
    "unit: marks tests as unit tests",
    "integration: marks tests as integration tests",
    "git: marks tests that require git operations",
]
```

## Test Fixtures

Common test fixtures are defined in:

- `tests/conftest.py`: Global test fixtures
- `tests/fixtures/`: Specialized fixtures for different test categories

## Troubleshooting

### Import Issues

If you encounter import errors when running tests, make sure you're using one of the recommended methods above. The custom test runner (`run_pytest.py`) adds the project root to the Python path, which ensures that imports like `from tests.fixtures.git_repositories import *` work correctly.

### Test Isolation

Tests are designed to be isolated and should not interfere with each other. If you encounter issues with test isolation, please report them as bugs.

### Skipped Tests

Some tests may be skipped under certain conditions (e.g., when required dependencies are not available). Skipped tests are marked with `@pytest.mark.skipif` and will be reported as skipped in the test output.
