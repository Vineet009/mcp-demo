#!/usr/bin/env python3
"""
Calculator MCP Server
Provides basic arithmetic operations: addition, subtraction, multiplication, division
"""

import asyncio
import json
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent
import mcp.server.stdio


# Create server instance
app = Server("calculator-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available calculator tools."""
    return [
        Tool(
            name="add",
            description="Add two numbers together",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First number"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second number"
                    }
                },
                "required": ["a", "b"]
            }
        ),
        Tool(
            name="subtract",
            description="Subtract second number from first number",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First number"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second number"
                    }
                },
                "required": ["a", "b"]
            }
        ),
        Tool(
            name="multiply",
            description="Multiply two numbers together",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First number"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second number"
                    }
                },
                "required": ["a", "b"]
            }
        ),
        Tool(
            name="divide",
            description="Divide first number by second number",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "Numerator"
                    },
                    "b": {
                        "type": "number",
                        "description": "Denominator (cannot be zero)"
                    }
                },
                "required": ["a", "b"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls for calculator operations."""
    
    if name == "add":
        a = arguments.get("a")
        b = arguments.get("b")
        result = a + b
        return [TextContent(
            type="text",
            text=f"Result: {a} + {b} = {result}"
        )]
    
    elif name == "subtract":
        a = arguments.get("a")
        b = arguments.get("b")
        result = a - b
        return [TextContent(
            type="text",
            text=f"Result: {a} - {b} = {result}"
        )]
    
    elif name == "multiply":
        a = arguments.get("a")
        b = arguments.get("b")
        result = a * b
        return [TextContent(
            type="text",
            text=f"Result: {a} × {b} = {result}"
        )]
    
    elif name == "divide":
        a = arguments.get("a")
        b = arguments.get("b")
        
        if b == 0:
            return [TextContent(
                type="text",
                text="Error: Cannot divide by zero"
            )]
        
        result = a / b
        return [TextContent(
            type="text",
            text=f"Result: {a} ÷ {b} = {result}"
        )]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Run the calculator MCP server."""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
