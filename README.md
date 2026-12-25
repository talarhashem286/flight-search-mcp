# Flight Search MCP Project

A beginner-friendly project that connects AI applications to
flight-search data through the **Model Context Protocol (MCP)**.

The project currently includes: - A Flight MCP server exposing a
`search_flights` tool. - Duffel API integration for retrieving flight
offers. - An AI client (`ai_app.py`) using Qwen3 through Ollama. - A
second AI client (`travel_app.py`) that reuses the same MCP server
implementation.

> **Important:** The Duffel token used in this project is in test mode.
> Returned offers are sandbox data, not confirmation of live
> availability or bookable prices.

------------------------------------------------------------------------

## 1. Project architecture

``` text
User
 |
 v
AI application (ai_app.py or travel_app.py)
 |
 v
Ollama / Qwen3
 |
 | decides whether to call a tool
 v
MCP client connection
 |
 v
Flight MCP server (flight_server.py)
 |
 | sends an HTTP request
 v
Duffel API
 |
 v
Flight offers returned to the AI application
```

### What each part does

  -----------------------------------------------------------------------
  File / service                      Responsibility
  ----------------------------------- -----------------------------------
  `flight_server.py`                  Defines the MCP server and its
                                      `search_flights` tool. Calls
                                      Duffel.

  `ai_app.py`                         First AI application. Discovers MCP
                                      tools, gives them to Qwen3, and
                                      handles tool calls.

  `travel_app.py`                     Second AI application. Reuses the
                                      same MCP server tool with a
                                      travel-planning system prompt.

  `.env`                              Stores the Duffel API token
                                      locally.

  `.gitignore`                        Helps prevent local environment
                                      files and Python-generated files
                                      from being tracked by Git.

  `test_duffel.py`                    Tests Duffel token authentication
                                      using the airports endpoint.

  `test_flight_search.py`             Tests a flight offer request
                                      directly against Duffel before
                                      connecting it to MCP.

  `client.py`                         A basic MCP client used to test the
                                      server manually. It is not required
                                      to run the two AI applications.
  -----------------------------------------------------------------------

**Current transport detail:** Both AI applications use STDIO. Each
application starts its own `flight_server.py` subprocess when it runs.
They reuse the same server code and tool implementation, but do not yet
connect to one permanently running server process.

------------------------------------------------------------------------

## 2. Prerequisites

Install: 1. Python 3.11 2. Visual Studio Code or another Python editor
3. Ollama 4. A Duffel account and a test-mode API token

The project was developed on Windows using PowerShell and Python 3.11.9.

------------------------------------------------------------------------

## 3. Create the project and virtual environment

Create a project folder:

``` powershell
mkdir flight-mcp-server
cd flight-mcp-server
```

Create a Python 3.11 virtual environment:

``` powershell
py -3.11 -m venv .venv
```

Activate it in PowerShell:

``` powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run this once for the current
Windows user:

``` powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Then activate the environment again:

``` powershell
.venv\Scripts\Activate.ps1
```

When the environment is active, the terminal prompt should begin with
`(.venv)`.

------------------------------------------------------------------------

## 4. Install the Python packages

The project uses the MCP Python SDK, Ollama's Python package, Requests,
and python-dotenv.

Install the MCP SDK version used by this project:

``` powershell
python -m pip uninstall mcp -y
python -m pip install "mcp[cli]<2"
```

Install the other dependencies:

``` powershell
python -m pip install ollama requests python-dotenv
```

Check that FastMCP imports correctly:

``` powershell
python -c "from mcp.server.fastmcp import FastMCP; print('FastMCP is working!')"
```

Expected output:

``` text
FastMCP is working!
```

------------------------------------------------------------------------

## 5. Set up Ollama and Qwen3

Install Ollama for Windows.

If the `ollama` command is not recognised in PowerShell, the executable
may be available at:

``` powershell
"$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"
```

Check the installed version:

``` powershell
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" --version
```

Download the model:

``` powershell
ollama pull qwen3:4b
```

You can test the model independently with:

``` python
import ollama

response = ollama.chat(
    model="qwen3:4b",
    messages=[
        {
            "role": "user",
            "content": "Explain what a flight search assistant does in one sentence."
        }
    ]
)

print(response.message.content)
```

------------------------------------------------------------------------

## 6. Configure the Duffel API token

Create a Duffel account and generate a **test-mode** API token from the
Duffel dashboard.

In the project root, create a file named `.env`:

``` env
DUFFEL_ACCESS_TOKEN=paste_your_actual_test_token_here
```

Replace the placeholder with your own token.

