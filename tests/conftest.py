"""
Global Test Configuration

Provides shared fixtures, configuration, and utilities for all tests
in the Commit Helper MCP test suite.
"""

import pytest
import tempfile
from pathlib import Path
from typing import Generator
from unittest.mock import Mock

# Import fixtures from fixtures package - fixtures are auto-discovered by pytest
# The __init__.py in fixtures package makes them available


@pytest.fixture(scope="session")
def test_data_dir() -> Path:
    """Get path to test data directory."""
    return Path(__file__).parent / "fixtures" / "data"


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create temporary directory for test isolation."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def mock_logger():
    """Mock logger for testing logging behavior."""
    return Mock()


@pytest.fixture
def temp_git_repo(temp_dir):
    """Create a temporary git repository."""
    from git import Repo
    
    repo = Repo.init(temp_dir)

    # Configure git user for tests
    with repo.config_writer() as config:
        config.set_value("user", "name", "Test User")
        config.set_value("user", "email", "test@example.com")

    return repo


@pytest.fixture
def git_repo_with_commits(temp_git_repo):
    """Create git repository with some initial commits."""
    from pathlib import Path
    
    repo = temp_git_repo

    # Create initial commit
    test_file = Path(repo.working_dir) / "README.md"
    test_file.write_text("# Test Repository\n")
    repo.index.add([str(test_file)])
    repo.index.commit("Initial commit")

    # Create second commit
    test_file.write_text("# Test Repository\n\nSome content\n")
    repo.index.add([str(test_file)])
    repo.index.commit("Add content to README")

    return repo


@pytest.fixture
def git_repo_with_staged_files(temp_git_repo):
    """Create git repository with staged files ready for commit."""
    from pathlib import Path
    
    repo = temp_git_repo

    # Create and stage files
    test_file = Path(repo.working_dir) / "test.py"
    test_file.write_text("print('Hello, World!')\n")
    repo.index.add([str(test_file)])

    return repo


@pytest.fixture
def mock_commitizen_service():
    """Mock CommitzenCore for testing."""
    service = Mock()
    service.generate_message.return_value = "feat: add new feature"
    service.validate_message.return_value = True
    service.get_commit_types.return_value = [
        {"name": "feat", "value": "feat"},
        {"name": "fix", "value": "fix"},
    ]
    service.get_info.return_value = {
        "plugin_name": "cz_conventional_commits",
        "config": {"name": "cz_conventional_commits"},
    }
    return service


@pytest.fixture
def mock_git_service():
    """Mock GitPythonCore for testing."""
    service = Mock()
    service.is_git_project.return_value = True
    service.get_repository_status.return_value = {
        "is_git_repository": True,
        "staged_files": ["test.py"],
        "unstaged_files": [],
        "untracked_files": [],
    }
    service.preview_commit.return_value = {
        "success": True,
        "staged_files": ["test.py"],
        "would_execute": True,
    }
    service.execute_commit.return_value = {
        "success": True,
        "executed": True,
        "commit_hash": "abc123",
    }
    return service


@pytest.fixture
def mock_mcp_server():
    """Mock MCP server for testing."""
    server = Mock()
    server._tools = {}
    server._resources = {}
    return server


@pytest.fixture(autouse=True)
def reset_global_state():
    """Reset global state between tests."""
    # Reset any global singletons or caches
    yield
    # Cleanup after test


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line("markers", "unit: mark test as a unit test")
    config.addinivalue_line("markers", "integration: mark test as an integration test")
    config.addinivalue_line("markers", "e2e: mark test as an end-to-end test")
    config.addinivalue_line("markers", "slow: mark test as slow running")
    config.addinivalue_line("markers", "git: mark test as requiring git operations")


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers based on location."""
    for item in items:
        # Add markers based on test file location
        if "unit/" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration/" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "end_to_end/" in str(item.fspath):
            item.add_marker(pytest.mark.e2e)

        # Add git marker for git-related tests
        if any(keyword in str(item.fspath) for keyword in ["git", "repository"]):
            item.add_marker(pytest.mark.git)
