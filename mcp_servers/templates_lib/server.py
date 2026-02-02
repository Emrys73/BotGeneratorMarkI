"""Template Library MCP Server - Main server implementation."""

import asyncio
import json
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.types import Resource, Tool, TextContent
from mcp.server.stdio import stdio_server

from tools import TemplateTools
from resources import TemplateResources


# Initialize server
app = Server("templates-library-server")

# Get data directory
DATA_DIR = Path(__file__).parent / "data"

# Initialize tools and resources
template_tools = TemplateTools(DATA_DIR)
template_resources = TemplateResources(DATA_DIR)


@app.list_resources()
async def list_resources() -> list[Resource]:
    """List available resources."""
    return [
        Resource(
            uri="template://bot-patterns/list",
            name="Bot Patterns List",
            mimeType="text/plain",
            description="List of all available bot pattern templates"
        ),
        Resource(
            uri="template://bot-patterns/expense_tracker_v1",
            name="Expense Tracker Pattern",
            mimeType="text/plain",
            description="Expense tracker bot pattern details"
        ),
        Resource(
            uri="template://bot-patterns/echo_v1",
            name="Echo Bot Pattern",
            mimeType="text/plain",
            description="Echo bot pattern details"
        ),
        Resource(
            uri="template://bot-patterns/reminder_v1",
            name="Reminder Bot Pattern",
            mimeType="text/plain",
            description="Reminder bot pattern details"
        ),
        Resource(
            uri="template://handlers/list",
            name="Handler Templates List",
            mimeType="text/plain",
            description="List of all available handler templates"
        ),
        Resource(
            uri="template://services/list",
            name="Service Templates List",
            mimeType="text/plain",
            description="List of all available service templates"
        ),
        Resource(
            uri="template://successful-bots/all",
            name="Successful Bots Statistics",
            mimeType="text/plain",
            description="Statistics about successful bots"
        ),
    ]


@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read a specific resource."""
    if uri == "template://bot-patterns/list":
        return template_resources.get_bot_patterns_list()
    
    elif uri.startswith("template://bot-patterns/"):
        pattern_id = uri.split("/")[-1]
        return template_resources.get_bot_pattern(pattern_id)
    
    elif uri == "template://handlers/list":
        return template_resources.get_handlers_list()
    
    elif uri == "template://services/list":
        return template_resources.get_services_list()
    
    elif uri.startswith("template://successful-bots/"):
        bot_type = uri.split("/")[-1]
        if bot_type == "all":
            return template_resources.get_successful_bots()
        else:
            return template_resources.get_successful_bots(bot_type)
    
    else:
        raise ValueError(f"Unknown resource: {uri}")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="search_templates",
            description="Search for code templates by query and optional bot type",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query for templates"
                    },
                    "bot_type": {
                        "type": "string",
                        "description": "Optional bot type filter"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_template",
            description="Get detailed information about a specific template",
            inputSchema={
                "type": "object",
                "properties": {
                    "template_id": {
                        "type": "string",
                        "description": "ID of the template to retrieve"
                    },
                    "template_type": {
                        "type": "string",
                        "description": "Type of template: bot-pattern, handler, or service",
                        "enum": ["bot-pattern", "handler", "service"]
                    }
                },
                "required": ["template_id"]
            }
        ),
        Tool(
            name="get_best_match",
            description="Find the best matching template for a bot type and features",
            inputSchema={
                "type": "object",
                "properties": {
                    "bot_type": {
                        "type": "string",
                        "description": "Type of bot"
                    },
                    "features": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of required features"
                    }
                },
                "required": ["bot_type", "features"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    
    if name == "search_templates":
        query = arguments.get("query")
        bot_type = arguments.get("bot_type")
        
        if not query:
            raise ValueError("query is required")
        
        result = template_tools.search_templates(query, bot_type)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "get_template":
        template_id = arguments.get("template_id")
        template_type = arguments.get("template_type", "bot-pattern")
        
        if not template_id:
            raise ValueError("template_id is required")
        
        result = template_tools.get_template(template_id, template_type)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "get_best_match":
        bot_type = arguments.get("bot_type")
        features = arguments.get("features", [])
        
        if not bot_type:
            raise ValueError("bot_type is required")
        
        result = template_tools.get_best_match(bot_type, features)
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