**Security:** Never paste your API token into source code or commit it
to a public repository.

Create a `.gitignore` file in the project root:

``` text
.env
.venv/
__pycache__/
```

This helps prevent the token and local Python environment files from
being committed to Git.

------------------------------------------------------------------------

## 7. Test the Duffel connection directly

Before connecting Duffel to MCP, test the API independently.

### 7.1 Test the token

Create `test_duffel.py`:

``` python
import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("DUFFEL_ACCESS_TOKEN")

if not token:
    raise ValueError("Duffel API token not found!")

response = requests.get(
    "https://api.duffel.com/air/airports",
    headers={
        "Authorization": f"Bearer {token}",
        "Duffel-Version": "v2",
        "Accept": "application/json"
    },
    params={"limit": 5}
)

print("Status code:", response.status_code)
print("Response:")
print(response.text)
```

Run it:

``` powershell
python test_duffel.py
```

A `200` status code confirms that the request authenticated
successfully.

### 7.2 Test a flight offer request

Create `test_flight_search.py`:

``` python
import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("DUFFEL_ACCESS_TOKEN")

url = "https://api.duffel.com/air/offer_requests"

headers = {
    "Authorization": f"Bearer {token}",
    "Duffel-Version": "v2",
    "Accept": "application/json",
    "Content-Type": "application/json"
}

payload = {
    "data": {
        "slices": [
            {
                "origin": "AMM",
                "destination": "LHR",
                "departure_date": "2027-03-15"
            }
        ],
        "passengers": [
            {"type": "adult"}
        ],
        "cabin_class": "economy"
    }
}

response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=60
)

print("Status:", response.status_code)
print(response.text)
```

Run it:

``` powershell
python test_flight_search.py
```

A successful `200` response confirms that Duffel accepted the flight
offer request and returned data.

Check the response's `live_mode` field. In this project it was `false`,
meaning the returned offers were test-mode sandbox data.

------------------------------------------------------------------------

## 8. Build the MCP server

Create `flight_server.py`.

The server defines a tool called `search_flights`. It accepts: -
`origin`: origin airport IATA code, for example `AMM`. - `destination`:
destination airport IATA code, for example `LHR`. - `departure_date`:
date in `YYYY-MM-DD` format. - `passengers`: number of adult passengers;
defaults to `1`.

The tool reads the Duffel token from `.env`, sends a request to Duffel's
Offer Requests endpoint, extracts useful details from the returned
offers, and returns those details to the MCP client.

The current server code:

``` python
import os
import requests
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("Flight Search Server")


@mcp.tool()
def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    passengers: int = 1
) -> list:
    """
    Search for flight offers using Duffel.

    origin and destination must be IATA airport codes,
    such as AMM and LHR.
    departure_date must use YYYY-MM-DD format.
    """

    token = os.getenv("DUFFEL_ACCESS_TOKEN")

    if not token:
        raise ValueError("Duffel API token not found in .env file.")

    if passengers < 1:
        raise ValueError("Passenger count must be at least 1.")

    url = "https://api.duffel.com/air/offer_requests"

    headers = {
        "Authorization": f"Bearer {token}",
        "Duffel-Version": "v2",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    payload = {
        "data": {
            "slices": [
                {
                    "origin": origin.upper(),
                    "destination": destination.upper(),
                    "departure_date": departure_date
                }
            ],
            "passengers": [
                {"type": "adult"}
                for _ in range(passengers)
            ],
            "cabin_class": "economy"
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()
    offers = data.get("data", {}).get("offers", [])

    if not offers:
        return []

    results = []

    for offer in offers:
        slices = offer.get("slices", [])
        first_slice = slices[0] if slices else {}
        segments = first_slice.get("segments", [])

        flight = {
            "airline": offer.get("owner", {}).get("name"),
            "price": offer.get("total_amount"),
            "currency": offer.get("total_currency"),
            "duration": first_slice.get("duration"),
            "stops": max(len(segments) - 1, 0),
            "segments": []
        }

        for segment in segments:
            flight["segments"].append({
                "from": segment.get("origin", {}).get("iata_code"),
                "to": segment.get("destination", {}).get("iata_code"),
                "departure": segment.get("departing_at"),
                "arrival": segment.get("arriving_at"),
                "flight_number": segment.get(
                    "marketing_carrier_flight_number"
                )
            })

        results.append(flight)

    return results


if __name__ == "__main__":
    mcp.run()
```

### How MCP fits here

`@mcp.tool()` exposes the Python function as an MCP tool.

The MCP server makes the tool discoverable to an MCP client. The client
can request the list of tools, read their descriptions and input
schemas, and call a tool by name.

