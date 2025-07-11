# Error Handling Strategy

## Error Types

The Global Context Provider handles several types of errors:

1. **Repository Not Found**: Path doesn't exist
2. **Not a Directory**: Path exists but isn't a directory
3. **No Access**: Path exists but can't be read
4. **Not a Git Repository**: Path is valid but not a git repository
5. **Validation Errors**: Other repository validation errors

## Error Handling Approach

The provider uses a multi-layered approach to error handling:

### 1. Context Validation

The provider validates the repository context and stores validation results:

```python
def _validate_repository(self, repo_path: str):
    """Validate repository exists and is accessible."""
    try:
        path = Path(repo_path)
        
        # Check if path exists
        if not path.exists():
            self._context.is_valid = False
            self._context.validation_error = f"Repository path does not exist: {repo_path}"
            return
            
        # More validation...
    except Exception as e:
        self._context.is_valid = False
        self._context.validation_error = f"Error validating repository: {e}"
```

### 2. Operation Validation

Before operations, the provider checks if the repository is valid:

```python
def validate_repository_for_operation(self) -> Tuple[bool, Optional[RepositoryError]]:
    """Validate repository is suitable for operations."""
    if not self._context.is_valid:
        error = RepositoryError(
            message=self._context.validation_error or "Invalid repository",
            repo_path=self._context.repository_path
        )
        return False, error
        
    return True, None
```

### 3. Error Response Creation

Errors are converted to standardized responses:

```python
def validate_repository_for_operation() -> Tuple[bool, Optional[Dict[str, Any]]]:
    """Validate repository is suitable for operations."""
    is_valid, error = context_provider.validate_repository_for_operation()
    if not is_valid:
        return False, create_error_response(error)
    return True, None
```

### 4. Tool Integration

Tools check validation before operations:

```python
@mcp.tool()
def get_enhanced_git_status(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Get enhanced git repository status."""
    if repo_path is None:
        # Validate git repository first
        is_valid, error_response = validate_git_for_operation()
        if not is_valid:
            return error_response
            
        repo_path = get_repository_path()
```

## Error Response Format

Error responses follow the standard format:

```json
{
  "success": false,
  "error": "Repository path does not exist: /invalid/path",
  "error_type": "RepositoryError",
  "details": {
    "repo_path": "/invalid/path"
  },
  "suggestions": [
    "Verify the repository path exists",
    "Check if it's a valid git repository",
    "Ensure proper file permissions"
  ],
  "recovery_actions": [
    "Create the repository directory",
    "Initialize git in the directory",
    "Fix file permissions"
  ]
}
```

## Graceful Degradation

The provider supports graceful degradation:

1. **Non-Git Directories**: Some operations can work without git
2. **Missing Permissions**: Provide helpful error messages
3. **Invalid Paths**: Clear guidance on fixing the issue

## Error Logging

All errors are logged with context:

```python
logger.warning(f"Repository path does not exist: {repo_path}")
logger.error(f"Error validating repository: {e}")
```

## Testing Error Handling

Error handling is thoroughly tested:

1. **Unit Tests**: Test each error condition
2. **Integration Tests**: Test error propagation
3. **End-to-End Tests**: Test user-facing error messages
