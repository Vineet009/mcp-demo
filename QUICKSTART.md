# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
cd /home/claude/mcp-demo
pip install -r requirements.txt
```

### Step 2: Set Up Gemini API Key

**Option A: Environment Variable**
```bash
export GEMINI_API_KEY='your-api-key-here'
```

**Option B: .env File**
```bash
cp .env.template .env
# Edit .env and add your API key
```

Get your API key: https://makersuite.google.com/app/apikey

### Step 3: Run!

**Test the MCP servers first:**
```bash
python test_servers.py
```

**Start chatting:**
```bash
cd client
python chat.py
```

## 💬 Example Prompts

Try these prompts to see the system in action:

**Calculator (MCP Tool):**
- `What is 42 + 58?`
- `Multiply 123 by 456`
- `Divide 1000 by 25`

**File Operations (MCP Tool):**
- `Write "Hello World" to greeting.txt`
- `List all files`
- `Read greeting.txt`
- `Delete greeting.txt`

**Gemini LLM (Direct Answer):**
- `What is the capital of France?`
- `Explain machine learning`
- `Tell me a joke`

**Complex (Multi-tool):**
- `Calculate 50 + 50 and save the result to math.txt`
- `Write the numbers 1 to 10 to numbers.txt`

## 🎯 What Happens

1. You type a question
2. Google Gemini analyzes it
3. If it needs calculation → uses Calculator MCP Server
4. If it needs file ops → uses File MCP Server  
5. If it's general knowledge → Gemini answers directly
6. You get the result!

## 📁 Files in This Project

```
mcp-demo/
├── calculator-server/server.py    ← Arithmetic MCP server
├── file-server/server.py          ← File ops MCP server
├── client/chat.py                 ← LangGraph chat client
├── test_servers.py                ← Test script
├── requirements.txt               ← Dependencies
├── README.md                      ← Full documentation
└── QUICKSTART.md                  ← This file
```

## ⚠️ Troubleshooting

**"Module not found"**
```bash
pip install --upgrade mcp langchain langchain-google-genai langgraph
```

**"GEMINI_API_KEY not set"**
```bash
export GEMINI_API_KEY='your-key'
```

**"Permission denied"**
```bash
chmod +x calculator-server/server.py
chmod +x file-server/server.py
chmod +x client/chat.py
```

## 🎓 Learn More

- Read the full [README.md](README.md) for architecture details
- MCP Docs: https://modelcontextprotocol.io/
- LangGraph: https://langchain-ai.github.io/langgraph/
- Gemini API: https://ai.google.dev/

Happy coding! 🎉
