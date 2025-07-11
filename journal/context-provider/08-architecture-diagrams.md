# Architecture Diagrams

## Context Provider Flow

```mermaid
graph TD
    A[MCP Tool Called] --> B{repo_path provided?}
    B -->|Yes| C[Use explicit path]
    B -->|No| D[Check Context Provider]
    
    D --> E{Client Context?}
    E -->|Yes| F[Use client path]
    E -->|No| G{Environment Variable?}
    
    G -->|Yes| H[Use COMMITIZEN_REPO_PATH]
    G -->|No| I[Use Current Directory]
    
    C --> J[Validate Repository]
    F --> J
    H --> J
    I --> J
    
    J --> K{Valid?}
    K -->|Yes| L[Execute Operation]
    K -->|No| M[Return Error Response]
```

## Thread-Local Singleton Architecture

```mermaid
classDiagram
    class ThreadLocalSingleton {
        +_thread_local: threading.local()
        +_get_instance() Optional[T]
        +_set_instance(instance) None
        +_clear_instance() None
        +__new__() T
    }
    
    class TestableGlobalContextProvider {
        -_context: RepositoryContext
        +__init__()
        +get_repository_path() str
        +validate_repository_for_operation() Tuple
        +reset() None
        +create_test_instance() TestableGlobalContextProvider
    }
    
    class RepositoryContext {
        +repository_path: str
        +is_valid: bool
        +is_git_repository: bool
        +validation_error: Optional[str]
        +git_enabled: bool
        +branch_name: Optional[str]
    }
    
    ThreadLocalSingleton <|-- TestableGlobalContextProvider
    TestableGlobalContextProvider --> RepositoryContext
```

## Error Handling Flow

```mermaid
flowchart LR
    A[Repository Path] --> B[Path Exists?]
    B -->|No| C[Error: Path Not Found]
    B -->|Yes| D[Is Directory?]
    
    D -->|No| E[Error: Not a Directory]
    D -->|Yes| F[Has Read Access?]
    
    F -->|No| G[Error: Permission Denied]
    F -->|Yes| H[Is Git Repo?]
    
    H -->|No| I[Warning: Not Git Repo]
    H -->|Yes| J[Valid Repository]
    
    C --> K[Create Error Response]
    E --> K
    G --> K
    I --> L[Limited Operations]
    J --> M[Full Operations]
