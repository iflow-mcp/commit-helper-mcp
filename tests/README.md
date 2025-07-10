# Commit Helper MCP Test Suite

This directory contains the test suite for the Commit Helper MCP project. The tests are organized into a modular structure to improve maintainability, readability, and execution efficiency.

## Test Structure

```
tests/
├── conftest.py                    # Shared fixtures and configuration
├── unit/                          # Unit tests (isolated components)
│   ├── services/                  # Service layer tests
│   ├── server/                    # Server module tests
│   ├── config/                    # Configuration tests
│   └── errors/                    # Error handling tests (future)
├── integration/                   # Integration tests (component interactions)
│   ├── git_operations/            # Git operation integration tests
│   ├── mcp_protocol/              # MCP protocol integration tests
│   └── end_to_end/                # End-to-end workflow tests
├── fixtures/                      # Shared test fixtures
│   ├── git_repositories.py        # Git repository fixtures
│   ├── commitizen_configs.py      # Commitizen configuration fixtures
│   ├── mock_services.py           # Service mocks
│   └── test_data.py               # Test data
└── utils/                         # Test utilities
    ├── assertions.py              # Custom assertions
    ├── helpers.py                 # Test helpers
    └── mocks.py                   # Mock utilities
```

## Test Categories

### Unit Tests

Unit tests focus on testing individual components in isolation. They are fast, focused, and use mocks to isolate the component under test from its dependencies.

- **Services Tests**: Test the service layer components (CommitzenCore, GitPythonCore, etc.)
- **Server Tests**: Test the MCP server modules (message_tools, git_tools, etc.)
- **Config Tests**: Test the configuration management components
- **Error Tests**: Test the error handling components (future)

### Integration Tests

Integration tests focus on testing the interactions between components. They use real dependencies where possible and test the integration points.

- **Git Operations Tests**: Test the integration with Git operations
- **MCP Protocol Tests**: Test the MCP protocol implementation
- **End-to-End Tests**: Test complete workflows from start to finish

## Running Tests

### Running All Tests

```bash
uv run pytest
```

### Running Specific Test Categories

```bash
# Run only unit tests
uv run pytest -m unit

# Run only integration tests
uv run pytest -m integration

# Run only end-to-end tests
uv run pytest -m e2e

# Run tests for a specific component
uv run pytest tests/unit/services/

# Run a specific test file
uv run pytest tests/unit/services/test_commitizen_core.py

# Run a specific test
uv run pytest tests/unit/services/test_commitizen_core.py::TestCommitzenCore::test_generate_message_success
```

### Running Tests with Coverage

```bash
uv run pytest --cov=src/commit_helper_mcp
```

### Excluding Slow Tests

```bash
uv run pytest -m "not slow"
```

## Test Markers

The test suite uses pytest markers to categorize tests:

- `@pytest.mark.unit`: Unit tests (fast, isolated)
- `@pytest.mark.integration`: Integration tests (moderate speed)
- `@pytest.mark.e2e`: End-to-end tests (slower)
- `@pytest.mark.slow`: Tests that take significant time
- `@pytest.mark.git`: Tests requiring git operations

## Writing Tests

### Unit Test Example

```python
import pytest
from unittest.mock import Mock
from src.commit_helper_mcp.services.commitizen_core import CommitzenCore

class TestCommitzenCore:
    @pytest.fixture
    def commitizen_core(self, temp_dir):
        return CommitzenCore(repo_path=str(temp_dir))
    
    def test_generate_message_success(self, commitizen_core):
        answers = {
            "type": "feat",
            "subject": "add new feature"
        }
        
        message = commitizen_core.generate_message(answers)
        
        assert message.startswith("feat:")
        assert "add new feature" in message
```

### Integration Test Example

```python
import pytest
from src.commit_helper_mcp.services.commit_orchestrator import CommitOrchestrator

class TestCommitWorkflows:
    @pytest.fixture
    def orchestrator(self, mock_commitizen_service, mock_git_service):
        return CommitOrchestrator(mock_commitizen_service, mock_git_service)
    
    def test_preview_commit_workflow(self, orchestrator):
        message = "feat: add new feature"
        
        result = orchestrator.preview_commit_operation(message)
        
        assert result["success"] is True
        assert result["message"] == message
        assert "staged_files" in result
```

## Test Fixtures

The test suite provides a number of shared fixtures to make writing tests easier:

- `temp_dir`: A temporary directory for test isolation
- `temp_git_repo`: A temporary git repository
- `git_repo_with_commits`: A git repository with some initial commits
- `git_repo_with_staged_files`: A git repository with staged files
- `mock_commitizen_service`: A mock CommitzenService
- `mock_git_service`: A mock GitService
- `mock_mcp_server`: A mock MCP server

## Test Utilities

The test suite provides a number of utilities to make writing tests easier:

- `assert_valid_commit_message`: Assert that a commit message follows conventional format
- `assert_mcp_tool_response`: Assert that a response follows MCP tool format
- `assert_git_status_response`: Assert that a git status response is valid
- `assert_error_response`: Assert that an error response has proper structure

## Migration Status

The test suite is currently being migrated from the old structure to the new modular structure. See [MIGRATION_STATUS.md](MIGRATION_STATUS.md) for details.
