
import asyncio
import sys
import json
from pathlib import Path

import ollama
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def trace(title, data):
    """Print structured communication messages."""
    print(f"\n{'=' * 20} {title} {'=' * 20}")

    if hasattr(data, "model_dump"):
        data = data.model_dump(mode="json")

    print(json.dumps(data, indent=2, ensure_ascii=False, default=str))


async def main():

    # 1. Start the MCP server
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("flight_server.py"))]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            # 2. Initialize MCP connection
            await session.initialize()

            print("\nConnected to Flight MCP Server!")

            # 3. Discover available MCP tools
            mcp_tools = await session.list_tools()

            trace(
                "MCP SERVER -> PYTHON | tools/list response",
                [
                    {
                        "name": tool.name,
                        "description": tool.description,
                        "inputSchema": tool.inputSchema
                    }
                    for tool in mcp_tools.tools
                ]
            )

            # 4. Convert MCP tools into Ollama tool definitions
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

            # 5. Get user request
            user_request = input("\nWhat would you like to know? ")

            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a flight search assistant. "
                        "Use the available flight search tool "
                        "when the user asks about flights. "
                        "Never invent flight results."
                    )
                },
                {
                    "role": "user",
                    "content": user_request
                }
            ]

            # 6. Send request and tool definitions to Qwen3
            trace(
                "PYTHON -> QWEN3 | chat request",
                {
                    "model": "qwen3:4b",
                    "messages": messages,
                    "tools": ollama_tools
                }
            )

            response = ollama.chat(
                model="qwen3:4b",
                messages=messages,
                tools=ollama_tools
            )

            # 7. Inspect Qwen3 response
            trace("QWEN3 -> PYTHON | chat response", response)

            # 8. Handle tool calls
            while response.message.tool_calls:

                messages.append(response.message)

                for tool_call in response.message.tool_calls:

                    tool_name = tool_call.function.name
                    arguments = tool_call.function.arguments

                    # Show the tool request from Qwen3
                    trace(
                        "QWEN3 -> PYTHON | tool call",
                        {
                            "name": tool_name,
                            "arguments": arguments
                        }
                    )

                    # Show what Python sends to the MCP server
                    trace(
                        "PYTHON -> MCP SERVER | tools/call",
                        {
                            "method": "tools/call",
                            "params": {
                                "name": tool_name,
                                "arguments": arguments
                            }
                        }
                    )

                    # Execute MCP tool
                    result = await session.call_tool(
                        tool_name,
                        arguments=arguments
                    )

                    # Show MCP response
                    trace(
                        "MCP SERVER -> PYTHON | tools/call response",
                        result
                    )

                    # Extract returned text
                    tool_output = "\n".join(
                        item.text
                        for item in result.content
                        if item.type == "text"
                    )

                    # Send tool result back into conversation
                    messages.append({
                        "role": "tool",
                        "name": tool_name,
                        "content": tool_output
                    })

                # 9. Send tool results back to Qwen3
                trace(
                    "PYTHON -> QWEN3 | follow-up chat request",
                    {
                        "model": "qwen3:4b",
                        "messages": messages,
                        "tools": ollama_tools
                    }
                )

                response = ollama.chat(
                    model="qwen3:4b",
                    messages=messages,
                    tools=ollama_tools
                )

                trace(
                    "QWEN3 -> PYTHON | follow-up chat response",
                    response
                )

            # 10. Display final answer
            print("\n========== FINAL AI ANSWER ==========")
            print(response.message.content)


if __name__ == "__main__":
    asyncio.run(main())
