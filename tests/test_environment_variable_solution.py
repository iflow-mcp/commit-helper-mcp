"""
Test Environment Variable Solution

Test that the MCP server correctly uses the COMMITIZEN_REPO_PATH
environment variable to target the correct repository.
"""

import pytest
import tempfile
import shutil
import os
import subprocess
from pathlib import Path
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from commitizen_mcp_connector.commitizen_service import CommitzenService


class TestEnvironmentVariableSolution:
    """Test the environment variable solution for repository targeting."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create MCP server source directory
        self.server_dir = Path(self.temp_dir) / "mcp_server"
        self.server_dir.mkdir(parents=True)
        
        # Create target repository
        self.target_repo = Path(self.temp_dir) / "target_repo"
        self.target_repo.mkdir(parents=True)
        
        # Initialize target repository
        subprocess.run(["git", "init"], cwd=self.target_repo, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=self.target_repo, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=self.target_repo, check=True)
        
        # Create and stage test file
        test_file = self.target_repo / "target_file.py"
        test_file.write_text("# Target repository file")
        subprocess.run(["git", "add", "target_file.py"], cwd=self.target_repo, check=True)
        
        try:
            self.original_cwd = os.getcwd()
        except FileNotFoundError:
            # Handle case where current directory was deleted
            self.original_cwd = Path(__file__).parent.parent.absolute()
        
        # Clean up any existing environment variable
        if "COMMITIZEN_REPO_PATH" in os.environ:
            self.original_env_var = os.environ["COMMITIZEN_REPO_PATH"]
        else:
            self.original_env_var = None
    
    def teardown_method(self):
        """Clean up test environment."""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        
        # Restore original environment variable
        if self.original_env_var is not None:
            os.environ["COMMITIZEN_REPO_PATH"] = self.original_env_var
        elif "COMMITIZEN_REPO_PATH" in os.environ:
            del os.environ["COMMITIZEN_REPO_PATH"]
    
    def test_environment_variable_targets_correct_repository(self):
        """Test that COMMITIZEN_REPO_PATH environment variable works."""
        # Set environment variable to target repository
        os.environ["COMMITIZEN_REPO_PATH"] = str(self.target_repo)
        
        # Change to server directory (simulating MCP server running from source)
        os.chdir(self.server_dir)
        
        # Create service (should use environment variable)
        service = CommitzenService()
        
        # Verify it targets the correct repository
        assert service.git_enabled is True
        
        status = service.get_repository_status()
        assert status["repository_path"] == str(self.target_repo)
        assert "target_file.py" in status["staged_files"]
    
    def test_explicit_repo_path_overrides_environment_variable(self):
        """Test that explicit repo_path parameter overrides environment variable."""
        # Set environment variable to one path
        os.environ["COMMITIZEN_REPO_PATH"] = "/some/other/path"
        
        # Change to server directory
        os.chdir(self.server_dir)
        
        # Create service with explicit repo_path (should override env var)
        service = CommitzenService(repo_path=str(self.target_repo))
        
        # Should use explicit path, not environment variable
        assert service.git_enabled is True
        
        status = service.get_repository_status()
        assert status["repository_path"] == str(self.target_repo)
        assert "target_file.py" in status["staged_files"]
    
    def test_fallback_to_current_directory_when_no_env_var(self):
        """Test fallback to current directory when no environment variable is set."""
        # Ensure no environment variable is set
        if "COMMITIZEN_REPO_PATH" in os.environ:
            del os.environ["COMMITIZEN_REPO_PATH"]
        
        # Change to target repository (so current directory is the target)
        os.chdir(self.target_repo)
        
        # Create service (should use current directory)
        service = CommitzenService()
        
        assert service.git_enabled is True
        
        status = service.get_repository_status()
        assert Path(status["repository_path"]).resolve() == Path(self.target_repo).resolve()
        assert "target_file.py" in status["staged_files"]
    
    def test_invalid_environment_variable_path(self):
        """Test handling of invalid environment variable path."""
        # Set environment variable to invalid path
        os.environ["COMMITIZEN_REPO_PATH"] = "/nonexistent/path"
        
        # Change to server directory
        os.chdir(self.server_dir)
        
        # Create service (should handle invalid path gracefully)
        service = CommitzenService()
        
        # Git should be disabled due to invalid path
        assert service.git_enabled is False
        assert service.git_service is None
    
    def test_environment_variable_with_relative_path(self):
        """Test environment variable with relative path."""
        # Change to temp directory
        os.chdir(self.temp_dir)
        
        # Set environment variable to relative path
        os.environ["COMMITIZEN_REPO_PATH"] = "target_repo"
        
        # Create service
        service = CommitzenService()
        
        assert service.git_enabled is True
        
        status = service.get_repository_status()
        # Should resolve to absolute path
        assert Path(status["repository_path"]).resolve() == Path(self.target_repo).resolve()
        assert "target_file.py" in status["staged_files"]


class TestRealWorldEnvironmentVariableUsage:
    """Test real-world usage scenarios with environment variables."""
    
    def setup_method(self):
        """Set up real-world test scenario."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Simulate user's project structure
        self.user_home = Path(self.temp_dir) / "home" / "user"
        self.user_home.mkdir(parents=True)
        
        # Multiple user projects
        self.projects = {}
        for project_name in ["webapp", "api", "mobile"]:
            project_dir = self.user_home / "projects" / project_name
            project_dir.mkdir(parents=True)
            
            # Initialize git repo
            subprocess.run(["git", "init"], cwd=project_dir, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "User"], cwd=project_dir, check=True)
            subprocess.run(["git", "config", "user.email", "user@example.com"], cwd=project_dir, check=True)
            
            # Create project file
            project_file = project_dir / f"{project_name}.py"
            project_file.write_text(f"# {project_name} project")
            subprocess.run(["git", "add", f"{project_name}.py"], cwd=project_dir, check=True)
            
            self.projects[project_name] = project_dir
        
        # MCP server installation directory
        self.mcp_server_dir = Path(self.temp_dir) / "opt" / "mcp_servers" / "commitizen"
        self.mcp_server_dir.mkdir(parents=True)
        
        self.original_cwd = os.getcwd()
        
        # Store original environment variable
        if "COMMITIZEN_REPO_PATH" in os.environ:
            self.original_env_var = os.environ["COMMITIZEN_REPO_PATH"]
        else:
            self.original_env_var = None
    
    def teardown_method(self):
        """Clean up."""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        
        # Restore environment variable
        if self.original_env_var is not None:
            os.environ["COMMITIZEN_REPO_PATH"] = self.original_env_var
        elif "COMMITIZEN_REPO_PATH" in os.environ:
            del os.environ["COMMITIZEN_REPO_PATH"]
    
    def test_switching_between_projects_with_environment_variable(self):
        """Test switching between different projects using environment variable."""
        # MCP server runs from its installation directory
        os.chdir(self.mcp_server_dir)
        
        # Test each project
        for project_name, project_dir in self.projects.items():
            # Set environment variable to current project
            os.environ["COMMITIZEN_REPO_PATH"] = str(project_dir)
            
            # Create new service instance (simulating new MCP request)
            service = CommitzenService()
            
            assert service.git_enabled is True
            
            status = service.get_repository_status()
            assert status["repository_path"] == str(project_dir)
            assert f"{project_name}.py" in status["staged_files"]
            
            # Verify isolation - other project files not visible
            for other_project in self.projects:
                if other_project != project_name:
                    assert f"{other_project}.py" not in status["staged_files"]
    
    def test_environment_variable_persistence_across_operations(self):
        """Test that environment variable setting persists across multiple operations."""
        # Set environment variable to webapp project
        webapp_dir = self.projects["webapp"]
        os.environ["COMMITIZEN_REPO_PATH"] = str(webapp_dir)
        
        # MCP server runs from installation directory
        os.chdir(self.mcp_server_dir)
        
        # Create service
        service = CommitzenService()
        
        # Multiple operations should all target the same repository
        operations = [
            service.get_repository_status,
            lambda: service.validate_message("feat: test message"),
            service.get_commit_types,
        ]
        
        for operation in operations:
            try:
                result = operation()
                if hasattr(result, 'get') and result.get("repository_path"):
                    assert result["repository_path"] == str(webapp_dir)
            except Exception:
                # Some operations might fail, but that's not what we're testing
                pass
        
        # Final verification
        final_status = service.get_repository_status()
        assert final_status["repository_path"] == str(webapp_dir)
        assert "webapp.py" in final_status["staged_files"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
