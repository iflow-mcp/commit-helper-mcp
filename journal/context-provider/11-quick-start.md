# Quick Start Guide: Global Context Provider

## For Users

### What Changes for You?

**Nothing!** If you're already using Commit Helper MCP, everything continues to work exactly as before. The Global Context Provider is fully backward compatible.

### New Capability: Automatic Repository Detection

You can now omit the repository path in your operations:

```python
# Old way (still works)
result = commit_helper.get_git_status(repo_path="/path/to/repo")

# New way (automatic detection)
result = commit_helper.get_git_status()
```

### Setting Default Repository

Set the `COMMITIZEN_REPO_PATH` environment variable:

```bash
export COMMITIZEN_REPO_PATH=/path/to/your/repo
```

## For Developers

### 1. Making a Tool Context-Aware (5 minutes)

Transform an existing tool to use automatic repository detection:

```python
# Step 1: Import helpers
from ..context.provider import get_repository_path, validate_git_for_operation

# Step 2: Make repo_path optional
@mcp.tool()
def your_tool(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Your tool with automatic repository detection."""
    
    # Step 3: Add validation
    if repo_path is None:
        is_valid, error_response = validate_git_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    
    # Step 4: Use repo_path as before
    return your_implementation(repo_path)
```

### 2. Testing Your Context-Aware Tool (3 minutes)

```python
def test_your_tool_with_context():
    """Test with automatic repository detection."""
    # Set up test context
    with temporary_provider(
        repository_path="/test/repo",
        is_valid=True,
        is_git_repository=True
    ):
        # Call without repo_path
        result = your_tool()
        assert result["success"] is True

def test_your_tool_with_explicit_path():
    """Test with explicit path (backward compatibility)."""
    result = your_tool(repo_path="/explicit/path")
    assert result["repository_path"] == "/explicit/path"
```

### 3. Handling Different Repository Types

```python
from ..context.provider import context_provider

@mcp.tool()
def smart_tool(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Tool that adapts to repository type."""
    if repo_path is None:
        # Basic validation for any directory
        is_valid, error_response = validate_repository_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    
    # Get full context
    context = context_provider.get_context()
    
    if context.is_git_repository:
        # Full git functionality
        return git_implementation(repo_path)
    else:
        # Degraded functionality for non-git
        return basic_implementation(repo_path)
```

## Common Patterns

### Pattern 1: Git-Only Tools

```python
@mcp.tool()
def git_only_tool(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Tool that requires git repository."""
    if repo_path is None:
        # Validate git repository
        is_valid, error_response = validate_git_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    
    # Git operations...
```

### Pattern 2: Tools with Graceful Degradation

```python
@mcp.tool()
def flexible_tool(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Tool that works with or without git."""
    if repo_path is None:
        # Basic validation only
        is_valid, error_response = validate_repository_for_operation()
        if not is_valid:
            return error_response
        repo_path = get_repository_path()
    
    # Check git availability
    context = context_provider.get_context()
    if context.is_git_repository:
        # Enhanced features
        pass
    else:
        # Basic features
        pass
```

### Pattern 3: Multi-Repository Operations

```python
@mcp.tool()
def compare_repositories(
    repo1: Optional[str] = None,
    repo2: Optional[str] = None
) -> Dict[str, Any]:
    """Compare two repositories."""
    # Use context for first repo if not provided
    if repo1 is None:
        is_valid, error = validate_repository_for_operation()
        if not is_valid:
            return error
        repo1 = get_repository_path()
    
    # Require explicit second repo
    if repo2 is None:
        return create_error_response(
            ValidationError("Second repository must be specified")
        )
    
    # Compare repos...
```

## Validation Levels

Choose the appropriate validation for your tool:

| Validation Function | Use When | Checks |
|-------------------|----------|---------|
| `validate_repository_for_operation()` | Tool works with any directory | Path exists, is directory, has read access |
| `validate_git_for_operation()` | Tool requires git | All above + is git repository |

## Error Handling Best Practices

### 1. Always Return Error Response

```python
if repo_path is None:
    is_valid, error_response = validate_git_for_operation()
    if not is_valid:
        return error_response  # Don't raise exception
```

### 2. Add Context-Specific Suggestions

```python
if not is_valid:
    # Enhance error with tool-specific help
    error_response["suggestions"].append(
        "This tool requires staged files. Use 'git add' first."
    )
    return error_response
```

### 3. Log for Debugging

```python
import logging
logger = logging.getLogger(__name__)

if not is_valid:
    logger.warning(f"Repository validation failed: {error_response}")
    return error_response
```

## Testing Checklist

When adding context support to a tool:

- [ ] Test with no repo_path (uses context)
- [ ] Test with explicit repo_path (overrides context)
- [ ] Test with invalid repository
- [ ] Test with non-git directory
- [ ] Test with no read permissions
- [ ] Test with COMMITIZEN_REPO_PATH set

## Next Steps

1. **Try it out**: Update one tool to use the context provider
2. **Run tests**: Ensure backward compatibility
3. **Iterate**: Add more context-aware features
4. **Share feedback**: Report any issues or suggestions

## Need Help?

- Check [FAQ & Troubleshooting](./10-faq-troubleshooting.md)
- Review [Code Examples](./09-code-examples.md)
- See [Architecture Diagrams](./08-architecture-diagrams.md)
