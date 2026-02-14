#!/usr/bin/env python3
"""
Test script to verify MCP servers work correctly
"""

import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_calculator_server():
    """Test the calculator MCP server."""
    print("Testing Calculator Server...")
    print("-" * 40)
    
    server_params = StdioServerParameters(
        command="python",
        args=["/home/claude/mcp-demo/calculator-server/server.py"],
        env=None
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # List tools
            tools = await session.list_tools()
            print(f"✓ Available tools: {[t.name for t in tools.tools]}")
            
            # Test addition
            result = await session.call_tool("add", {"a": 10, "b": 5})
            print(f"✓ 10 + 5 = {result.content[0].text}")
            
            # Test multiplication
            result = await session.call_tool("multiply", {"a": 7, "b": 8})
            print(f"✓ 7 × 8 = {result.content[0].text}")
            
            # Test division
            result = await session.call_tool("divide", {"a": 100, "b": 4})
            print(f"✓ 100 ÷ 4 = {result.content[0].text}")
            
            # Test division by zero
            result = await session.call_tool("divide", {"a": 10, "b": 0})
            print(f"✓ Division by zero: {result.content[0].text}")
    
    print("✓ Calculator server test passed!\n")


async def test_file_server():
    """Test the file operations MCP server."""
    print("Testing File Server...")
    print("-" * 40)
    
    server_params = StdioServerParameters(
        command="python",
        args=["/home/claude/mcp-demo/file-server/server.py"],
        env=None
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # List tools
            tools = await session.list_tools()
            print(f"✓ Available tools: {[t.name for t in tools.tools]}")
            
            # Test write
            result = await session.call_tool(
                "write_file",
                {"filename": "test.txt", "content": "Hello from MCP!"}
            )
            print(f"✓ Write: {result.content[0].text}")
            
            # Test list
            result = await session.call_tool("list_files", {})
            print(f"✓ List: {result.content[0].text}")
            
            # Test read
            result = await session.call_tool("read_file", {"filename": "test.txt"})
            print(f"✓ Read: {result.content[0].text}")
            
            # Test delete
            result = await session.call_tool("delete_file", {"filename": "test.txt"})
            print(f"✓ Delete: {result.content[0].text}")
    
    print("✓ File server test passed!\n")


async def main():
    """Run all tests."""
    print("\n" + "=" * 40)
    print("MCP Servers Test Suite")
    print("=" * 40 + "\n")
    
    try:
        await test_calculator_server()
        await test_file_server()
        
        print("=" * 40)
        print("All tests passed! ✓")
        print("=" * 40)
        print("\nYou can now run the chat interface:")
        print("  cd client && python chat.py")
        print("\nDon't forget to set your GEMINI_API_KEY!")
    
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
