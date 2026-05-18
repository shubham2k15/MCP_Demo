# 🚀 Model Context Protocol (MCP) Demo 1

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-Integration-green.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-Agents-orange.svg)
![MCP](https://img.shields.io/badge/MCP-Protocol-purple.svg)

This repository demonstrates how to integrate **Model Context Protocol (MCP)** servers with **LangChain** and **LangGraph** to create powerful, tool-using AI agents that can interact with external environments and APIs seamlessly.

## 📂 Files Included

### 1. `custom_mcp_server.py`
A simple, custom MCP server built using `mcp.server.fastmcp`. It exposes basic mathematical operations (`add`, `multiply`, `divide`, `square_root`, `factorial`) as tools over standard input/output (`stdio`).

### 2. `mcp_client_langgraph.py`
An interactive math agent using LangGraph.
- Uses `MultiServerMCPClient` from `langchain_mcp_adapters` to connect to a custom Python-based Math MCP server.
- Connects the MCP tools to OpenAI's `gpt-4o-mini` model.
- Uses a LangGraph `StateGraph` to manage a continuous ReAct loop (Agent → Tool → Agent) for solving mathematical queries interactively via a terminal chat interface.

### 3. `1.py` (Multi-Server Agent)
A complex agent demonstrating how to combine different MCP tools from multiple distinct servers into a single LangGraph agent.
- Connects to two separate MCP servers simultaneously:
  1. **Weather MCP Server**: An external executable (`mcp-weather.exe`) that receives an OpenWeatherMap API key through environment variables.
  2. **Calculator MCP Server**: A standard Python module (`mcp_server_calculator`) running via `stdio`.
- Merges tools from both servers and attaches them to the LLM, allowing the agent to answer questions requiring both mathematical computation and real-time weather data.

## 🛠 Prerequisites & Requirements

Make sure you have the following API keys to run the examples:
- **OpenAI API Key**
- **OpenWeatherMap API Key** *(Required specifically for the weather server in `1.py`)*

Create a `.env` file in the root directory:
```env
OPENAI_API_KEY=sk-your_openai_api_key_here
OWM_API_KEY=your_openweather_api_key_here
```

## 🚀 How to Run

1. **Math Server Client (`mcp_client_langgraph.py`):**
   ```bash
   python mcp_client_langgraph.py
   ```
2. **Multi-Server Client (Weather + Calculator) (`1.py`):**
   ```bash
   python 1.py
   ```

> [!NOTE] 
> Please ensure the file paths provided to the MCP servers in the client scripts (e.g., `command` and `args` in the `MultiServerMCPClient` initialization) correctly point to your local paths before running.
