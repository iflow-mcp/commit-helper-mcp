"""
Test MCP Server Problem Demonstration

This test demonstrates the current problem where the MCP server
defaults to operating in its source directory rather than the
target git repository where commits should be made.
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

from commitizen_mcp_connector.commitizen_service import CommitzenService
from commitizen_mcp_connector.gitpython_service import GitPythonService as GitService


class TestMCPServerProblemDemonstration:
    """Demonstrate the current MCP server repository targeting problem."""
    
    def setup_method(self):
        """Set up the problem scenario."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Simulate the actual MCP server source directory
        self.mcp_source_dir = Path(self.temp_dir) / "commitizen_mcp_connector"
        self.mcp_source_dir.mkdir(parents=True)
        
        # Create a fake git repo in the source directory (this is the problem!)
        subprocess.run(["git", "init"], cwd=self.mcp_source_dir, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=self.mcp_source_dir, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=self.mcp_source_dir, check=True)
        
        # Add a source file to the MCP server repo
        source_file = self.mcp_source_dir / "server_source.py"
        source_file.write_text("# MCP Server source code")
        subprocess.run(["git", "add", "server_source.py"], cwd=self.mcp_source_dir, check=True)
        
        # Simulate the target project directory (where user wants to commit)
        self.target_project = Path(self.temp_dir) / "user_project"
        self.target_project.mkdir(parents=True)
        
        # Initialize target project as git repo
        subprocess.run(["git", "init"], cwd=self.target_project, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=self.target_project, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=self.target_project, check=True)
        
        # Add user project files
        project_file = self.target_project / "user_code.py"
        project_file.write_text("# User's project code")
        subprocess.run(["git", "add", "user_code.py"], cwd=self.target_project, check=True)
        
        try:
            self.original_cwd = os.getcwd()
        except FileNotFoundError:
            # Handle case where current directory was deleted
            self.original_cwd = Path(__file__).parent.parent.absolute()
    
    def teardown_method(self):
        """Clean up."""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_current_problem_server_operates_in_source_directory(self):
        """Demonstrate the current problem: server operates in source directory."""
        # Simulate MCP server starting from its source directory
        os.chdir(self.mcp_source_dir)
        
        # Create CommitzenService (current implementation)
        service = CommitzenService()
        
        # The problem: service operates in the MCP source directory
        if service.git_enabled:
            status = service.get_repository_status()
            
            # This shows the problem - it's operating in the source directory
            assert Path(status["repository_path"]).resolve() == Path(self.mcp_source_dir).resolve()
            assert "server_source.py" in status["staged_files"]
            
            # User's project files are NOT visible
            assert "user_code.py" not in status["staged_files"]
            
            print(f"PROBLEM: Server is operating in {status['repository_path']}")
            print(f"PROBLEM: Staged files are {status['staged_files']}")
            print(f"PROBLEM: User's project at {self.target_project} is ignored!")
    
    def test_desired_behavior_server_should_target_user_project(self):
        """Show what the desired behavior should be."""
        # Server still runs from source directory
        os.chdir(self.mcp_source_dir)
        
        # But it should be able to target the user's project
        # This requires passing the target repository path
        target_service = GitService(repo_path=self.target_project)
        
        status = target_service.get_repository_status()
        
        # This is what we want - operations target user's project
        assert status["repository_path"] == str(self.target_project)
        assert "user_code.py" in status["staged_files"]
        assert "server_source.py" not in status["staged_files"]
        
        print(f"SOLUTION: Server targets {status['repository_path']}")
        print(f"SOLUTION: Staged files are {status['staged_files']}")
    
    def test_environment_variable_solution(self):
        """Test using environment variable to specify target repository."""
        # Set environment variable to target user's project
        os.environ["COMMITIZEN_REPO_PATH"] = str(self.target_project)
        
        try:
            # Server runs from source directory
            os.chdir(self.mcp_source_dir)
            
            # Create enhanced service that respects environment variable
            class EnvironmentAwareCommitzenService(CommitzenService):
                def __init__(self):
                    # Override to use environment variable for repo path
                    super().__init__()
                    
                    # Replace git service with environment-aware version
                    repo_path = os.environ.get("COMMITIZEN_REPO_PATH")
                    if repo_path and self.git_enabled:
                        try:
                            self.git_service = GitService(repo_path=repo_path)
                            print(f"Using environment repo path: {repo_path}")
                        except Exception as e:
                            print(f"Failed to use environment repo path: {e}")
            
            service = EnvironmentAwareCommitzenService()
            
            if service.git_enabled:
                status = service.get_repository_status()
                
                # Should target user's project, not source directory
                assert status["repository_path"] == str(self.target_project)
                assert "user_code.py" in status["staged_files"]
                assert "server_source.py" not in status["staged_files"]
                
                print(f"ENV SOLUTION: Targeting {status['repository_path']}")
        
        finally:
            if "COMMITIZEN_REPO_PATH" in os.environ:
                del os.environ["COMMITIZEN_REPO_PATH"]
    
    def test_mcp_tool_parameter_solution(self):
        """Test passing repository path as MCP tool parameter."""
        # Server runs from source directory
        os.chdir(self.mcp_source_dir)
        
        # Simulate MCP tool that accepts repo_path parameter
        def enhanced_get_git_status(repo_path=None):
            """Enhanced git status tool that accepts repo_path parameter."""
            if repo_path:
                service = GitService(repo_path=repo_path)
            else:
                service = GitService()  # Default behavior (current problem)
            
            return service.get_repository_status()
        
        # Test default behavior (shows the problem)
        default_status = enhanced_get_git_status()
        assert Path(default_status["repository_path"]).resolve() == Path(self.mcp_source_dir).resolve()
        assert "server_source.py" in default_status["staged_files"]
        
        # Test with explicit repo_path (shows the solution)
        targeted_status = enhanced_get_git_status(repo_path=str(self.target_project))
        assert targeted_status["repository_path"] == str(self.target_project)
        assert "user_code.py" in targeted_status["staged_files"]
        assert "server_source.py" not in targeted_status["staged_files"]
        
        print(f"TOOL SOLUTION: Can target {targeted_status['repository_path']}")
    
    def test_working_directory_context_solution(self):
        """Test using working directory context from MCP client."""
        # Server runs from source directory
        os.chdir(self.mcp_source_dir)
        
        # Simulate MCP client providing working directory context
        def enhanced_service_with_context(client_working_dir=None):
            """Service that uses client working directory context."""
            if client_working_dir:
                # Use client's working directory as target
                return GitService(repo_path=client_working_dir)
            else:
                # Fall back to current behavior
                return GitService()
        
        # Test with client context
        client_context_service = enhanced_service_with_context(
            client_working_dir=str(self.target_project)
        )
        
        status = client_context_service.get_repository_status()
        
        # Should target client's working directory
        assert status["repository_path"] == str(self.target_project)
        assert "user_code.py" in status["staged_files"]
        
        print(f"CONTEXT SOLUTION: Using client context {status['repository_path']}")


