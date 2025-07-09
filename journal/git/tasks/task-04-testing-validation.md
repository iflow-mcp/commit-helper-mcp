# Task 4: Testing and Validation (Minutes 45-60)

## Objective
Create comprehensive tests to validate git integration functionality and ensure safety mechanisms work correctly.

## Implementation

### Core Test Suite
**File**: `tests/test_git_integration.py`

```python
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

class TestGitService:
    """Test suite for GitService class functionality."""
    
    def test_git_service_init_valid_repo(self):
        """Test GitService initialization in valid git repository."""
        # Mock is_git_project or subprocess to return True
        # Initialize GitService
        # Assert service.repo_path is set correctly
        # Assert no exceptions raised
    
    def test_git_service_init_invalid_repo(self):
        """Test GitService initialization in non-git directory."""
        # Mock is_git_project or subprocess to return False
        # Assert NotAGitProjectError is raised
        # Verify error message is appropriate
    
    def test_get_staged_files_with_files(self):
        """Test getting staged files when files are staged."""
        # Mock git command or API to return file list
        # Call get_staged_files()
        # Assert correct file list returned
    
    def test_get_staged_files_empty(self):
        """Test getting staged files when no files staged."""
        # Mock git command or API to return empty
        # Call get_staged_files()
        # Assert empty list returned
    
    def test_preview_commit_basic(self):
        """Test basic commit preview functionality."""
        # Mock staged files
        # Call preview_commit() with test message
        # Assert preview contains:
        #   - message
        #   - staged_files
        #   - dry_run=True
        #   - git_command
    
    def test_preview_commit_with_stage_all(self):
        """Test commit preview with stage_all option."""
        # Mock unstaged files
        # Call preview_commit() with stage_all=True
        # Assert preview shows all files would be staged
    
    def test_execute_commit_safety_check(self):
        """Test that execute_commit requires force flag."""
        # Call execute_commit() with force=False
        # Assert operation returns error about requiring force
        # Assert no actual git command executed
    
    def test_execute_commit_dry_run_default(self):
        """Test that execute_commit defaults to dry_run."""
        # Call execute_commit() without dry_run parameter
        # Assert dry_run=True in response
        # Assert no actual git command executed
    
    def test_execute_commit_actual_execution(self):
        """Test actual commit execution with force and dry_run=False."""
        # Mock successful git commit
        # Call execute_commit() with force=True, dry_run=False
        # Assert commit was executed
        # Assert success response with commit hash
    
    def test_execute_commit_failure(self):
        """Test handling of git commit failures."""
        # Mock failed git commit
        # Call execute_commit() with force=True, dry_run=False
        # Assert failure response with error details

class TestCommitzenServiceGitIntegration:
    """Test integration of git functionality with CommitzenService."""
    
    def test_service_init_with_git(self):
        """Test CommitzenService initialization with git available."""
        # Mock GitService initialization success
        # Initialize CommitzenService
        # Assert git_enabled=True
        # Assert git_service is not None
    
    def test_service_init_without_git(self):
        """Test CommitzenService initialization without git."""
        # Mock GitService to raise NotAGitProjectError
        # Initialize CommitzenService
        # Assert git_enabled=False
        # Assert git_service is None
    
    def test_preview_commit_operation_with_validation(self):
        """Test preview operation with message validation."""
        # Mock valid message validation
        # Mock git preview
        # Call preview_commit_operation()
        # Assert combined validation and preview results
    
    def test_preview_commit_operation_invalid_message(self):
        """Test preview operation with invalid message."""
        # Mock invalid message validation
        # Call preview_commit_operation()
        # Assert error response about invalid message
    
    def test_execute_commit_operation_full_pipeline(self):
        """Test full commit execution pipeline."""
        # Mock message validation success
        # Mock git execution success
        # Call execute_commit_operation() with force=True
        # Assert successful execution with all validation steps

class TestMCPToolsGitIntegration:
    """Test MCP tools for git operations."""
    
    def test_get_git_status_enabled(self):
        """Test get_git_status tool when git is enabled."""
        # Mock service with git_enabled=True
        # Mock repository status
        # Call get_git_status()
        # Assert comprehensive status returned
    
    def test_get_git_status_disabled(self):
        """Test get_git_status tool when git is disabled."""
        # Mock service with git_enabled=False
        # Call get_git_status()
        # Assert error response with git_enabled=False
    
    def test_preview_git_commit_tool(self):
        """Test preview_git_commit MCP tool."""
        # Mock service preview operation
        # Call preview_git_commit() with test parameters
        # Assert preview response format
    
    def test_execute_git_commit_tool_safety(self):
        """Test execute_git_commit tool safety mechanisms."""
        # Call execute_git_commit() with force_execute=False
        # Assert safety error returned
        # Verify no actual execution occurred
    
    def test_execute_git_commit_tool_with_force(self):
        """Test execute_git_commit tool with force flag."""
        # Mock successful execution
        # Call execute_git_commit() with force_execute=True
        # Assert execution results returned
    
    def test_generate_and_commit_preview_only(self):
        """Test generate_and_commit tool in preview mode."""
        # Mock message generation
        # Mock commit preview
        # Call generate_and_commit() with preview_only=True
        # Assert combined generation and preview results
    
    def test_generate_and_commit_full_execution(self):
        """Test generate_and_commit tool with execution."""
        # Mock message generation
        # Mock commit execution
        # Call generate_and_commit() with preview_only=False
        # Assert full workflow execution

class TestSafetyMechanisms:
    """Test safety mechanisms and error handling."""
    
    def test_default_dry_run_behavior(self):
        """Test that operations default to dry-run mode."""
        # Test all git operations default to safe mode
        # Assert no actual git commands executed by default
    
    def test_force_flag_requirement(self):
        """Test that actual execution requires explicit force flag."""
        # Test all execution operations require force=True
        # Assert operations fail safely without force flag
    
    def test_message_validation_integration(self):
        """Test message validation in git operations."""
        # Test invalid messages are rejected
        # Test valid messages proceed to git operations
    
    def test_repository_validation(self):
        """Test repository state validation."""
        # Test operations fail in non-git directories
        # Test operations validate repository state
    
    def test_error_handling_consistency(self):
        """Test consistent error handling across operations."""
        # Test all operations return standardized error format
        # Test different error types are properly categorized

class TestWorkflowIntegration:
    """Test complete workflow scenarios."""
    
    def test_basic_commit_workflow(self):
        """Test complete basic commit workflow."""
        # 1. Generate commit message
        # 2. Preview commit
        # 3. Execute commit with approval
        # Assert each step works correctly
    
    def test_selective_file_commit_workflow(self):
        """Test selective file commit workflow."""
        # 1. Stage specific files
        # 2. Generate message
        # 3. Commit staged files
        # Assert workflow handles file selection
    
    def test_error_recovery_workflow(self):
        """Test workflow error handling and recovery."""
        # Test workflow handles various error conditions
        # Test recovery from validation failures
        # Test recovery from git operation failures
```

