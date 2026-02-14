#!/usr/bin/env python3
"""
MCP Client with LangGraph and Google Gemini
Connects to calculator and file operation MCP servers
"""

import asyncio
import os
from typing import Annotated, TypedDict, Literal
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# State definition for LangGraph
class AgentState(TypedDict):
    messages: list
    next: str


class MCPClient:
    """Client to interact with MCP servers."""
    
    def __init__(self):
        self.sessions = {}
        self.tools = []
    
    async def connect_to_server(self, server_name: str, command: str, args: list[str]):
        """Connect to an MCP server."""
        server_params = StdioServerParameters(
            command=command,
            args=args,
            env=None
        )
        
        stdio_transport = await stdio_client(server_params)
        stdio, write = stdio_transport
        
        session = ClientSession(stdio, write)
        await session.initialize()
        
        # List available tools from this server
        tools_list = await session.list_tools()
        
        self.sessions[server_name] = session
        
        # Store tools with server reference
        for tool in tools_list.tools:
            self.tools.append({
                "server": server_name,
                "tool": tool
            })
        
        print(f"✓ Connected to {server_name}")
        print(f"  Available tools: {[t.name for t in tools_list.tools]}")
        
        return session
    
    async def call_tool(self, server_name: str, tool_name: str, arguments: dict):
        """Call a tool on a specific MCP server."""
        session = self.sessions.get(server_name)
        if not session:
            raise ValueError(f"Not connected to server: {server_name}")
        
        result = await session.call_tool(tool_name, arguments)
        return result.content[0].text if result.content else "No result"
    
    def get_tool_schemas(self):
        """Get tool schemas in LangChain format."""
        schemas = []
        for item in self.tools:
            tool = item["tool"]
            server = item["server"]
            
            # Convert MCP tool schema to LangChain format
            schema = {
                "type": "function",
                "function": {
                    "name": f"{server}__{tool.name}",
                    "description": tool.description,
                    "parameters": tool.inputSchema
                }
            }
            schemas.append(schema)
        
        return schemas
    
    async def close(self):
        """Close all MCP server connections."""
        for session in self.sessions.values():
            await session.__aexit__(None, None, None)


class MCPLangGraphAgent:
    """LangGraph agent that uses MCP tools and Google Gemini."""
    
    def __init__(self, mcp_client: MCPClient, gemini_api_key: str):
        self.mcp_client = mcp_client
        
        # Initialize Gemini model
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=gemini_api_key,
            temperature=0
        )
        
        # Bind tools to the model
        tool_schemas = mcp_client.get_tool_schemas()
        self.llm_with_tools = self.llm.bind_tools(tool_schemas)
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """Build the LangGraph workflow."""
        
        # Define the graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._call_model)
        workflow.add_node("tools", self._execute_tools)
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add edges
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "tools",
                "end": END
            }
        )
        workflow.add_edge("tools", "agent")
        
        return workflow.compile()
    
    async def _call_model(self, state: AgentState):
        """Call the LLM model."""
        messages = state["messages"]
        response = await self.llm_with_tools.ainvoke(messages)
        return {"messages": messages + [response]}
    
    async def _execute_tools(self, state: AgentState):
        """Execute MCP tools called by the model."""
        messages = state["messages"]
        last_message = messages[-1]
        
        tool_results = []
        
        # Execute each tool call
        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            arguments = tool_call["args"]
            
            # Parse server and tool name
            parts = tool_name.split("__")
            if len(parts) != 2:
                result = f"Error: Invalid tool name format: {tool_name}"
            else:
                server_name, actual_tool_name = parts
                
                try:
                    result = await self.mcp_client.call_tool(
                        server_name,
                        actual_tool_name,
                        arguments
                    )
                except Exception as e:
                    result = f"Error executing tool: {str(e)}"
            
            # Create tool message
            tool_message = ToolMessage(
                content=result,
                tool_call_id=tool_call["id"]
            )
            tool_results.append(tool_message)
        
        return {"messages": messages + tool_results}
    
    def _should_continue(self, state: AgentState) -> Literal["continue", "end"]:
        """Determine if we should continue or end."""
        messages = state["messages"]
        last_message = messages[-1]
        
        # If there are tool calls, continue
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "continue"
        
        return "end"
    
    async def run(self, user_input: str):
        """Run the agent with user input."""
        initial_state = {
            "messages": [HumanMessage(content=user_input)],
            "next": ""
        }
        
        result = await self.graph.ainvoke(initial_state)
        
        # Get the final response
        final_message = result["messages"][-1]
        return final_message.content


async def main():
    """Main function to run the MCP client."""
    
    # Get Gemini API key
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    if not gemini_api_key:
        print("Error: GEMINI_API_KEY environment variable not set")
        print("Please set it with: export GEMINI_API_KEY='your-api-key'")
        return
    
    # Initialize MCP client
    mcp_client = MCPClient()
    
    print("Connecting to MCP servers...")
    print()
    
    # Connect to calculator server
    await mcp_client.connect_to_server(
        "calculator",
        "python",
        ["/home/claude/mcp-demo/calculator-server/server.py"]
    )
    
    # Connect to file server
    await mcp_client.connect_to_server(
        "file",
        "python",
        ["/home/claude/mcp-demo/file-server/server.py"]
    )
    
    print()
    print("=" * 60)
    print("MCP + LangGraph + Gemini Chat Interface")
    print("=" * 60)
    print("Connected to:")
    print("  - Calculator Server (add, subtract, multiply, divide)")
    print("  - File Server (read, write, list, delete files)")
    print()
    print("Examples:")
    print("  - What is 42 + 58?")
    print("  - Multiply 12 by 15")
    print("  - Write 'Hello World' to hello.txt")
    print("  - List all files")
    print("  - What is the capital of France? (uses Gemini)")
    print()
    print("Type 'quit' to exit")
    print("=" * 60)
    print()
    
    # Initialize agent
    agent = MCPLangGraphAgent(mcp_client, gemini_api_key)
    
    # Chat loop
    try:
        while True:
            user_input = input("You: ").strip()
            
            if user_input.lower() in ["quit", "exit", "q"]:
                print("Goodbye!")
                break
            
            if not user_input:
                continue
            
            print("\nAssistant: ", end="", flush=True)
            
            try:
                response = await agent.run(user_input)
                print(response)
            except Exception as e:
                print(f"Error: {str(e)}")
            
            print()
    
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
    
    finally:
        # Clean up
        await mcp_client.close()


if __name__ == "__main__":
    asyncio.run(main())
