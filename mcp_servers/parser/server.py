"""Parser MCP Server - Main server implementation."""

import asyncio
import json
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.types import Resource, Tool, TextContent, ImageContent, EmbeddedResource
from mcp.server.stdio import stdio_server

from tools import ParserTools
from resources import ParserResources


# Initialize server
app = Server("parser-server")

# Get data directory
DATA_DIR = Path(__file__).parent / "data"

# Initialize tools and resources
parser_tools = ParserTools(DATA_DIR)
parser_resources = ParserResources(DATA_DIR)


@app.list_resources()
async def list_resources() -> list[Resource]:
    """List available resources."""
    return [
        Resource(
            uri="parser://patterns/intent-examples",
            name="Intent Parsing Examples",
            mimeType="text/plain",
            description="Examples of successfully parsed user intents with their structured outputs"
        ),
        Resource(
            uri="parser://patterns/feature-keywords",
            name="Feature Keywords Mapping",
            mimeType="text/plain",
            description="Mapping of features to their detection keywords"
        ),
        Resource(
            uri="parser://stats/common-intents",
            name="Common Bot Intents Statistics",
            mimeType="text/plain",
            description="Statistics about common bot types, success rates, and usage patterns"
        ),
    ]


@app.read_resource()
async def read_resource(uri: str) -> str:
    """Read a specific resource."""
    if uri == "parser://patterns/intent-examples":
        return parser_resources.get_intent_examples()
    
    elif uri == "parser://patterns/feature-keywords":
        return parser_resources.get_feature_keywords()
    
    elif uri == "parser://stats/common-intents":
        return parser_resources.get_common_intents()
    
    else:
        raise ValueError(f"Unknown resource: {uri}")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="parse_intent",
            description="Parse user prompt to extract bot intent, features, and requirements",
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {
                        "type": "string",
                        "description": "User's natural language prompt describing the bot they want"
                    }
                },
                "required": ["prompt"]
            }
        ),
        Tool(
            name="extract_features",
            description="Extract specific features from a user prompt",
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {
                        "type": "string",
                        "description": "User's prompt to analyze for features"
                    }
                },
                "required": ["prompt"]
            }
        ),
        Tool(
            name="classify_bot_type",
            description="Classify the type of bot from the user prompt",
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {
                        "type": "string",
                        "description": "User's prompt to classify"
                    }
                },
                "required": ["prompt"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    
    if name == "parse_intent":
        prompt = arguments.get("prompt")
        if not prompt:
            raise ValueError("prompt is required")
        
        result = parser_tools.parse_intent(prompt)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "extract_features":
        prompt = arguments.get("prompt")
        if not prompt:
            raise ValueError("prompt is required")
        
        features = parser_tools.extract_features(prompt)
        return [TextContent(
            type="text",
            text=json.dumps({"features": features}, indent=2)
        )]
    
    elif name == "classify_bot_type":
        prompt = arguments.get("prompt")
        if not prompt:
            raise ValueError("prompt is required")
        
        bot_type = parser_tools.classify_bot_type(prompt)
        return [TextContent(
            type="text",
            text=json.dumps({"bot_type": bot_type}, indent=2)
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
