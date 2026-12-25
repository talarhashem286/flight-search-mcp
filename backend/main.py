
import sys
from pathlib import Path
from pydantic import BaseModel
from fastapi import FastAPI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import json
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
class FlightRequest(BaseModel):
    origin: str
    destination: str
    departure_date: str
    passengers: int = 1

@app.get("/")
def home():
    return {"message": "Flight backend is running!"}


@app.get("/test-mcp")
async def test_mcp():

    # Find the existing MCP server file
    server_file = Path(__file__).resolve().parent.parent / "flight_server.py"

    # Tell Python how to start the MCP server
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_file)]
    )

    # Start the MCP server and connect to it
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Establish the MCP connection
            await session.initialize()

            # Ask the server which tools it provides
            tools = await session.list_tools()

            return {
                "message": "Successfully connected to MCP!",
                "available_tools": [
                    tool.name for tool in tools.tools
                ]
            }


@app.post("/search-flights")
async def search_flights(request: FlightRequest):

    server_file = Path(__file__).resolve().parent.parent / "flight_server.py"

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_file)]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "search_flights",
                arguments={
                    "origin": request.origin,
                    "destination": request.destination,
                    "departure_date": request.departure_date,
                    "passengers": request.passengers
                }
            )

            return {
    "debug_response": [
        item.text
        for item in result.content
        if item.type == "text"
    ]
}