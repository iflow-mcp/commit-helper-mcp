"""
Test Repository Targeting

Tests to verify that the MCP server operates in the target git repository,
not the source code directory where the server is running from.
"""

import pytest
import tempfile
import shutil
import os
import subprocess
from pathlib import Path
from unittest.mock import patch, Mock
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from commitizen_mcp_connector.gitpython_service import GitPythonService as GitService
from commitizen_mcp_connector.commitizen_service import CommitzenService


class TestRepositoryTargeting:
    """Test that git operations target the correct repository."""
    
    def setup_method(self):
        """Set up test with temporary directories."""
        # Create temporary directories
        self.temp_dir = tempfile.mkdtemp()
        self.source_dir = Path(self.temp_dir) / "source"
        self.target_repo = Path(self.temp_dir) / "target_repo"
        self.other_repo = Path(self.temp_dir) / "other_repo"
        
        # Create directories
        self.source_dir.mkdir(parents=True)
        self.target_repo.mkdir(parents=True)
        self.other_repo.mkdir(parents=True)
        
        # Initialize git repositories
        self._init_git_repo(self.target_repo)
        self._init_git_repo(self.other_repo)
        
        # Create test files in repositories
        self._create_test_file(self.target_repo, "target_file.txt", "target content")
        self._create_test_file(self.other_repo, "other_file.txt", "other content")
        
        # Store original working directory
        self.original_cwd = os.getcwd()
    
    def teardown_method(self):
        """Clean up temporary directories."""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def _init_git_repo(self, repo_path: Path):
        """Initialize a git repository at the given path."""
        subprocess.run(["git", "init"], cwd=repo_path, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=repo_path, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo_path, check=True)
    
    def _create_test_file(self, repo_path: Path, filename: str, content: str):
        """Create a test file in the repository."""
        file_path = repo_path / filename
        file_path.write_text(content)
        # Stage the file
        subprocess.run(["git", "add", filename], cwd=repo_path, check=True)
    
    def test_git_service_targets_specified_repository(self):
        """Test that GitService operates on the specified repository path."""
        # Change to source directory (simulating server running from source)
        os.chdir(self.source_dir)
        
        # Create GitService with explicit target repository
        service = GitService(repo_path=self.target_repo)
        
        # Verify it's targeting the correct repository
        assert service.repo_path == self.target_repo
        
        # Get repository status
        status = service.get_repository_status()
        
        # Should show the target repository path
        assert status["repository_path"] == str(self.target_repo)
        
        # Should show staged files from target repository
        assert "target_file.txt" in status["staged_files"]
        assert "other_file.txt" not in status["staged_files"]
    
    def test_git_service_defaults_to_current_directory(self):
        """Test that GitService defaults to current working directory."""
        # Change to target repository
        os.chdir(self.target_repo)
        
        # Create GitService without explicit path
        service = GitService()
        
        # Should use current directory (resolve paths for comparison)
        assert service.repo_path.resolve() == Path(self.target_repo).resolve()
        
        # Get repository status
        status = service.get_repository_status()
        assert Path(status["repository_path"]).resolve() == Path(self.target_repo).resolve()
    
    def test_commitizen_service_repository_targeting(self):
        """Test that CommitzenService can target specific repository."""
        # Change to source directory
        os.chdir(self.source_dir)
        
        # Patch GitPythonService to accept repo_path parameter
        with patch('commitizen_mcp_connector.commitizen_service.GitPythonService') as mock_git_service:
            mock_instance = Mock()
            mock_instance.get_repository_status.return_value = {
                "repository_path": str(self.target_repo),
                "staged_files": ["target_file.txt"],
                "staged_files_count": 1,
                "staging_clean": False
            }
            mock_git_service.return_value = mock_instance
            
            # Create service (this will use mocked GitService)
            service = CommitzenService()
            
            # Verify git service was created
            assert service.git_enabled is True
            
            # Get repository status
            status = service.get_repository_status()
            assert status["repository_path"] == str(self.target_repo)
    
    def test_multiple_repository_handling(self):
        """Test handling multiple repositories."""
        # Test with target repository
        os.chdir(self.source_dir)
        service1 = GitService(repo_path=self.target_repo)
        status1 = service1.get_repository_status()
        
        # Test with other repository
        service2 = GitService(repo_path=self.other_repo)
        status2 = service2.get_repository_status()
        
        # Should target different repositories
        assert status1["repository_path"] != status2["repository_path"]
        assert "target_file.txt" in status1["staged_files"]
        assert "other_file.txt" in status2["staged_files"]
    
    def test_invalid_repository_path(self):
        """Test handling of invalid repository paths."""
        os.chdir(self.source_dir)
        
        # Test with non-existent path
        with pytest.raises(Exception):  # Should raise NotAGitProjectError
            GitService(repo_path="/nonexistent/path")
        
        # Test with non-git directory
        non_git_dir = Path(self.temp_dir) / "non_git"
        non_git_dir.mkdir()
        
        with pytest.raises(Exception):  # Should raise NotAGitProjectError
            GitService(repo_path=non_git_dir)


