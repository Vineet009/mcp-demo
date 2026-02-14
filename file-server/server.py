#!/usr/bin/env python3
"""
File Operations MCP Server
Provides local file operations: read, write, list, delete
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent
import mcp.server.stdio


# Create server instance
app = Server("file-server")

# Safe working directory for file operations
WORK_DIR = Path.home() / "mcp-files"
WORK_DIR.mkdir(exist_ok=True)


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available file operation tools."""
    return [
        Tool(
            name="read_file",
            description="Read contents of a file from the working directory",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Name of the file to read"
                    }
                },
                "required": ["filename"]
            }
        ),
        Tool(
            name="write_file",
            description="Write content to a file in the working directory",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Name of the file to write"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to write to the file"
                    }
                },
                "required": ["filename", "content"]
            }
        ),
        Tool(
            name="list_files",
            description="List all files in the working directory",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="delete_file",
            description="Delete a file from the working directory",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Name of the file to delete"
                    }
                },
                "required": ["filename"]
            }
        )
    ]


def get_safe_path(filename: str) -> Path:
    """Get a safe path within the working directory."""
    # Prevent directory traversal
    safe_filename = Path(filename).name
    return WORK_DIR / safe_filename


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls for file operations."""
    
    if name == "read_file":
        filename = arguments.get("filename")
        filepath = get_safe_path(filename)
        
        try:
            content = filepath.read_text()
            return [TextContent(
                type="text",
                text=f"Content of {filename}:\n\n{content}"
            )]
        except FileNotFoundError:
            return [TextContent(
                type="text",
                text=f"Error: File '{filename}' not found"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error reading file: {str(e)}"
            )]
    
    elif name == "write_file":
        filename = arguments.get("filename")
        content = arguments.get("content")
        filepath = get_safe_path(filename)
        
        try:
            filepath.write_text(content)
            return [TextContent(
                type="text",
                text=f"Successfully wrote to {filename}"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error writing file: {str(e)}"
            )]
    
    elif name == "list_files":
        try:
            files = [f.name for f in WORK_DIR.iterdir() if f.is_file()]
            if files:
                files_list = "\n".join(f"- {f}" for f in sorted(files))
                return [TextContent(
                    type="text",
                    text=f"Files in working directory:\n{files_list}"
                )]
            else:
                return [TextContent(
                    type="text",
                    text="Working directory is empty"
                )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error listing files: {str(e)}"
            )]
    
    elif name == "delete_file":
        filename = arguments.get("filename")
        filepath = get_safe_path(filename)
        
        try:
            filepath.unlink()
            return [TextContent(
                type="text",
                text=f"Successfully deleted {filename}"
            )]
        except FileNotFoundError:
            return [TextContent(
                type="text",
                text=f"Error: File '{filename}' not found"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error deleting file: {str(e)}"
            )]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Run the file operations MCP server."""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
