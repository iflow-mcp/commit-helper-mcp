# Design Options: Global Context Provider

## Option 1: Modify MCP Context to Include Repository Information

### Approach
- Extract repository information from the MCP context
- Use this as the default when no explicit `repo_path` is provided
- Require MCP clients to send repository context

### Pros
- Leverages existing MCP protocol
- Client can provide rich context information
- No global state in the server

### Cons
- Requires changes to MCP clients
- Not all clients may support this
- Adds complexity to the MCP protocol

## Option 2: Make Repository Parameter Optional in All Tools

### Approach
- Update all tool definitions to make `repo_path` optional
- Rely on the existing fallback mechanism in `RepositoryManager`
- No changes to the underlying architecture

### Pros
- Minimal changes required
- Maintains backward compatibility
- Leverages existing code

### Cons
- Doesn't centralize repository context
- Each tool must handle the optional parameter
- Limited context sharing between tools

## Option 3: Create a Global Context Provider

### Approach
- Create a singleton provider for repository context
- Detect context when the MCP server starts
- Have all tools use this by default

### Pros
- Centralized repository context
- Consistent behavior across all tools
- Rich context information available

### Cons
- Introduces global state
- Potential testing challenges
- Singleton pattern has known issues

## Option 4: Thread-Local Context Provider

### Approach
- Create a thread-local singleton for repository context
- Each thread gets its own isolated context
- Combine with testing hooks for easy testing

### Pros
- Thread safety for parallel execution
- Isolated testing without interference
- Centralized repository context
- Consistent behavior across all tools

### Cons
- More complex implementation
- Requires careful management in tests
- Still uses singleton pattern (though thread-local)

## Evaluation

After evaluating the options, **Option 4: Thread-Local Context Provider** emerges as the best approach because it:

1. Provides centralized repository context
2. Ensures thread safety for parallel execution
3. Supports isolated testing
4. Maintains consistent behavior across tools
5. Can be enhanced with testing hooks

This approach combines the benefits of a global context provider with the isolation needed for testing and thread safety.
