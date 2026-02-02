"""Architecture Designer MCP Server - Main server implementation."""

import asyncio
import json
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.types import Resource, Tool, TextContent
from mcp.server.stdio import stdio_server

from tools import ArchitectureTools
from resources import ArchitectureResources


# Initialize server
app = Server("architecture-server")

# Get data directory
DATA_DIR = Path(__file__).parent / "data"

# Initialize tools and resources
arch_tools = ArchitectureTools(DATA_DIR)
arch_resources = ArchitectureResources(DATA_DIR)


@app.list_resources()
async def list_resources() -> list[Resource]:
    """List available resources."""
    # Get all blueprint files
    blueprint_files = list((DATA_DIR / "blueprints").glob("*.json"))
    
    resources = [
        Resource(
            uri="architecture://blueprints/list",
            name="Available Blueprints",
            mimeType="text/plain",
            description="List of all available bot architecture blueprints"
        ),
        Resource(
            uri="architecture://patterns/state-machines",
            name="State Machine Patterns",
            mimeType="text/plain",
            description="Common state machine patterns for conversational flows"
        ),
        Resource(
            uri="architecture://best-practices/aiogram",
            name="Aiogram Best Practices",
            mimeType="text/plain",
            description="Best practices for aiogram framework"
        ),
    ]
    
    # Add individual blueprint resources
    for blueprint_file in blueprint_files:
        bot_type = blueprint_file.stem
        resources.append(Resource(
            uri=f"architecture://blueprints/{bot_type}",
            name=f"{bot_type.title()} Blueprint",
            mimeType="text/plain",
            description=f"Architecture blueprint for {bot_type} bot"
        ))
    
    return resources


@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read a specific resource."""
    if uri == "architecture://blueprints/list":
        return arch_resources.get_all_blueprints()
    
    elif uri.startswith("architecture://blueprints/"):
        bot_type = uri.split("/")[-1]
        return arch_resources.get_blueprint(bot_type)
    
    elif uri == "architecture://patterns/state-machines":
        return arch_resources.get_state_machine_patterns()
    
    elif uri.startswith("architecture://best-practices/"):
        framework = uri.split("/")[-1]
        return arch_resources.get_best_practices(framework)
    
    else:
        raise ValueError(f"Unknown resource: {uri}")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="design_architecture",
            description="Design bot architecture based on parsed intent",
            inputSchema={
                "type": "object",
                "properties": {
                    "intent": {
                        "type": "object",
                        "description": "Parsed intent from Parser server",
                        "properties": {
                            "bot_type": {"type": "string"},
                            "purpose": {"type": "string"},
                            "features": {"type": "array", "items": {"type": "string"}},
                            "commands": {"type": "array", "items": {"type": "string"}},
                            "language": {"type": "string"}
                        }
                    }
                },
                "required": ["intent"]
            }
        ),
        Tool(
            name="suggest_patterns",
            description="Suggest design patterns for a bot type",
            inputSchema={
                "type": "object",
                "properties": {
                    "bot_type": {
                        "type": "string",
                        "description": "Type of bot to get pattern suggestions for"
                    }
                },
                "required": ["bot_type"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    
    if name == "design_architecture":
        intent = arguments.get("intent")
        if not intent:
            raise ValueError("intent is required")
        
        result = arch_tools.design_architecture(intent)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "suggest_patterns":
        bot_type = arguments.get("bot_type")
        if not bot_type:
            raise ValueError("bot_type is required")
        
        suggestions = arch_tools.suggest_patterns(bot_type)
        return [TextContent(
            type="text",
            text=json.dumps(suggestions, indent=2)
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