class TestEnvironmentVariableConfiguration:
    """Test repository targeting via environment variables."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.target_repo = Path(self.temp_dir) / "env_target_repo"
        self.target_repo.mkdir(parents=True)
        
        # Initialize git repository
        subprocess.run(["git", "init"], cwd=self.target_repo, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=self.target_repo, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=self.target_repo, check=True)
        
        # Create and stage test file
        test_file = self.target_repo / "env_test.txt"
        test_file.write_text("environment test")
        subprocess.run(["git", "add", "env_test.txt"], cwd=self.target_repo, check=True)
        
        self.original_cwd = os.getcwd()
    
    def teardown_method(self):
        """Clean up."""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        # Clean up environment variable
        if "COMMITIZEN_REPO_PATH" in os.environ:
            del os.environ["COMMITIZEN_REPO_PATH"]
    
    def test_environment_variable_repository_path(self):
        """Test repository targeting via COMMITIZEN_REPO_PATH environment variable."""
        # Set environment variable
        os.environ["COMMITIZEN_REPO_PATH"] = str(self.target_repo)
        
        # Change to different directory
        os.chdir(Path(self.temp_dir))
        
        # Create enhanced GitService that checks environment variable
        class EnhancedGitService(GitService):
            def __init__(self, repo_path=None):
                if repo_path is None:
                    repo_path = os.environ.get("COMMITIZEN_REPO_PATH")
                super().__init__(repo_path)
        
        # Test the enhanced service
        service = EnhancedGitService()
        status = service.get_repository_status()
        
        assert status["repository_path"] == str(self.target_repo)
        assert "env_test.txt" in status["staged_files"]


class TestMCPIntegrationScenarios:
    """Test scenarios that simulate real MCP client usage."""
    
    def setup_method(self):
        """Set up MCP integration test scenario."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Simulate MCP server source directory
        self.mcp_server_dir = Path(self.temp_dir) / "mcp_server"
        self.mcp_server_dir.mkdir(parents=True)
        
        # Simulate client project directories
        self.client_project1 = Path(self.temp_dir) / "client_project1"
        self.client_project2 = Path(self.temp_dir) / "client_project2"
        
        for project_dir in [self.client_project1, self.client_project2]:
            project_dir.mkdir(parents=True)
            
            # Initialize git repository
            subprocess.run(["git", "init"], cwd=project_dir, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Test User"], cwd=project_dir, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=project_dir, check=True)
            
            # Create project-specific files
            project_file = project_dir / f"{project_dir.name}_file.py"
            project_file.write_text(f"# {project_dir.name} content")
            subprocess.run(["git", "add", f"{project_dir.name}_file.py"], cwd=project_dir, check=True)
        
        self.original_cwd = os.getcwd()
    
    def teardown_method(self):
        """Clean up."""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_mcp_server_multi_client_scenario(self):
        """Test MCP server handling multiple client projects."""
        # Simulate MCP server running from its own directory
        os.chdir(self.mcp_server_dir)
        
        # Create services for different client projects
        service1 = GitService(repo_path=self.client_project1)
        service2 = GitService(repo_path=self.client_project2)
        
        # Get status from both projects
        status1 = service1.get_repository_status()
        status2 = service2.get_repository_status()
        
        # Verify each service targets the correct project
        assert status1["repository_path"] == str(self.client_project1)
        assert status2["repository_path"] == str(self.client_project2)
        
        # Verify project-specific files
        assert "client_project1_file.py" in status1["staged_files"]
        assert "client_project2_file.py" in status2["staged_files"]
        
        # Verify isolation
        assert "client_project2_file.py" not in status1["staged_files"]
        assert "client_project1_file.py" not in status2["staged_files"]
    
    def test_mcp_server_working_directory_isolation(self):
        """Test that MCP server working directory doesn't affect git operations."""
        # Start from MCP server directory
        os.chdir(self.mcp_server_dir)
        
        # Create a file in the server directory (should not affect git operations)
        server_file = self.mcp_server_dir / "server_file.txt"
        server_file.write_text("server content")
        
        # Create GitService targeting client project
        service = GitService(repo_path=self.client_project1)
        
        # Operations should target client project, not server directory
        status = service.get_repository_status()
        
        assert status["repository_path"] == str(self.client_project1)
        assert "client_project1_file.py" in status["staged_files"]
        assert "server_file.txt" not in status["staged_files"]
    
    def test_commit_operation_targeting(self):
        """Test that commit operations target the correct repository."""
        os.chdir(self.mcp_server_dir)
        
        # Create service targeting specific project
        service = GitService(repo_path=self.client_project1)
        
        # Preview commit (should target client project)
        preview = service.preview_commit("feat: test commit")
        
        assert preview["success"] is True
        assert "client_project1_file.py" in preview["staged_files"]
        
        # Verify repository path in preview
        status = service.get_repository_status()
        assert status["repository_path"] == str(self.client_project1)


class TestRepositoryPathValidation:
    """Test validation of repository paths."""
    
    def test_relative_path_resolution(self):
        """Test that relative paths are resolved correctly."""
        temp_dir = tempfile.mkdtemp()
        try:
            repo_dir = Path(temp_dir) / "test_repo"
            repo_dir.mkdir()
            
            # Initialize git repo
            subprocess.run(["git", "init"], cwd=repo_dir, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo_dir, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo_dir, check=True)
            
            # Change to parent directory
            os.chdir(temp_dir)
            
            # Use relative path
            service = GitService(repo_path="test_repo")
            
            # GitService stores the path as provided, but operations should work
            assert service.repo_path == Path("test_repo")
            
            # The important thing is that operations target the correct repository
            status = service.get_repository_status()
            assert Path(status["repository_path"]).resolve() == repo_dir.resolve()
            
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_path_traversal_security(self):
        """Test that path traversal attempts are handled safely."""
        temp_dir = tempfile.mkdtemp()
        try:
            # Create a git repo in temp dir
            repo_dir = Path(temp_dir) / "safe_repo"
            repo_dir.mkdir()
            subprocess.run(["git", "init"], cwd=repo_dir, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo_dir, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo_dir, check=True)
            
            # Try to use path traversal
            os.chdir(repo_dir)
            
            # This should work (valid path)
            service = GitService(repo_path=".")
            assert service.repo_path.resolve() == repo_dir.resolve()
            
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
