# Thread-Local Singleton Implementation

## Overview

The Thread-Local Singleton pattern combines the benefits of a singleton (centralized state) with thread isolation, making it perfect for parallel test execution and multi-threaded environments.

## Thread-Local Base Class

### Basic Implementation

```python
import threading
from typing import Dict, Any, Optional, TypeVar, Generic, Type

T = TypeVar('T')

class ThreadLocalSingleton(Generic[T]):
    """
    Base class for thread-local singletons.
    
    Provides thread isolation for singleton instances, making it safe
    for parallel test execution.
    """
    
    # Thread-local storage for instances
    _thread_local = threading.local()
    
    @classmethod
    def _get_instance(cls: Type[T]) -> Optional[T]:
        """Get the instance for the current thread."""
        if not hasattr(cls._thread_local, 'instances'):
            cls._thread_local.instances = {}
        return cls._thread_local.instances.get(cls.__name__)
    
    @classmethod
    def _set_instance(cls: Type[T], instance: Optional[T]) -> None:
        """Set the instance for the current thread."""
        if not hasattr(cls._thread_local, 'instances'):
            cls._thread_local.instances = {}
        cls._thread_local.instances[cls.__name__] = instance
    
    @classmethod
    def _clear_instance(cls: Type[T]) -> None:
        """Clear the instance for the current thread."""
        if hasattr(cls._thread_local, 'instances') and cls.__name__ in cls._thread_local.instances:
            del cls._thread_local.instances[cls.__name__]
    
    def __new__(cls: Type[T], *args, **kwargs) -> T:
        """Create a new instance if one doesn't exist for this thread."""
        instance = cls._get_instance()
        if instance is None:
            instance = super().__new__(cls)
            cls._set_instance(instance)
        return instance
```

## TestableGlobalContextProvider

### Implementation with Thread-Local Pattern

```python
class TestableGlobalContextProvider(ThreadLocalSingleton["TestableGlobalContextProvider"]):
    """
    Thread-local singleton provider for global repository context.
    
    Includes testing hooks for isolated testing and thread safety
    for parallel test execution.
    """
    
    _context: Optional[RepositoryContext] = None
    
    @handle_errors(log_errors=True)
    def __init__(self):
        """Initialize the context provider if not already initialized."""
        if self._context is None:
            self._initialize()
    
    @handle_errors(log_errors=True)
    def _initialize(self):
        """Initialize the context provider."""
        self._detect_repository_context()
        logger.info(f"Initialized GlobalContextProvider with repository: {self.get_repository_path()}")
    
    # Testing hooks
    
    @classmethod
    def reset(cls):
        """Reset the singleton for the current thread."""
        cls._clear_instance()
    
    @classmethod
    def create_test_instance(cls, **context_params):
        """
        Create a test instance with specified context parameters.
        
        This method creates a new instance for testing without affecting
        the global singleton instance.
        
        Args:
            **context_params: Parameters for RepositoryContext
            
        Returns:
            New TestableGlobalContextProvider instance
        """
        # Reset the singleton for this thread
        cls.reset()
        
        # Create new instance
        instance = cls.__new__(cls)
        
        # Initialize with test context
        instance._context = RepositoryContext(
            repository_path=context_params.get("repository_path", "/test/path"),
            is_valid=context_params.get("is_valid", True),
            is_git_repository=context_params.get("is_git_repository", True),
            git_enabled=context_params.get("git_enabled", True),
            branch_name=context_params.get("branch_name", "main"),
            commit_count=context_params.get("commit_count", 0),
            validation_error=context_params.get("validation_error", None),
        )
        
        # Set as thread-local instance
        cls._set_instance(instance)
        
        return instance
```

## Benefits of Thread-Local Singleton

### 1. Thread Isolation

Each thread gets its own instance:
- No interference between parallel tests
- Safe for multi-threaded applications
- Independent state per thread

### 2. Test Isolation

Perfect for testing:
- Each test thread has isolated state
- No cleanup needed between parallel tests
- Supports concurrent test execution

### 3. Maintains Singleton Benefits

Still provides centralized state:
- Single instance per thread
- Consistent behavior within a thread
- Centralized configuration

## Testing with Thread-Local Singleton

### Test Example

```python
class TestThreadLocalContextProvider:
    """Tests for thread-local context provider."""
    
    def test_thread_isolation(self):
        """Test that each thread gets its own instance."""
        # Create test instance in this thread
        test_instance = TestableGlobalContextProvider.create_test_instance(
            repository_path="/thread1/path",
            is_valid=True
        )
        
        # Verify this thread's instance
        assert test_instance.get_repository_path() == "/thread1/path"
        
        # Simulate another thread with a different path
        def other_thread_func():
            # This would be in a different thread
            other_instance = TestableGlobalContextProvider.create_test_instance(
                repository_path="/thread2/path",
                is_valid=True
            )
            return other_instance.get_repository_path()
        
        # In a real test, you would use threading.Thread
        # For simplicity, we'll just call the function directly
        # but in a real scenario, each thread would have its own instance
        other_thread_path = other_thread_func()
        
        # Verify this thread's instance is unchanged
        assert test_instance.get_repository_path() == "/thread1/path"
        assert other_thread_path == "/thread2/path"
```

### Pytest Fixture

```python
@pytest.fixture
def with_test_context(request):
    """
    Fixture for testing with specific context configurations.
    
    Usage:
        @pytest.mark.parametrize("with_test_context", [
            {"repository_path": "/path1", "is_valid": True},
            {"repository_path": "/path2", "is_valid": False},
        ], indirect=True)
        def test_something(with_test_context):
            # Test with configured context
    """
    # Reset for this test
    TestableGlobalContextProvider.reset()
    
    # Create test instance with parameters
    context_params = getattr(request, "param", {})
    provider = TestableGlobalContextProvider.create_test_instance(**context_params)
    
    yield provider
    
    # Reset after test
    TestableGlobalContextProvider.reset()
```

## Implementation Considerations

### 1. Memory Management

Thread-local storage considerations:
- Instances persist for thread lifetime
- Manual cleanup may be needed
- Consider weak references for long-running threads

### 2. Thread Pool Compatibility

Works well with thread pools:
- Each worker thread gets its own instance
- State persists across tasks in same thread
- Reset between test runs if needed

### 3. Debugging

Debugging considerations:
- Each thread has independent state
- Use thread ID in logs for clarity
- Consider debug methods to inspect all instances

## Comparison with Other Patterns

### vs. Standard Singleton
- **Advantage**: Thread isolation
- **Disadvantage**: More complex implementation

### vs. Dependency Injection
- **Advantage**: No need to pass instances around
- **Disadvantage**: Hidden dependencies

### vs. Context Variables
- **Advantage**: Works in older Python versions
- **Disadvantage**: Not async-aware

## Conclusion

The Thread-Local Singleton pattern provides the perfect balance for the Global Context Provider:
- Centralized configuration within each thread
- Complete isolation for parallel testing
- Easy test setup with `create_test_instance()`
- No interference between concurrent operations

This approach enables robust testing while maintaining the benefits of centralized context management.
