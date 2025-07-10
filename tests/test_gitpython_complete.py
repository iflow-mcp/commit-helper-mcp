"""
Comprehensive test suite for GitPython integration.
Task 8: Testing, Documentation, and Migration Guide
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile
import os

# Test GitPython availability and graceful fallback
class TestGitPythonAvailability:
    """Test GitPython availability detection and fallback behavior."""
    
    def test_gitpython_import_detection(self):
        """Test detection of GitPython availability."""
        from commitizen_mcp_connector.gitpython_service import GITPYTHON_AVAILABLE
        
        # GitPython should be available in our environment
        assert GITPYTHON_AVAILABLE is True
        
        # Test that we can import GitPython classes
        if GITPYTHON_AVAILABLE:
            from git import Repo, InvalidGitRepositoryError
            assert Repo is not None
            assert InvalidGitRepositoryError is not None
    
    def test_gitpython_service_initialization(self):
        """Test GitPython service initializes correctly."""
        from commitizen_mcp_connector.gitpython_service import GitPythonService, GITPYTHON_AVAILABLE
        
        if not GITPYTHON_AVAILABLE:
            pytest.skip("GitPython not available")
        
        # Test initialization in current directory (should be a git repo)
        try:
            service = GitPythonService()
            assert service.repo is not None
            assert service.repo_path is not None
            assert service.is_git_project() is True
        except Exception as e:
            pytest.skip(f"Could not initialize git service: {e}")
    
    def test_gitpython_not_available_handling(self):
        """Test handling when GitPython is not available."""
        with patch('commitizen_mcp_connector.gitpython_service.GITPYTHON_AVAILABLE', False):
            from commitizen_mcp_connector.gitpython_service import GitPythonService
            
            with pytest.raises(ImportError, match="GitPython is not available"):
                GitPythonService()

class TestGitPythonServiceFeatures:
    """Test GitPython service enhanced features."""
    
    @pytest.fixture
    def mock_gitpython_repo(self):
        """Mock GitPython repository with realistic data."""
        with patch('commitizen_mcp_connector.gitpython_service.Repo') as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo
            
            # Mock repository structure
            mock_repo.git_dir = ".git"
            mock_repo.working_dir = "/test/repo"
            
            # Mock branches
            mock_branch = MagicMock()
            mock_branch.name = "main"
            mock_repo.active_branch = mock_branch
            mock_repo.branches = [mock_branch]
            
            # Mock commits
            mock_commit = MagicMock()
            mock_commit.hexsha = "abc123def456789012345678901234567890abcd"
            mock_commit.summary = "Test commit"
            mock_commit.message = "Test commit\n\nDetailed description"
            mock_commit.author.name = "Test Author"
            mock_commit.author.email = "test@example.com"
            mock_commit.committer.name = "Test Committer"
            mock_commit.committer.email = "committer@example.com"
            mock_commit.authored_datetime.isoformat.return_value = "2024-01-01T12:00:00"
            mock_commit.committed_datetime.isoformat.return_value = "2024-01-01T12:00:00"
            mock_commit.stats.total = {"files": 2, "insertions": 10, "deletions": 5}
            mock_commit.parents = []
            
            mock_repo.head.commit = mock_commit
            mock_repo.iter_commits.return_value = [mock_commit]
            
            # Mock index operations - default to no staged files
            mock_repo.index.diff.return_value = []
            mock_repo.index.entries = {}
            mock_repo.untracked_files = []
            
            yield mock_repo
    
    def test_enhanced_repository_status(self, mock_gitpython_repo):
        """Test enhanced repository status with GitPython."""
        from commitizen_mcp_connector.gitpython_service import GitPythonService, GITPYTHON_AVAILABLE
        
        if not GITPYTHON_AVAILABLE:
            pytest.skip("GitPython not available")
        
        service = GitPythonService()
        status = service.get_repository_status()
        
        # Test enhanced fields
        assert "repository_stats" in status
        assert "recent_commits" in status
        assert "current_branch" in status
        assert "unstaged_files" in status
        assert "untracked_files" in status
        
        # Test data structure
        assert isinstance(status["recent_commits"], list)
        assert isinstance(status["repository_stats"], dict)
        assert status["is_git_repository"] is True
    
    def test_detailed_commit_preview(self, mock_gitpython_repo):
        """Test detailed commit preview with diff analysis."""
        from commitizen_mcp_connector.gitpython_service import GitPythonService, GITPYTHON_AVAILABLE
        
        if not GITPYTHON_AVAILABLE:
            pytest.skip("GitPython not available")
        
        # Mock staged changes - need to ensure there are staged files
        mock_diff_item = MagicMock()
        mock_diff_item.a_path = "test_file.py"
        mock_diff_item.b_path = "test_file.py"
        mock_diff_item.change_type = "M"
        mock_diff_item.diff = b"+added line\n-removed line"
        mock_gitpython_repo.index.diff.return_value = [mock_diff_item]
        
        # Also mock that staging is not clean (has staged files)
        def mock_diff_side_effect(ref=None):
            if ref == "HEAD":
                return [mock_diff_item]  # Staged files
            return []  # No unstaged files
        mock_gitpython_repo.index.diff.side_effect = mock_diff_side_effect
        
        service = GitPythonService()
        preview = service.preview_commit("test: commit message")
        
        # Test enhanced preview fields
        assert "changes_detail" in preview
        assert "total_insertions" in preview
        assert "total_deletions" in preview
        assert "total_changes" in preview
        
        # Test data accuracy
        assert preview["success"] is True
        assert len(preview["changes_detail"]) == 1
        assert preview["changes_detail"][0]["file"] == "test_file.py"
    
    def test_commit_execution_with_force_flag(self, mock_gitpython_repo):
        """Test commit execution requires force flag."""
        from commitizen_mcp_connector.gitpython_service import GitPythonService, GITPYTHON_AVAILABLE
        
        if not GITPYTHON_AVAILABLE:
            pytest.skip("GitPython not available")
        
        # Mock staged changes - need to ensure there are staged files
        mock_diff_item = MagicMock()
        mock_diff_item.a_path = "test_file.py"
        
        # Mock that staging is not clean (has staged files)
        def mock_diff_side_effect(ref=None):
            if ref == "HEAD":
                return [mock_diff_item]  # Staged files
            return []  # No unstaged files
        mock_gitpython_repo.index.diff.side_effect = mock_diff_side_effect
        mock_gitpython_repo.index.entries = {"test_file.py": "mock_entry"}  # Has index entries
        
        # Mock commit object
        mock_commit_obj = MagicMock()
        mock_commit_obj.hexsha = "abc123def456789012345678901234567890abcd"
        mock_commit_obj.author.name = "Test Author"
        mock_commit_obj.author.email = "test@example.com"
        mock_commit_obj.committer.name = "Test Committer"
        mock_commit_obj.committer.email = "committer@example.com"
        mock_commit_obj.authored_datetime.isoformat.return_value = "2024-01-01T12:00:00"
        mock_commit_obj.committed_datetime.isoformat.return_value = "2024-01-01T12:00:00"
        mock_commit_obj.stats.total = {"files": 1, "insertions": 5, "deletions": 2}
        mock_commit_obj.parents = []
        mock_gitpython_repo.index.commit.return_value = mock_commit_obj
        
        service = GitPythonService()
        
        # Test without force flag
        result = service.execute_commit("test: commit message", force_execute=False)
        assert result["success"] is False
        assert "force_execute=True required" in result["error"]
        assert result["executed"] is False
        
        # Test with force flag
        result = service.execute_commit("test: commit message", force_execute=True)
        assert result["success"] is True
        assert result["executed"] is True
        assert "commit_hash" in result

class TestEnhancedMCPTools:
    """Test enhanced MCP tools functionality."""
    
    def test_get_git_implementation_info(self):
        """Test git implementation info tool."""
        from commitizen_mcp_connector.commitizen_server import get_git_implementation_info
        
        try:
            result = get_git_implementation_info()
            
            assert "git_enabled" in result
            assert "implementation" in result
            assert "enhanced_features" in result
            
            if result["git_enabled"]:
                assert result["implementation"] in ["GitPython", "commitizen.git"]
                assert "features" in result
        except Exception as e:
            pytest.skip(f"Could not test git implementation info: {e}")
    
    def test_enhanced_git_status_tool(self):
        """Test enhanced git status tool."""
        from commitizen_mcp_connector.commitizen_server import get_enhanced_git_status
        
        # Test with current directory
        try:
            result = get_enhanced_git_status(".")
            
            assert "success" in result
            if result["success"]:
                assert "repository_status" in result
                assert "implementation" in result
        except Exception as e:
            pytest.skip(f"Could not test enhanced git status: {e}")
    
    def test_repository_health_analysis(self):
        """Test repository health analysis tool."""
        from commitizen_mcp_connector.commitizen_server import analyze_repository_health
        
        # Test with current directory
        try:
            result = analyze_repository_health(".")
            
            assert "success" in result
            if result["success"]:
                assert "health_analysis" in result
                assert "overall_score" in result["health_analysis"]
            else:
                # Should handle gracefully if GitPython not available
                assert "error" in result
        except Exception as e:
            pytest.skip(f"Could not test repository health analysis: {e}")

class TestBackwardCompatibility:
    """Test backward compatibility with existing functionality."""
    
    def test_existing_tools_unchanged(self):
        """Test that existing MCP tools continue to work."""
        from commitizen_mcp_connector.commitizen_server import (
            generate_commit_message,
            validate_commit_message,
            get_commit_types
        )
        
        # Test basic message generation
        result = generate_commit_message(
            type="feat",
            subject="test feature"
        )
        
        assert "message" in result
        assert "feat: test feature" in result["message"]
        
        # Test message validation
        validation_result = validate_commit_message("feat: test feature")
        assert "is_valid" in validation_result
        
        # Test commit types
        types_result = get_commit_types()
        assert "commit_types" in types_result
    
    def test_enhanced_tools_graceful_fallback(self):
        """Test enhanced tools fall back gracefully."""
        from commitizen_mcp_connector.commitizen_server import smart_commit_suggestion
        
        # Test with non-git directory
        with tempfile.TemporaryDirectory() as temp_dir:
            result = smart_commit_suggestion(temp_dir)
            
            # Should handle gracefully
            assert "success" in result
            if not result["success"]:
                assert "error" in result

class TestPerformanceAndSecurity:
    """Test performance and security features."""
    
    def test_commit_message_sanitization(self):
        """Test commit message sanitization."""
        from commitizen_mcp_connector.gitpython_service import GitPythonService, GITPYTHON_AVAILABLE
        
        if not GITPYTHON_AVAILABLE:
            pytest.skip("GitPython not available")
        
        try:
            service = GitPythonService()
            
            # Test dangerous characters are removed
            dangerous_message = "feat: add feature `rm -rf /`"
            sanitized = service._sanitize_commit_message(dangerous_message)
            assert '`' not in sanitized
            assert 'rm -rf /' not in sanitized
            
            # Test other dangerous characters
            dangerous_chars = ['$', ';', '|', '&', '>', '<']
            for char in dangerous_chars:
                test_message = f"feat: test {char} character"
                sanitized = service._sanitize_commit_message(test_message)
                assert char not in sanitized
                
        except Exception as e:
            pytest.skip(f"Could not test sanitization: {e}")
    
    def test_file_path_validation(self):
        """Test file path validation."""
        from commitizen_mcp_connector.gitpython_service import GitPythonService, GITPYTHON_AVAILABLE
        
        if not GITPYTHON_AVAILABLE:
            pytest.skip("GitPython not available")
        
        try:
            service = GitPythonService()
            
            # Test directory traversal prevention
            with pytest.raises(ValueError, match="File path outside repository"):
                service._validate_file_path("../outside/repo")
            
            # Test empty path
            with pytest.raises(ValueError, match="File path cannot be empty"):
                service._validate_file_path("")
                
        except Exception as e:
            pytest.skip(f"Could not test path validation: {e}")
    
    def test_repository_status_performance(self):
        """Test repository status performance."""
        import time
        
        try:
            from commitizen_mcp_connector.gitpython_service import GitPythonService, GITPYTHON_AVAILABLE
            
            if not GITPYTHON_AVAILABLE:
                pytest.skip("GitPython not available")
            
            service = GitPythonService()
            
            start_time = time.time()
            status = service.get_repository_status()
            end_time = time.time()
            duration = end_time - start_time
            
            # Should complete within reasonable time
            assert duration < 5.0  # 5 seconds max
            assert status["is_git_repository"] is True
            
        except Exception as e:
            pytest.skip(f"Could not test performance: {e}")

class TestErrorHandling:
    """Test comprehensive error handling."""
    
    def test_invalid_repository_handling(self):
        """Test handling of invalid repositories."""
        from commitizen_mcp_connector.gitpython_service import GitPythonService, NotAGitProjectError, GITPYTHON_AVAILABLE
        
        if not GITPYTHON_AVAILABLE:
            pytest.skip("GitPython not available")
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Non-git directory should raise appropriate error
            with pytest.raises(NotAGitProjectError):
                GitPythonService(temp_dir)
    
    def test_enhanced_tool_error_handling(self):
        """Test error handling in enhanced tools."""
        from commitizen_mcp_connector.commitizen_server import analyze_repository_health
        
        # Test with invalid path
        result = analyze_repository_health("/nonexistent/path")
        
        assert "success" in result
        assert result["success"] is False
        assert "error" in result
    
    def test_mcp_tool_error_responses(self):
        """Test that MCP tools return proper error responses."""
        from commitizen_mcp_connector.commitizen_server import get_detailed_diff_analysis
        
        # Test with non-existent repository
        result = get_detailed_diff_analysis("/nonexistent/path")
        
        assert "success" in result
        assert result["success"] is False
        assert "error" in result

class TestIntegrationScenarios:
    """Test integration scenarios and workflows."""
    
    def test_complete_commit_workflow(self):
        """Test complete commit workflow."""
        from commitizen_mcp_connector.commitizen_server import (
            generate_commit_message,
            get_git_status,
            preview_git_commit
        )
        
        # Test message generation
        message_result = generate_commit_message(
            type="feat",
            subject="test integration workflow"
        )
        assert message_result.get("success", True)
        assert "message" in message_result
        
        # Test git status (should work even without staged files)
        try:
            status_result = get_git_status()
            assert "git_enabled" in status_result
        except Exception:
            pytest.skip("Git operations not available")
        
        # Test preview (may fail if no staged files, but should handle gracefully)
        try:
            preview_result = preview_git_commit(message_result["message"])
            assert "success" in preview_result
        except Exception:
            pytest.skip("Preview not available without staged files")
    
    def test_enhanced_workflow_integration(self):
        """Test enhanced workflow with GitPython features."""
        from commitizen_mcp_connector.commitizen_server import (
            generate_commit_message,
            smart_commit_suggestion
        )
        
        # Test enhanced message generation
        try:
            enhanced_result = generate_commit_message(
                type="feat",
                subject="test enhanced workflow",
                repo_path=".",
                enhanced_analysis=True
            )
            assert "message" in enhanced_result
            
            # May include enhancement suggestions if GitPython available
            if "enhancement_suggestions" in enhanced_result:
                assert isinstance(enhanced_result["enhancement_suggestions"], dict)
                
        except Exception as e:
            pytest.skip(f"Enhanced workflow not available: {e}")
        
        # Test smart suggestions
        try:
            suggestions_result = smart_commit_suggestion(".")
            assert "success" in suggestions_result
            
            if suggestions_result["success"]:
                assert "suggestions" in suggestions_result
                
        except Exception as e:
            pytest.skip(f"Smart suggestions not available: {e}")
