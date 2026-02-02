"""Validator MCP Server - Main server implementation."""

import asyncio
import json
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.types import Resource, Tool, TextContent
from mcp.server.stdio import stdio_server

from tools import ValidatorTools


# Initialize server
app = Server("validator-server")

# Get data directory
DATA_DIR = Path(__file__).parent / "data"

# Initialize tools
validator_tools = ValidatorTools(DATA_DIR)


@app.list_resources()
async def list_resources() -> list[Resource]:
    """List available resources."""
    return [
        Resource(
            uri="validator://rules/python-best-practices",
            name="Python Best Practices",
            mimeType="text/plain",
            description="Python coding best practices and style guide"
        ),
    ]


@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read a specific resource."""
    if uri == "validator://rules/python-best-practices":
        return "Python best practices rules"
    else:
        raise ValueError(f"Unknown resource: {uri}")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="validate_syntax",
            description="Validate Python syntax of generated code files",
            inputSchema={
                "type": "object",
                "properties": {
                    "files": {
                        "type": "object",
                        "description": "Dictionary of filename -> code content"
                    }
                },
                "required": ["files"]
            }
        ),
        Tool(
            name="test_bot_logic",
            description="Test basic logic and structure of bot code",
            inputSchema={
                "type": "object",
                "properties": {
                    "files": {
                        "type": "object",
                        "description": "Dictionary of filename -> code content"
                    },
                    "bot_type": {
                        "type": "string",
                        "description": "Type of bot being tested"
                    }
                },
                "required": ["files", "bot_type"]
            }
        ),
        Tool(
            name="security_scan",
            description="Scan code for security vulnerabilities",
            inputSchema={
                "type": "object",
                "properties": {
                    "files": {
                        "type": "object",
                        "description": "Dictionary of filename -> code content"
                    }
                },
                "required": ["files"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    
    if name == "validate_syntax":
        files = arguments.get("files")
        if not files:
            raise ValueError("files is required")
        
        result = validator_tools.validate_syntax(files)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "test_bot_logic":
        files = arguments.get("files")
        bot_type = arguments.get("bot_type", "unknown")
        
        if not files:
            raise ValueError("files is required")
        
        result = validator_tools.test_bot_logic(files, bot_type)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "security_scan":
        files = arguments.get("files")
        if not files:
            raise ValueError("files is required")
        
        result = validator_tools.security_scan(files)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Run the server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
