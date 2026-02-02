"""Code Generator MCP Server - Main server implementation."""

import asyncio
import json
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.types import Resource, Tool, TextContent
from mcp.server.stdio import stdio_server

from tools import GeneratorTools


# Initialize server
app = Server("code-generator-server")

# Get data directory
DATA_DIR = Path(__file__).parent / "data"

# Initialize tools
generator_tools = GeneratorTools(DATA_DIR)


@app.list_resources()
async def list_resources() -> list[Resource]:
    """List available resources."""
    return [
        Resource(
            uri="codegen://boilerplate/aiogram",
            name="Aiogram Boilerplate",
            mimeType="text/plain",
            description="Boilerplate template for aiogram bots"
        ),
    ]


@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read a specific resource."""
    if uri == "codegen://boilerplate/aiogram":
        return "Aiogram boilerplate template"
    else:
        raise ValueError(f"Unknown resource: {uri}")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="generate_bot",
            description="Generate complete bot code from architecture",
            inputSchema={
                "type": "object",
                "properties": {
                    "architecture": {
                        "type": "object",
                        "description": "Bot architecture from Architecture Designer"
                    },
                    "bot_name": {
                        "type": "string",
                        "description": "Name of the bot"
                    }
                },
                "required": ["architecture", "bot_name"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    
    if name == "generate_bot":
        architecture = arguments.get("architecture")
        bot_name = arguments.get("bot_name")
        user_token = arguments.get("user_token")
        
        if not architecture or not bot_name:
            raise ValueError("architecture and bot_name are required")
        
        # Call async generate_bot
        result = await generator_tools.generate_bot(architecture, bot_name, user_token)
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
