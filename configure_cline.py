#!/usr/bin/env python3
"""
Configuration script to automatically set up Commitizen MCP Connector with Cline.
"""

import json
import os
import sys
from pathlib import Path

def get_cline_config_path():
    """Get the path to Cline's configuration file."""
    home = Path.home()
    
    # Try different possible locations for Cline config
    possible_paths = [
        home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",
        home / ".config" / "claude" / "claude_desktop_config.json",
        home / ".claude" / "claude_desktop_config.json"
    ]
    
    for path in possible_paths:
        if path.exists():
            return path
    
    # If none exist, use the most common one (macOS)
    return possible_paths[0]

def load_existing_config(config_path):
    """Load existing Cline configuration or create empty one."""
    if config_path.exists():
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            print(f"Warning: Could not read existing config at {config_path}")
            return {}
    else:
        return {}

def save_config(config_path, config):
    """Save configuration to file."""
    # Ensure directory exists
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)

def configure_mcp_server():
    """Configure the Commitizen MCP Connector with Cline."""
    
    print("🔧 Configuring Commitizen MCP Connector with Cline...")
    
    # Get current working directory (where the MCP server is located)
    current_dir = os.getcwd()
    print(f"📁 MCP Server location: {current_dir}")
    
    # Get Cline config path
    config_path = get_cline_config_path()
    print(f"📄 Cline config path: {config_path}")
    
    # Load existing configuration
    config = load_existing_config(config_path)
    
    # Ensure mcpServers section exists
    if "mcpServers" not in config:
        config["mcpServers"] = {}
    
    # Add our MCP server configuration
    server_config = {
        "command": "uv",
        "args": ["run", "python", "main.py"],
        "cwd": current_dir
    }
    
    config["mcpServers"]["commitizen-mcp-connector"] = server_config
    
    # Save the configuration
    try:
        save_config(config_path, config)
        print("✅ Configuration saved successfully!")
        
        print("\n📋 MCP Server Configuration:")
        print(f"   Name: commitizen-mcp-connector")
        print(f"   Command: uv run python main.py")
        print(f"   Working Directory: {current_dir}")
        
        print(f"\n💾 Configuration file: {config_path}")
        
        print("\n🔄 Next Steps:")
        print("1. Restart Cline (close and reopen the panel)")
        print("2. Test the connection by asking Cline:")
        print("   'Use the health_check tool to verify the Commitizen MCP server is working'")
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving configuration: {e}")
        return False

def test_server():
    """Test that the MCP server can start."""
    print("\n🧪 Testing MCP server startup...")
    
    try:
        # Import and test the server
        from src.commitizen_mcp_connector.commitizen_server import health_check
        
        result = health_check()
        if result.get('status') == 'healthy':
            print("✅ MCP server is working correctly!")
            print(f"   Plugin: {result.get('service_info', {}).get('plugin_name', 'Unknown')}")
            return True
        else:
            print(f"❌ MCP server health check failed: {result}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing MCP server: {e}")
        return False

def main():
    """Main configuration function."""
    print("🚀 Commitizen MCP Connector - Cline Configuration Script")
    print("=" * 60)
    
    # Test server first
    if not test_server():
        print("\n❌ MCP server test failed. Please check the installation.")
        sys.exit(1)
    
    # Configure Cline
    if not configure_mcp_server():
        print("\n❌ Configuration failed.")
        sys.exit(1)
    
    print("\n🎉 Configuration Complete!")
    print("\nThe Commitizen MCP Connector is now configured for Cline.")
    print("Restart Cline to start using the new tools.")
    
    print("\n📚 Available Tools:")
    tools = [
        "generate_commit_message - Create conventional commit messages",
        "validate_commit_message - Check message format",
        "get_git_status - Check repository status",
        "preview_git_commit - Preview commits safely",
        "execute_git_commit - Execute commits with confirmation",
        "validate_commit_readiness - Check if ready to commit"
    ]
    
    for tool in tools:
        print(f"   • {tool}")
    
    print(f"\n📖 Documentation:")
    print(f"   • QUICK_START.md - Quick setup guide")
    print(f"   • CLINE_SETUP.md - Detailed setup and troubleshooting")
    print(f"   • tests/test_mcp_tools.py - Test script")

if __name__ == "__main__":
    main()
