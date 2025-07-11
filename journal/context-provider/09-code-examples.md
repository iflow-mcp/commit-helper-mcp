# Code Examples: Global Context Provider

## Basic Usage Examples

### 1. Simple Tool Without Repository Parameter

```python
# Before: Required explicit repo_path
@mcp.tool()
def get_git_status(repo_path: str) -> Dict[str, Any]:
    """Get git status - requires repo_path."""
    service = CommitzenService(repo_path=repo_path)
    return service.get_repository_status()

# After: Optional repo_path with automatic detection
@mcp.tool()
def get_git_status(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Get git status - automatically detects repository."""
    if repo_path is None:
        is_valid, error_response = validate_git_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    
    service = CommitzenService(repo_path=repo_path)
    return service.get_repository_status()
```

### 2. Handling Different Repository Types

```python
@mcp.tool()
def analyze_repository(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Analyze repository with graceful degradation."""
    # Validate basic repository access
    if repo_path is None:
        is_valid, error_response = validate_repository_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    
    # Get context for more information
    context = context_provider.get_context()
    
    result = {
        "repository_path": repo_path,
        "is_git_repository": context.is_git_repository,
        "analysis": {}
    }
    
    # Provide different analysis based on repository type
    if context.is_git_repository:
        # Full git analysis
        result["analysis"]["type"] = "git"
        result["analysis"]["branch"] = context.branch_name
        result["analysis"]["commit_count"] = context.commit_count
    else:
        # Basic directory analysis
        result["analysis"]["type"] = "directory"
        result["analysis"]["file_count"] = len(os.listdir(repo_path))
    
    return create_success_response(result)
```

## Testing Examples

### 3. Unit Test with Mock Context

```python
def test_tool_with_invalid_repository():
    """Test tool behavior with invalid repository."""
    # Create test context with invalid repository
    with temporary_provider(
        repository_path="/invalid/path",
        is_valid=False,
        validation_error="Repository path does not exist"
    ):
        # Call tool without repo_path
        result = get_git_status()
        
        # Verify error response
        assert result["success"] is False
        assert "Repository path does not exist" in result["error"]
        assert result["error_type"] == "RepositoryError"
```

### 4. Testing Permission Errors

```python
@patch("os.access")
@patch("pathlib.Path.exists")
@patch("pathlib.Path.is_dir")
def test_permission_denied(mock_is_dir, mock_exists, mock_access):
    """Test handling of permission denied errors."""
    # Mock filesystem checks
    mock_exists.return_value = True
    mock_is_dir.return_value = True
    mock_access.return_value = False  # No read access
    
    # Create provider and validate
    provider = TestableGlobalContextProvider.create_test_instance(
        repository_path="/restricted/path"
    )
    
    # Validate repository
    is_valid, error = provider.validate_repository_for_operation()
    
    # Verify permission error handling
    assert is_valid is False
    assert isinstance(error, RepositoryError)
    assert "No read access" in str(error)
```

### 5. Integration Test with Real Repository

```python
@pytest.mark.integration
def test_with_real_git_repository(git_repo_with_commits):
    """Test context provider with real git repository."""
    # Set environment to use test repository
    os.environ["COMMITIZEN_REPO_PATH"] = str(git_repo_with_commits.working_dir)
    
    # Reset context provider to pick up environment
    TestableGlobalContextProvider.reset()
    
    # Call tool without explicit repo_path
    result = get_enhanced_git_status()
    
    # Verify successful operation
    assert result["success"] is True
    assert result["repository_status"]["is_git_repository"] is True
    assert result["repository_path"] == str(git_repo_with_commits.working_dir)
```

## Advanced Usage

### 6. Multi-Repository Workflow

```python
def process_multiple_repositories(repo_paths: List[str]) -> Dict[str, Any]:
    """Process multiple repositories with different contexts."""
    results = {}
    
    for repo_path in repo_paths:
        # Process each repository with its own context
        result = analyze_repository(repo_path=repo_path)
        results[repo_path] = result
    
    # Return to original context
    TestableGlobalContextProvider.reset()
    
    return create_success_response({"repositories": results})
```

### 7. Custom Context for Testing

```python
@pytest.fixture
def mock_git_context():
    """Fixture providing mock git repository context."""
    context_params = {
        "repository_path": "/test/repo",
        "is_valid": True,
        "is_git_repository": True,
        "git_enabled": True,
        "branch_name": "feature/test",
        "commit_count": 42
    }
    
    provider = TestableGlobalContextProvider.create_test_instance(**context_params)
    yield provider
    TestableGlobalContextProvider.reset()

def test_with_mock_git_context(mock_git_context):
    """Test using mock git context."""
    # Context is already set up by fixture
    result = get_git_status()
    
    assert result["success"] is True
    assert result["repository_path"] == "/test/repo"
```

### 8. Error Recovery Example

```python
@mcp.tool()
def safe_git_operation(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Git operation with comprehensive error handling."""
    try:
        # Validate repository
        if repo_path is None:
            is_valid, error_response = validate_git_for_operation()
            if not is_valid:
                # Provide helpful recovery suggestions
                error_response["recovery_suggestions"] = [
                    "Ensure you're in a git repository",
                    "Run 'git init' to initialize a repository",
                    "Check file permissions with 'ls -la'"
                ]
                return error_response
            repo_path = get_repository_path()
        
        # Perform operation
        service = CommitzenService(repo_path=repo_path)
        result = service.some_git_operation()
        
        return create_success_response(result)
        
    except PermissionError as e:
        return create_error_response(
            RepositoryError(
                "Permission denied accessing repository",
                repo_path=repo_path,
                cause=e
            )
        )
    except Exception as e:
        return create_error_response(
            ServiceError(
                "Unexpected error in git operation",
                service_name="git_operation",
                cause=e
            )
        )
```

## Performance Optimization

### 9. Caching Context

```python
class CachedContextProvider(TestableGlobalContextProvider):
    """Context provider with caching for performance."""
    
    def __init__(self):
        super().__init__()
        self._validation_cache = {}
        self._cache_ttl = 300  # 5 minutes
    
    def _validate_repository(self, repo_path: str):
        """Validate with caching."""
        cache_key = f"{repo_path}:{time.time() // self._cache_ttl}"
        
        if cache_key in self._validation_cache:
            # Use cached validation result
            cached = self._validation_cache[cache_key]
            self._context.is_valid = cached["is_valid"]
            self._context.validation_error = cached.get("error")
            return
        
        # Perform validation
        super()._validate_repository(repo_path)
        
        # Cache result
        self._validation_cache[cache_key] = {
            "is_valid": self._context.is_valid,
            "error": self._context.validation_error
        }
```

## Migration Examples

### 10. Gradual Migration Strategy

```python
# Phase 1: Make repo_path optional with fallback
@mcp.tool()
def existing_tool(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Existing tool with optional repo_path for backward compatibility."""
    # Support both old and new usage
    if repo_path is None:
        # New behavior: use context provider
        repo_path = get_repository_path()
    
    # Original implementation continues to work
    return original_implementation(repo_path)

# Phase 2: Add validation
@mcp.tool()
def existing_tool_v2(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Enhanced with validation."""
    if repo_path is None:
        is_valid, error_response = validate_repository_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    
    return original_implementation(repo_path)

# Phase 3: Full context integration
@mcp.tool()
def existing_tool_v3(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Fully integrated with context provider."""
    if repo_path is None:
        is_valid, error_response = validate_git_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    
    # Use additional context information
    context = context_provider.get_context()
    if context.branch_name == "main":
        # Special handling for main branch
        pass
    
    return enhanced_implementation(repo_path, context)
