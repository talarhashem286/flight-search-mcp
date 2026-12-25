
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    # 1. Tell the client how to start our MCP server
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["flight_server.py"]
    )

    # 2. Connect to the server
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # 3. Initialize the connection
            await session.initialize()

            print("\nConnected to Flight Search Server!")

            # 4. Ask the server which tools it provides
            tools = await session.list_tools()

            print("\nAvailable tools:")

            for tool in tools.tools:
                print(f"- {tool.name}: {tool.description}")

            # 5. Call the flight search tool
            result = await session.call_tool(
                "search_flights",
                arguments={
                    "departure": "Amman",
                    "destination": "London"
                }
            )

            print("\nFlight search results:")

            for item in result.content:
                if item.type == "text":
                    print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
