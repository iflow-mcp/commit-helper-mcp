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

from commitizen_mcp_connector.git_service import (
    GitService, 
    sanitize_commit_message, 
    validate_file_path,
    GitOperationError,
    CommitValidationError
)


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
    
    @patch('commitizen_mcp_connector.git_service.is_git_project')
    @patch('commitizen_mcp_connector.git_service.os.chdir')
    @patch('commitizen_mcp_connector.git_service.os.getcwd')
    def test_init_valid_repo(self, mock_getcwd, mock_chdir, mock_is_git):
        """Test initialization in valid git repository."""
        mock_getcwd.return_value = "/current"
        mock_is_git.return_value = True
        
        service = GitService()
        assert service.repo_path is not None
        assert service._config is None  # Lazy loaded
    
    @patch('commitizen_mcp_connector.git_service.is_git_project')
    @patch('commitizen_mcp_connector.git_service.os.chdir')
    @patch('commitizen_mcp_connector.git_service.os.getcwd')
    def test_init_invalid_repo(self, mock_getcwd, mock_chdir, mock_is_git):
        """Test initialization in non-git directory."""
        mock_getcwd.return_value = "/current"
        mock_is_git.return_value = False
        
        with pytest.raises(NotAGitProjectError):
            GitService()


class TestGitServiceOperations:
    """Test GitService operations with mocked git."""
    
    @patch('commitizen_mcp_connector.git_service.is_git_project')
    @patch('commitizen_mcp_connector.git_service.os.chdir')
    @patch('commitizen_mcp_connector.git_service.os.getcwd')
    def setup_method(self, method, mock_getcwd, mock_chdir, mock_is_git):
        """Set up test with mocked git repository."""
        mock_getcwd.return_value = "/current"
        mock_is_git.return_value = True
        self.service = GitService()
    
    @patch('commitizen_mcp_connector.git_service.is_staging_clean')
    @patch('commitizen_mcp_connector.git_service.os.chdir')
    @patch('commitizen_mcp_connector.git_service.os.getcwd')
    def test_preview_commit_no_staged_files(self, mock_getcwd, mock_chdir, mock_staging_clean):
        """Test preview when no files are staged."""
        mock_getcwd.return_value = "/current"
        mock_staging_clean.return_value = True
        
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
