"""
Test Git Integration

Basic tests for GitService and CommitzenService integration.
"""

import pytest
import sys
from unittest.mock import Mock, patch
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from commitizen.exceptions import NotAGitProjectError

from commitizen_mcp_connector.gitpython_service import (
    GitPythonService as GitService, 
    GitOperationError,
    NotAGitProjectError
)

# Import security functions that are now in GitPythonService
def sanitize_commit_message(message: str) -> str:
    """Wrapper for GitPythonService._sanitize_commit_message"""
    # Create a mock service to test the sanitization function
    with patch('commitizen_mcp_connector.gitpython_service.Repo'):
        service = GitService()
        return service._sanitize_commit_message(message)

def validate_file_path(file_path: str, repo_root) -> str:
    """Wrapper for GitPythonService._validate_file_path"""
    # Create a mock service to test the validation function
    with patch('commitizen_mcp_connector.gitpython_service.Repo'):
        service = GitService(repo_root)
        return service._validate_file_path(file_path)

class CommitValidationError(Exception):
    """Alias for compatibility"""
    pass


class TestSecurityFunctions:
    """Test security functions for local usage."""
    
    def test_sanitize_commit_message_valid(self):
        """Test sanitization of valid commit messages."""
        message = "feat: add new feature"
        result = sanitize_commit_message(message)
        assert result == message
    
    def test_sanitize_commit_message_dangerous_chars(self):
        """Test removal of dangerous shell characters."""
        message = "feat: add feature `rm file`"
        result = sanitize_commit_message(message)
        assert '`' not in result
        assert 'rm file' in result
    
    def test_sanitize_commit_message_too_long(self):
        """Test length limit enforcement."""
        message = "x" * 1001
        with pytest.raises(ValueError, match="too long"):
            sanitize_commit_message(message)
    
    def test_sanitize_commit_message_empty(self):
        """Test empty message handling."""
        with pytest.raises(ValueError, match="cannot be empty"):
            sanitize_commit_message("")
    
    def test_validate_file_path_valid(self):
        """Test validation of valid file paths."""
        repo_root = Path("/repo")
        file_path = "src/file.py"
        result = validate_file_path(file_path, repo_root)
        assert result == file_path
    
    def test_validate_file_path_traversal(self):
        """Test prevention of directory traversal."""
        repo_root = Path("/repo")
        file_path = "../outside/file.py"
        with pytest.raises(ValueError, match="outside repository"):
            validate_file_path(file_path, repo_root)


class TestGitServiceInitialization:
    """Test GitService initialization and validation."""
    
    @patch('commitizen_mcp_connector.gitpython_service.Repo')
    def test_init_valid_repo(self, mock_repo):
        """Test initialization in valid git repository."""
        # Mock successful repo initialization
        mock_repo.return_value.git_dir = ".git"
        
        service = GitService()
        assert service.repo_path is not None
        assert service.repo is not None
    
    @patch('commitizen_mcp_connector.gitpython_service.Repo')
    def test_init_invalid_repo(self, mock_repo):
        """Test initialization in non-git directory."""
        # Mock InvalidGitRepositoryError
        from git.exc import InvalidGitRepositoryError
        mock_repo.side_effect = InvalidGitRepositoryError("Not a git repo")
        
        with pytest.raises(NotAGitProjectError):
            GitService()


class TestGitServiceOperations:
    """Test GitService operations with mocked git."""
    
    @patch('commitizen_mcp_connector.gitpython_service.Repo')
    def setup_method(self, method, mock_repo):
        """Set up test with mocked git repository."""
        # Mock successful repo initialization
        mock_repo.return_value.git_dir = ".git"
        mock_repo.return_value.index.diff.return_value = []  # No staged files
        mock_repo.return_value.index.entries = {}  # No index entries
        self.service = GitService()
    
    def test_preview_commit_no_staged_files(self):
        """Test preview when no files are staged."""
        result = self.service.preview_commit("feat: test message")
        assert result["success"] is False
        assert "No staged changes" in result["error"]
    
    def test_execute_commit_requires_force(self):
        """Test that execute_commit requires force flag."""
        result = self.service.execute_commit("feat: test message")
        assert result["success"] is False
        assert "force_execute=True required" in result["error"]
        assert result["executed"] is False
    
    def test_add_files_requires_force(self):
        """Test that add_files requires force flag."""
        result = self.service.add_files("file1.py", "file2.py")
        assert result["success"] is False
        assert "force_execute=True required" in result["error"]
        assert result["executed"] is False


if __name__ == "__main__":
    pytest.main([__file__])
