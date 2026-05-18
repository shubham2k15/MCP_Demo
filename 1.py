import asyncio
import os

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient

from langgraph.graph import (
    StateGraph,
    MessagesState,
    START
)

from langgraph.prebuilt import (
    ToolNode,
    tools_condition
)

# ==========================================
# LOAD ENV VARIABLES
# ==========================================

load_dotenv()


# ==========================================
# MAIN FUNCTION
# ==========================================

async def main():

    # ==========================================
    # GET API KEYS
    # ==========================================

    openai_key = os.getenv("OPENAI_API_KEY")
    owm_key = os.getenv("OWM_API_KEY")

    if not openai_key:
        raise ValueError(
            "OPENAI_API_KEY not found in .env file"
        )

    if not owm_key:
        raise ValueError(
            "OWM_API_KEY not found in .env file"
        )

    # ==========================================
    # INITIALIZE LLM
    # ==========================================

    model = ChatOpenAI(
        model="gpt-4o-mini",
        api_key=openai_key,
        temperature=0
    )

    # ==========================================
    # MCP CLIENT
    # ==========================================

    client = MultiServerMCPClient(
        {

            # ==========================================
            # WEATHER MCP SERVER
            # ==========================================

            "weather": {

                "transport": "stdio",

                "command": (
                    r"C:\Users\SHUBHAM\Downloads"
                    r"\MCP_Demo_1\mcp-openweather"
                    r"\mcp-weather.exe"
                ),

                "args": [],

                # Pass API key into MCP server
                "env": {
                    "OWM_API_KEY": owm_key
                }
            },

            # ==========================================
            # CALCULATOR MCP SERVER
            # ==========================================

            "calculator": {

                "transport": "stdio",

                "command": "python",

                "args": [
                    "-m",
                    "mcp_server_calculator"
                ]
            }

            # ==========================================
            # Example HTTP MCP Server
            # ==========================================

            # "weather_api": {
            #     "transport": "streamable-http",
            #     "url": "http://127.0.0.1:8000/mcp"
            # }
        }
    )

    # ==========================================
    # LOAD MCP TOOLS
    # ==========================================

    tools = await client.get_tools()

    # ==========================================
    # BIND TOOLS TO MODEL
    # ==========================================

    model_with_tools = model.bind_tools(tools)

    # ==========================================
    # CREATE TOOL NODE
    # ==========================================

    tool_node = ToolNode(tools)

    # ==========================================
    # LLM NODE
    # ==========================================

    async def call_model(state: MessagesState):

        response = await model_with_tools.ainvoke(
            state["messages"]
        )

        return {
            "messages": [response]
        }

    # ==========================================
    # BUILD LANGGRAPH
    # ==========================================

    builder = StateGraph(MessagesState)

    # Add Agent Node
    builder.add_node(
        "agent",
        call_model
    )

    # Add Tool Node
    builder.add_node(
        "tools",
        tool_node
    )

    # START → Agent
    builder.add_edge(
        START,
        "agent"
    )

    # Agent → Tools OR END
    builder.add_conditional_edges(
        "agent",
        tools_condition
    )

    # Tools → Agent (ReAct loop)
    builder.add_edge(
        "tools",
        "agent"
    )

    # ==========================================
    # COMPILE GRAPH
    # ==========================================

    graph = builder.compile()

    # ==========================================
    # CHAT LOOP
    # ==========================================

    print("\n✅ MCP Weather + Calculator Agent Started")
    print("Type 'exit' to quit.\n")

    while True:

        user_question = input(
            "\nAsk anything → "
        )

        if user_question.strip().lower() in [
            "exit",
            "quit"
        ]:
            print("\n👋 Goodbye!")
            break

        try:

            print("\n🤖 Agent is thinking...\n")

            result = await graph.ainvoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": user_question
                        }
                    ]
                }
            )

            print("✅ Answer:\n")

            print(
                result["messages"][-1].content
            )

        except Exception as e:

            print("\n❌ Error:\n")
            print(str(e))


# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":
    asyncio.run(main())