### Integration Test Suite
**File**: `tests/test_git_mcp_integration.py`

```python
class TestMCPGitIntegration:
    """Integration tests for MCP git functionality."""
    
    def test_mcp_server_git_tools_registration(self):
        """Test that git tools are properly registered with MCP server."""
        # Initialize MCP server
        # Assert git tools are available
        # Test tool discovery and metadata
    
    def test_end_to_end_commit_workflow(self):
        """Test complete end-to-end commit workflow through MCP."""
        # Use MCP client to call tools in sequence
        # Test realistic commit scenario
        # Verify all safety mechanisms work through MCP
    
    def test_mcp_error_handling(self):
        """Test error handling through MCP protocol."""
        # Test various error conditions through MCP
        # Verify error responses are properly formatted
        # Test error recovery scenarios
```

### Mock Utilities
**File**: `tests/conftest.py` (additions)

```python
@pytest.fixture
def mock_git_repo():
    """Mock git repository for testing."""
    # Create mock git repository structure
    # Mock common git operations
    # Return configured mock

@pytest.fixture
def mock_commitizen_service_with_git():
    """Mock CommitzenService with git integration."""
    # Create mock service with git enabled
    # Mock all git operations
    # Return configured service mock

@pytest.fixture
def sample_commit_data():
    """Sample commit data for testing."""
    return {
        "type": "feat",
        "subject": "add git integration",
        "body": "Implements git commit functionality with safety checks",
        "scope": "git",
        "breaking": False,
        "footer": "Closes #123"
    }
```

### Performance Tests
**File**: `tests/test_git_performance.py`

```python
class TestGitPerformance:
    """Performance tests for git operations."""
    
    def test_repository_status_performance(self):
        """Test performance of repository status operations."""
        # Measure time for get_repository_status()
        # Assert reasonable performance thresholds
    
    def test_large_repository_handling(self):
        """Test handling of repositories with many files."""
        # Mock large repository
        # Test staged file operations
        # Assert acceptable performance
    
    def test_concurrent_operations(self):
        """Test handling of concurrent git operations."""
        # Test multiple simultaneous operations
        # Verify thread safety
        # Assert no race conditions
```

## Test Execution Strategy

### Test Categories
1. **Unit Tests**: Individual component testing
2. **Integration Tests**: Component interaction testing  
3. **Safety Tests**: Security and safety mechanism testing
4. **Performance Tests**: Performance and scalability testing
5. **End-to-End Tests**: Complete workflow testing

### Test Execution Commands
```bash
# Run all git integration tests
pytest tests/test_git_integration.py -v

# Run safety mechanism tests specifically
pytest tests/test_git_integration.py::TestSafetyMechanisms -v

# Run performance tests
pytest tests/test_git_performance.py -v

# Run with coverage
pytest tests/test_git_integration.py --cov=src/commitizen_mcp_connector --cov-report=html
```

### Continuous Integration
```yaml
# Add to CI pipeline
- name: Test Git Integration
  run: |
    pytest tests/test_git_integration.py -v
    pytest tests/test_git_mcp_integration.py -v
```

## Validation Checklist

### Functionality Validation
- [ ] GitService initializes correctly in git repositories
- [ ] GitService fails safely in non-git directories
- [ ] Repository status operations work correctly
- [ ] Commit preview shows accurate information
- [ ] Commit execution works with proper safety checks
- [ ] Message validation integrates with git operations
- [ ] MCP tools are properly registered and accessible

### Safety Validation
- [ ] Operations default to dry-run mode
- [ ] Actual execution requires explicit force flags
- [ ] Invalid messages are rejected before git operations
- [ ] Repository validation prevents unsafe operations
- [ ] Error handling provides clear feedback
- [ ] No accidental commits possible through normal usage

### Integration Validation
- [ ] Git functionality integrates with existing CommitzenService
- [ ] MCP tools work correctly through protocol
- [ ] Workflow tools support multi-step processes
- [ ] Error responses are consistent across all tools
- [ ] Performance is acceptable for typical repositories

## Success Criteria
- [ ] All tests pass with >90% code coverage
- [ ] Safety mechanisms prevent accidental commits
- [ ] Git operations work reliably in various scenarios
- [ ] Error handling is comprehensive and user-friendly
- [ ] Performance meets acceptable thresholds
- [ ] Integration with existing functionality is seamless

## Next Steps
After successful testing and validation:
1. Update documentation with git functionality
2. Add usage examples and best practices
3. Consider additional safety features based on test results
4. Plan deployment and rollout strategy
