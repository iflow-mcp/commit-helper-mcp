# FAQ & Troubleshooting Guide

## Frequently Asked Questions

### Q1: Will this break my existing code?

**A:** No! The Global Context Provider is designed with full backward compatibility. All existing code that passes explicit `repo_path` parameters will continue to work exactly as before. The context provider only activates when `repo_path` is not provided.

### Q2: How does the context provider determine which repository to use?

**A:** The context provider uses a priority system:
1. **Explicit parameter** - If you pass `repo_path`, it always takes precedence
2. **MCP client context** - If the client provides repository information
3. **Environment variable** - `COMMITIZEN_REPO_PATH` if set
4. **Current directory** - Falls back to where the MCP server is running

### Q3: What happens if I'm not in a git repository?

**A:** The context provider handles this gracefully:
- For git-specific operations: Returns a clear error message with suggestions
- For general operations: May work with limited functionality
- The error response includes recovery suggestions like "Run 'git init' to initialize a repository"

### Q4: Can I use different repositories in the same session?

**A:** Yes! You have several options:
- Pass explicit `repo_path` to override the context
- Set `COMMITIZEN_REPO_PATH` environment variable
- Use the context provider's API to switch contexts programmatically

### Q5: How does this work with parallel/concurrent operations?

**A:** The Thread-Local Singleton pattern ensures each thread has its own isolated context. This means:
- Parallel tests won't interfere with each other
- Concurrent operations can work on different repositories
- Each thread maintains its own repository context

## Common Issues & Solutions

### Issue 1: "Repository path does not exist"

**Symptoms:**
```json
{
  "success": false,
  "error": "Repository path does not exist: /some/path",
  "error_type": "RepositoryError"
}
```

**Solutions:**
1. Verify the path exists: `ls -la /some/path`
2. Check for typos in the path
3. Ensure you're using absolute paths
4. Set `COMMITIZEN_REPO_PATH` to the correct path

### Issue 2: "No read access to repository"

**Symptoms:**
```json
{
  "success": false,
  "error": "No read access to repository: /restricted/path",
  "error_type": "RepositoryError"
}
```

**Solutions:**
1. Check file permissions: `ls -la /restricted/path`
2. Fix permissions: `chmod +r /restricted/path`
3. Run the MCP server with appropriate user permissions
4. Use `sudo` if necessary (not recommended for production)

### Issue 3: "Not a git repository"

**Symptoms:**
```json
{
  "success": false,
  "error": "Not a git repository - git operations not available",
  "error_type": "RepositoryError"
}
```

**Solutions:**
1. Initialize git: `git init`
2. Verify .git directory exists: `ls -la .git`
3. Check if you're in a subdirectory of a git repo
4. Use a tool that doesn't require git

### Issue 4: Context not updating after environment change

**Symptoms:**
- Changed `COMMITIZEN_REPO_PATH` but still using old path
- Context seems "stuck" on previous repository

**Solutions:**
```python
# Reset the context provider
from commit_helper_mcp.context.provider import context_provider
context_provider.reset()

# Or restart the MCP server
```

### Issue 5: Tests interfering with each other

**Symptoms:**
- Tests pass individually but fail when run together
- Random test failures
- Context bleeding between tests

**Solutions:**
```python
# Use the test fixture properly
@pytest.fixture(autouse=True)
def reset_context():
    """Reset context before and after each test."""
    TestableGlobalContextProvider.reset()
    yield
    TestableGlobalContextProvider.reset()

# Or use the context manager
def test_something():
    with temporary_provider(repository_path="/test/path"):
        # Test code here
        pass
```

## Debugging Tips

### 1. Enable Debug Logging

```python
import logging
logging.getLogger("commit_helper_mcp.context").setLevel(logging.DEBUG)
```

### 2. Inspect Current Context

```python
from commit_helper_mcp.context.provider import context_provider

# Get current context
context = context_provider.get_context()
print(f"Repository: {context.repository_path}")
print(f"Valid: {context.is_valid}")
print(f"Git enabled: {context.git_enabled}")
print(f"Error: {context.validation_error}")
```

### 3. Check Thread Information

```python
import threading
print(f"Current thread: {threading.current_thread().name}")
print(f"Thread ID: {threading.get_ident()}")
```

### 4. Verify Environment Variables

```python
import os
print(f"COMMITIZEN_REPO_PATH: {os.environ.get('COMMITIZEN_REPO_PATH', 'Not set')}")
print(f"Current directory: {os.getcwd()}")
```

## Performance Considerations

### Repository Validation Overhead

**Issue:** Validation happens on every operation

**Solution:** Implement caching (shown in code examples) or use explicit `repo_path` for performance-critical paths

### Thread-Local Storage

**Issue:** Memory usage in long-running processes with many threads

**Solution:** Periodically reset unused contexts:
```python
# In a cleanup task
TestableGlobalContextProvider.reset()
```

## Migration Checklist

When migrating existing code:

- [ ] Make `repo_path` optional in tool signatures
- [ ] Add validation before using the path
- [ ] Update documentation to mention automatic detection
- [ ] Add tests for both explicit and automatic paths
- [ ] Consider adding context-aware features
- [ ] Update error messages to be more helpful

## Best Practices

1. **Always validate before operations**
   ```python
   if repo_path is None:
       is_valid, error_response = validate_git_for_operation()
       if not is_valid:
           return error_response
   ```

2. **Provide helpful error messages**
   ```python
   error_response["suggestions"] = [
       "Ensure you're in a git repository",
       "Check file permissions"
   ]
   ```

3. **Use appropriate validation level**
   - `validate_repository_for_operation()` - Basic directory access
   - `validate_git_for_operation()` - Requires git repository

4. **Test with various contexts**
   - Valid git repository
   - Non-git directory
   - Invalid path
   - No permissions
   - Nested repositories

## Getting Help

If you encounter issues not covered here:

1. Check the debug logs
2. Verify your environment setup
3. Review the test examples
4. Open an issue with:
   - Error message
   - Context information (use debug inspection)
   - Minimal reproduction code
   - Environment details
