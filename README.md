# MCP Demo with LangGraph and Google Gemini

This project demonstrates how to build a Multi-agent system using:
- **MCP (Model Context Protocol)** servers for tool execution
- **LangGraph** for agent orchestration
- **Google Gemini** as the LLM

## Architecture

```
┌─────────────────────────────────────────┐
│         LangGraph Agent                 │
│      (Google Gemini LLM)                │
└──────────────┬──────────────────────────┘
               │
               ├──────────────┬────────────┐
               ▼              ▼            ▼
        ┌─────────────┐ ┌──────────┐  ┌────────┐
        │ Calculator  │ │   File   │  │ Gemini │
        │ MCP Server  │ │   MCP    │  │  LLM   │
        │             │ │  Server  │  │        │
        │ +, -, *, /  │ │ read,    │  │ Direct │
        │             │ │ write,   │  │ Answer │
        │             │ │ list, del│  │        │
        └─────────────┘ └──────────┘  └────────┘
```

## Features

### Calculator MCP Server
- **add**: Add two numbers
- **subtract**: Subtract two numbers
- **multiply**: Multiply two numbers
- **divide**: Divide two numbers (with zero-check)

### File Operations MCP Server
- **read_file**: Read file contents
- **write_file**: Write content to a file
- **list_files**: List all files in working directory
- **delete_file**: Delete a file

### Intelligent Routing
- Questions requiring calculations → Calculator MCP Server
- Questions about file operations → File MCP Server  
- General knowledge questions → Google Gemini LLM directly

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Gemini API Key

Get your API key from: https://makersuite.google.com/app/apikey

Then set it as an environment variable:

```bash
export GEMINI_API_KEY='your-api-key-here'
```

Or create a `.env` file:

```bash
echo "GEMINI_API_KEY=your-api-key-here" > .env
```

### 3. Make Server Scripts Executable (Optional)

```bash
chmod +x calculator-server/server.py
chmod +x file-server/server.py
chmod +x client/chat.py
```

## Usage

### Run the Chat Interface

```bash
cd client
python chat.py
```

### Example Conversations

**Calculator Operations:**
```
You: What is 42 + 58?
Assistant: Result: 42 + 58 = 100

You: Multiply 123 by 456
Assistant: Result: 123 × 456 = 56088

You: Divide 100 by 4
Assistant: Result: 100 ÷ 4 = 25.0
```

**File Operations:**
```
You: Write "Hello World" to hello.txt
Assistant: Successfully wrote to hello.txt

You: Read hello.txt
Assistant: Content of hello.txt:

Hello World

You: List all files
Assistant: Files in working directory:
- hello.txt

You: Delete hello.txt
Assistant: Successfully deleted hello.txt
```

**General Questions (Gemini LLM):**
```
You: What is the capital of France?
Assistant: The capital of France is Paris.

You: Explain photosynthesis
Assistant: Photosynthesis is the process by which plants...
```

**Mixed Operations:**
```
You: Calculate 50 + 50 and save the result to result.txt
Assistant: The sum of 50 and 50 is 100. I've saved this result to result.txt.
```

## Project Structure

```
mcp-demo/
├── calculator-server/
│   └── server.py          # Calculator MCP server
├── file-server/
│   └── server.py          # File operations MCP server
├── client/
│   └── chat.py            # LangGraph client with Gemini
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## How It Works

1. **User Input**: You type a question or command
2. **LangGraph Agent**: Processes the input using Google Gemini
3. **Tool Selection**: Gemini decides which MCP server tools to use
4. **Tool Execution**: The appropriate MCP server executes the operation
5. **Response**: The result is returned to you

### Example Flow

```
User: "What is 15 * 7?"
  ↓
Gemini analyzes and decides to use calculator__multiply
  ↓
MCP Client calls Calculator Server
  ↓
Calculator performs: 15 * 7 = 105
  ↓
Result returned to Gemini
  ↓
Gemini formats response: "Result: 15 × 7 = 105"
  ↓
User sees the answer
```

## File Storage

File operations work in: `~/mcp-files/`

This directory is automatically created when the file server starts.

## Troubleshooting

### Import Errors
```bash
pip install --upgrade mcp langchain langchain-google-genai langgraph
```

### API Key Not Set
```bash
export GEMINI_API_KEY='your-api-key'
```

### Permission Errors
```bash
chmod +x calculator-server/server.py
chmod +x file-server/server.py
```

## Extending the System

### Add a New MCP Server

1. Create a new directory: `my-server/`
2. Create `server.py` following the MCP protocol
3. Define tools with `@app.list_tools()`
4. Implement tool handlers with `@app.call_tool()`
5. Connect in `client/chat.py`:

```python
await mcp_client.connect_to_server(
    "myserver",
    "python",
    ["/path/to/my-server/server.py"]
)
```

### Add More Tools

In your MCP server:

```python
@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="my_new_tool",
            description="What this tool does",
            inputSchema={
                "type": "object",
                "properties": {
                    "param1": {"type": "string"}
                },
                "required": ["param1"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Any):
    if name == "my_new_tool":
        # Your implementation
        return [TextContent(type="text", text="Result")]
```

## Technologies Used

- **MCP SDK**: For building tool servers
- **LangChain**: For LLM integration
- **LangGraph**: For agent orchestration
- **Google Gemini**: As the LLM
- **Python asyncio**: For async operations

## License

MIT License - feel free to use and modify!

## Resources

- [MCP Documentation](https://modelcontextprotocol.io/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Google Gemini API](https://ai.google.dev/)
