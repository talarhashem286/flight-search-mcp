
import asyncio
import sys
from pathlib import Path

import ollama

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    # 1. Connect to the existing MCP server
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("flight_server.py"))]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("Connected to Flight MCP Server!")

            # 2. Discover available MCP tools
            mcp_tools = await session.list_tools()

            # 3. Convert MCP tools into Ollama tool definitions
            ollama_tools = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.inputSchema
                    }
                }
                for tool in mcp_tools.tools
            ]

            # 4. Get the user's request
            user_request = input("\nWhere would you like to travel? ")

            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a travel planning assistant. "
                        "Help users explore flight options. "
                        "Use the available MCP tools when searching "
                        "for flights. Never invent flight results. "
                        "Ask for missing flight details when necessary."
                    )
                },
                {
                    "role": "user",
                    "content": user_request
                }
            ]

            # 5. Ask Qwen3 to process the request
            response = ollama.chat(
                model="qwen3:4b",
                messages=messages,
                tools=ollama_tools
            )

            # 6. Handle MCP tool calls
            while response.message.tool_calls:

                messages.append(response.message)

                for tool_call in response.message.tool_calls:

                    tool_name = tool_call.function.name
                    arguments = tool_call.function.arguments

                    print(f"\nCalling MCP tool: {tool_name}")

                    result = await session.call_tool(
                        tool_name,
                        arguments=arguments
                    )

                    tool_output = "\n".join(
                        item.text
                        for item in result.content
                        if item.type == "text"
                    )

                    messages.append({
                        "role": "tool",
                        "name": tool_name,
                        "content": tool_output
                    })

                # 7. Send tool results back to Qwen3
                response = ollama.chat(
                    model="qwen3:4b",
                    messages=messages,
                    tools=ollama_tools
                )

            # 8. Display the final answer
            print("\n========== TRAVEL ASSISTANT ==========")
            print(response.message.content)


if __name__ == "__main__":
    asyncio.run(main())