class TestRealWorldScenario:
    """Test a real-world scenario that demonstrates the problem."""
    
    def setup_method(self):
        """Set up real-world scenario."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Simulate user's home directory structure
        self.home_dir = Path(self.temp_dir) / "home" / "user"
        self.home_dir.mkdir(parents=True)
        
        # MCP server installed in a separate location
        self.mcp_install_dir = Path(self.temp_dir) / "opt" / "mcp_servers" / "commitizen"
        self.mcp_install_dir.mkdir(parents=True)
        
        # User's project directories
        self.project1 = self.home_dir / "projects" / "webapp"
        self.project2 = self.home_dir / "projects" / "api"
        
        for project in [self.project1, self.project2]:
            project.mkdir(parents=True)
            
            # Initialize as git repo
            subprocess.run(["git", "init"], cwd=project, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "User"], cwd=project, check=True)
            subprocess.run(["git", "config", "user.email", "user@example.com"], cwd=project, check=True)
            
            # Add project files
            project_file = project / f"{project.name}.py"
            project_file.write_text(f"# {project.name} code")
            subprocess.run(["git", "add", f"{project.name}.py"], cwd=project, check=True)
        
        self.original_cwd = os.getcwd()
    
    def teardown_method(self):
        """Clean up."""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_real_world_mcp_server_usage(self):
        """Test real-world MCP server usage scenario."""
        # MCP server runs from its installation directory
        os.chdir(self.mcp_install_dir)
        
        # User wants to commit in webapp project
        target_project = self.project1
        
        # Current problem: service defaults to MCP server directory
        # (which isn't even a git repo in real scenarios)
        try:
            default_service = CommitzenService()
            if default_service.git_enabled:
                # This would fail in real world since MCP install dir isn't a git repo
                pytest.fail("Should not have git enabled in MCP install directory")
        except:
            # Expected - MCP install directory is not a git repository
            pass
        
        # Solution: explicitly target user's project
        project_service = GitService(repo_path=target_project)
        status = project_service.get_repository_status()
        
        assert status["repository_path"] == str(target_project)
        assert "webapp.py" in status["staged_files"]
        
        # Test switching between projects
        api_service = GitService(repo_path=self.project2)
        api_status = api_service.get_repository_status()
        
        assert api_status["repository_path"] == str(self.project2)
        assert "api.py" in api_status["staged_files"]
        assert "webapp.py" not in api_status["staged_files"]
        
        print(f"REAL WORLD: Can target multiple projects from MCP server")
        print(f"  - Project 1: {status['repository_path']}")
        print(f"  - Project 2: {api_status['repository_path']}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
