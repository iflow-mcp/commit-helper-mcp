# Global Context Provider Design

## Core Components

### 1. RepositoryContext

A data class that holds all repository-related context:

```python
@dataclass
class RepositoryContext:
    """Repository context information."""
    
    # Primary repository path
    repository_path: str
    
    # Repository validation status
    is_valid: bool = field(default=False)
    is_git_repository: bool = field(default=False)
    validation_error: Optional[str] = field(default=None)
    
    # Additional context
    git_enabled: bool = field(default=False)
    branch_name: Optional[str] = field(default=None)
    commit_count: int = field(default=0)
    
    # MCP client context
    client_info: Dict[str, Any] = field(default_factory=dict)
    
    # Cached repository information
    cached_info: Dict[str, Any] = field(default_factory=dict)
```

### 2. GlobalContextProvider

A singleton class that manages repository context:

```python
class GlobalContextProvider:
    """
    Singleton provider for global repository context.
    
    Detects and provides repository context information to all MCP tools.
    """
    
    _instance = None
    _context: Optional[RepositoryContext] = None
    
    def __new__(cls):
        """Ensure singleton pattern."""
        if cls._instance is None:
            cls._instance = super(GlobalContextProvider, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
```

### 3. Convenience Functions

Helper functions for common operations:

```python
def get_repository_path() -> str:
    """Get the current repository path from global context."""
    return context_provider.get_repository_path()

def validate_repository_for_operation() -> Tuple[bool, Optional[Dict[str, Any]]]:
    """Validate repository is suitable for operations."""
    is_valid, error = context_provider.validate_repository_for_operation()
    if not is_valid:
        return False, create_error_response(error)
    return True, None
```

## Repository Detection Logic

The provider detects repository context with this priority order:

1. **Explicit Parameter**: If a tool is called with an explicit `repo_path`
2. **MCP Client Context**: If the client provides repository information
3. **Environment Variable**: If `COMMITIZEN_REPO_PATH` is set
4. **Current Working Directory**: As a last resort

## Repository Validation

The provider validates repositories before operations:

1. **Existence Check**: Verify the path exists
2. **Directory Check**: Verify it's a directory
3. **Access Check**: Verify read access
4. **Git Check**: Check if it's a git repository (optional)

## Integration with MCP Server

The provider integrates with the MCP server:

```python
@mcp.on_connect
def handle_connect(client_info):
    """Handle client connection and update context."""
    context_provider.set_client_info(client_info)
```

## Integration with Tools

Tools use the provider to get repository context:

```python
@mcp.tool()
def get_enhanced_git_status(repo_path: Optional[str] = None) -> Dict[str, Any]:
    """Get enhanced git repository status."""
    # Use context provider if repo_path not provided
    if repo_path is None:
        # Validate git repository first
        is_valid, error_response = validate_git_for_operation()
        if not is_valid:
            return error_response
            
        repo_path = get_repository_path()
    
    # Rest of the function remains the same
```

## Benefits

1. **Centralized Context**: Single source of truth for repository information
2. **Consistent Behavior**: Same detection logic across all tools
3. **Simplified Tools**: Tools don't need to handle repository detection
4. **Rich Context**: More than just repository path is available
5. **Validation**: Built-in repository validation