The function itself performs the Duffel API request. MCP standardises
how the AI application accesses that function; it does not replace the
Duffel API.

------------------------------------------------------------------------

## 9. Create the first AI application

Create `ai_app.py`.

This application: 1. Starts the MCP server as a subprocess using STDIO.
2. Establishes an MCP client session. 3. Discovers the server's tools
with `session.list_tools()`. 4. Converts the MCP tool definitions into
the tool format expected by Ollama. 5. Sends the user's request and
available tools to Qwen3. 6. If Qwen3 requests a tool call, Python calls
the MCP tool. 7. Sends the tool result back to Qwen3 so it can produce a
final answer.

The application also contains tracing output to help inspect the
messages exchanged between Python, Qwen3, and the MCP server.

Run the first application:

``` powershell
python ai_app.py
```

Example request:

``` text
Find one economy flight from AMM to LHR on 2027-03-15.
```

The application should use the discovered `search_flights` tool rather
than inventing flight results.

------------------------------------------------------------------------

## 10. Create a second AI application using the same MCP server

Create `travel_app.py`.

The second application follows the same MCP connection pattern but has a
different system prompt. It acts as a travel-planning assistant.

It: 1. Starts `flight_server.py`. 2. Connects through an MCP client
session. 3. Discovers the available tools. 4. Gives the tools to Qwen3.
5. Handles Qwen3's tool calls and returns the results to the model.

Run it:

``` powershell
python travel_app.py
```

Example request:

``` text
I want to travel from AMM to LHR on 2027-03-15 for 1 passenger. Find me a flight.
```

The second application does not contain a second Duffel integration or a
separately written flight-search function. It reuses the tool exposed by
the existing MCP server implementation.

### Important clarification about server processes

The current applications use STDIO transport. When you run `ai_app.py`,
it starts its own `flight_server.py` process. When you run
`travel_app.py`, it starts another process from the same
`flight_server.py` file.

Therefore, the applications reuse the same **server code and tool
implementation**, but they do not currently connect to one shared,
permanently running server process.

A later improvement could run the MCP server independently and let
multiple clients connect to it over an HTTP-based transport.

------------------------------------------------------------------------

## 11. Current project status

  -----------------------------------------------------------------------
  Component                           Status
  ----------------------------------- -----------------------------------
  Python virtual environment          Set up

  MCP Python SDK                      Installed and tested

  Ollama                              Installed

  Qwen3 model                         Downloaded and tested

  Duffel token authentication         Tested successfully

  Duffel flight offer request         Tested successfully in test mode

  MCP server                          Implemented

  `search_flights` MCP tool           Implemented

  First AI application (`ai_app.py`)  Connected and tested

  Second AI application               Connected and tool discovery
  (`travel_app.py`)                   tested; AI asks for missing details

  Multiple clients reusing the same   Demonstrated
  server implementation               

  One independently running server    Not implemented yet
  process shared by multiple clients  

  Live bookable flight search         Not implemented; current Duffel
                                      token is test mode
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 12. Running the project

Open PowerShell in the project folder and activate the virtual
environment:

``` powershell
.venv\Scripts\Activate.ps1
```

Make sure Ollama is running and the `qwen3:4b` model is available.

Run either application:

``` powershell
python ai_app.py
```

or:

``` powershell
python travel_app.py
```

Run one application at a time while testing. Each application starts its
own MCP server subprocess.

------------------------------------------------------------------------

## 13. Key concepts learned

-   **Python function:** the operation that performs flight searching.
-   **API:** the interface Python uses to communicate with Duffel.
-   **MCP server:** exposes the flight-search function as a standard
    tool.
-   **MCP client:** connects to the server, discovers tools, and calls
    them.
-   **LLM (Qwen3):** interprets the user's request and decides whether
    to call an available tool.
-   **Tool calling:** the process in which the model requests a tool,
    the application executes it, and the result is returned to the
    model.

The main lesson is that MCP is not a replacement for Python functions or
APIs. It is an interoperability layer that standardises how AI
applications discover and use tools.

------------------------------------------------------------------------

## 14. Possible next improvements

These are future ideas, not features already implemented:

1.  Improve the AI's handling of missing details and airport-city
    ambiguity.
2.  Improve validation and error messages for invalid airport codes,
    dates, and API errors.
3.  Improve how the AI presents flight results and clearly identifies
    sandbox data.
4.  Add another useful MCP tool, such as airport information.
5.  Run the MCP server independently over HTTP so multiple clients can
    connect to one running server process.
6.  Connect a different AI application or client to the same MCP server.
