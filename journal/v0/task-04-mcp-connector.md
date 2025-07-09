# Task 04: Create MCP Connector Script

## Objective
Implement the `mcp_connector.py` script that handles JSON-RPC communication and integrates with the custom Commitizen plugin to generate commit messages.

## Current State
- Custom Commitizen plugin is implemented (from Task 03)
- Plugin package structure exists (from Task 02)
- Dependencies are configured (from Task 01)

## Task Details

### 1. Create the MCP Connector Script
Create `mcp_connector.py` in the project root with the following implementation:

```python
#!/usr/bin/env python3
"""
MCP Connector for Commitizen Integration.

This script provides a JSON-RPC interface for generating commit messages
using the custom MCP Commitizen plugin. It reads requests from stdin
and outputs responses to stdout following the JSON-RPC 2.0 specification.
"""

import sys
import json
import subprocess
import logging
from typing import Dict, Any, Optional


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('mcp_connector.log'), logging.StreamHandler(sys.stderr)]
)
logger = logging.getLogger(__name__)


class MCPConnector:
    """
    MCP Connector class for handling JSON-RPC requests and Commitizen integration.
    """
    
    def __init__(self):
        """Initialize the MCP Connector."""
        self.plugin_name = "mcp_cz"
    
    def handle_json_rpc(self) -> None:
        """
        Handle incoming JSON-RPC requests from stdin.
        
        Reads a JSON-RPC request, processes it, and outputs the response to stdout.
        """
        try:
            # Read request from stdin
            request_data = sys.stdin.read().strip()
            if not request_data:
                logger.error("No input data received")
                return
            
            request = json.loads(request_data)
            logger.info(f"Received request: {request}")
            
            # Process the request
            response = self.process_request(request)
            
            # Output response to stdout
            print(json.dumps(response))
            logger.info(f"Sent response: {response}")
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            error_response = self.create_error_response(None, -32700, "Parse error")
            print(json.dumps(error_response))
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            error_response = self.create_error_response(None, -32603, "Internal error")
            print(json.dumps(error_response))
    
    def process_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a JSON-RPC request and return the appropriate response.
        
        Args:
            request: The JSON-RPC request dictionary.
            
        Returns:
            JSON-RPC response dictionary.
        """
        request_id = request.get("id")
        method = request.get("method")
        params = request.get("params", {})
        
        if method == "generate_commit_message":
            return self.generate_commit_message(request_id, params)
        elif method == "get_plugin_info":
            return self.get_plugin_info(request_id)
        else:
            return self.create_error_response(request_id, -32601, "Method not found")
    
    def generate_commit_message(self, request_id: Optional[str], params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a commit message using the Commitizen plugin.
        
        Args:
            request_id: The JSON-RPC request ID.
            params: Parameters for commit message generation.
            
        Returns:
            JSON-RPC response with the generated commit message.
        """
        try:
            # Use dry-run mode to generate commit message without actually committing
            cmd = ["cz", "commit", "--name", self.plugin_name, "--dry-run"]
            
            # Add any additional parameters
            if params.get("type"):
                # For automated mode, we could pre-fill answers
                # This is a simplified version - full implementation would handle interactive mode
                pass
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                return self.create_success_response(request_id, {
                    "commit_message": result.stdout.strip(),
                    "status": "success"
                })
            else:
                logger.error(f"Commitizen command failed: {result.stderr}")
                return self.create_error_response(
                    request_id, 
                    -32000, 
                    f"Commitizen execution failed: {result.stderr}"
                )
                
        except subprocess.TimeoutExpired:
            logger.error("Commitizen command timed out")
            return self.create_error_response(request_id, -32000, "Command timeout")
        except Exception as e:
            logger.error(f"Error generating commit message: {e}")
            return self.create_error_response(request_id, -32000, str(e))
    
    def get_plugin_info(self, request_id: Optional[str]) -> Dict[str, Any]:
        """
        Get information about the MCP Commitizen plugin.
        
        Args:
            request_id: The JSON-RPC request ID.
            
        Returns:
            JSON-RPC response with plugin information.
        """
        try:
            # Get plugin schema and example
            result = subprocess.run(
                ["cz", "example", "--name", self.plugin_name],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            plugin_info = {
                "plugin_name": self.plugin_name,
                "version": "0.1.0",
                "description": "MCP-specific Commitizen plugin",
                "example": result.stdout.strip() if result.returncode == 0 else "feat: add new feature"
            }
            
            return self.create_success_response(request_id, plugin_info)
            
        except Exception as e:
            logger.error(f"Error getting plugin info: {e}")
            return self.create_error_response(request_id, -32000, str(e))
    
    def create_success_response(self, request_id: Optional[str], result: Any) -> Dict[str, Any]:
        """
        Create a successful JSON-RPC response.
        
        Args:
            request_id: The request ID.
            result: The result data.
            
        Returns:
            JSON-RPC success response dictionary.
        """
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": result
        }
    
    def create_error_response(self, request_id: Optional[str], code: int, message: str) -> Dict[str, Any]:
        """
        Create an error JSON-RPC response.
        
        Args:
            request_id: The request ID.
            code: Error code.
            message: Error message.
            
        Returns:
            JSON-RPC error response dictionary.
        """
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": code,
                "message": message
            }
        }


def main():
    """Main entry point for the MCP connector."""
    connector = MCPConnector()
    connector.handle_json_rpc()


if __name__ == "__main__":
    main()
```

### 2. Make the Script Executable
Ensure the script has proper permissions:
```bash
chmod +x mcp_connector.py
```

## Expected Deliverables

### Files to Create:
1. ✅ `mcp_connector.py` with complete JSON-RPC handling
2. ✅ MCPConnector class with proper methods
3. ✅ Support for `generate_commit_message` method
4. ✅ Support for `get_plugin_info` method
5. ✅ Proper error handling and logging
6. ✅ JSON-RPC 2.0 compliant responses
7. ✅ Integration with custom Commitizen plugin

## Success Criteria
- [ ] Script handles JSON-RPC requests from stdin
- [ ] Outputs valid JSON-RPC responses to stdout
- [ ] Integrates with the custom `mcp_cz` plugin
- [ ] Includes proper error handling and logging
- [ ] Supports both interactive and automated modes
- [ ] Script is executable and follows Python best practices
- [ ] Logging is configured for debugging

## Next Task
After completion, proceed to Task 05: Configuration and Testing

## Notes
- The script uses subprocess to call the `cz` command with the custom plugin
- Logging is sent to stderr and a log file to avoid interfering with JSON-RPC output
- The `--dry-run` flag prevents actual commits during message generation
- Error codes follow JSON-RPC 2.0 specification
- The script should be testable with manual JSON input via stdin
