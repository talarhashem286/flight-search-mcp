# Flight Search App

A flight-search application built with **React**, **FastAPI**, **MCP**, and the **Duffel API**.

The React frontend collects the search details. FastAPI receives them and acts as the bridge to an MCP client. The MCP client connects to the flight MCP server, which calls Duffel and returns flight offers to the frontend.

> **Important:** This project currently uses Duffel's test environment. The returned offers are sandbox/test data and are not live, bookable flight offers.

## 1. Project structure

```text
flight-mcp-server/
├── backend/
│   ├── __init__.py
│   └── main.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── flight_server.py
├── ai_app.py
├── travel_app.py
├── .env                 # Create this yourself; do not upload it
├── .gitignore
└── README.md
```

`ai_app.py` and `travel_app.py` are the earlier command-line AI clients. The React application uses `backend/main.py` to connect to `flight_server.py`.

## 2. Requirements

Install these before setting up the project:

- Python 3.11
- Node.js and npm
- Git
- A Duffel account and a Duffel **test-mode** API token

Check that Python, Node, npm, and Git are available:

```powershell
py --version
node -v
npm -v
git --version
```

## 3. Get the project files

If you are cloning this project from GitHub:

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
cd flight-mcp-server
```

If you already have the project folder on your computer, open that folder in VS Code and open a PowerShell terminal in the project root.

## 4. Set up the Python backend

Create a virtual environment from the project root:

```powershell
py -3.11 -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Then activate the environment again.

Install the Python packages:

```powershell
python -m pip install --upgrade pip
python -m pip install "mcp[cli]<2" requests python-dotenv fastapi uvicorn
```

## 5. Configure the Duffel API token

In the project root, create a file named `.env`:

```env
DUFFEL_ACCESS_TOKEN=your_duffel_test_token_here
```

Replace the example value with your own Duffel test token.

**Never commit or share your `.env` file.** It contains a secret API token. The `.gitignore` file should exclude it.

## 6. Set up the React frontend

Open a second terminal in VS Code. From the project root, move into the frontend folder:

```powershell
cd frontend
```

Install the frontend dependencies:

```powershell
npm install
```

This installs the packages listed in `frontend/package.json`.

## 7. Run the application

You need **two terminals** running at the same time.

### Terminal 1: Start FastAPI

In the first terminal, make sure you are in the project root and that the Python virtual environment is activated.

Run:

```powershell
uvicorn backend.main:app --reload
```

FastAPI should be available at:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs

You can check the backend by opening http://127.0.0.1:8000 in your browser.

### Terminal 2: Start React

In the second terminal, move into the frontend folder:

```powershell
cd frontend
npm run dev
```

Vite will show a local address, usually:

http://localhost:5173/

Open that address in your browser to use the flight-search application.

## 8. Search for flights

Enter:

- **From:** an IATA airport code, for example `AMM`
- **To:** an IATA airport code, for example `LHR`
- **Departure date:** a date in the future
- **Passengers:** the number of adult passengers

Click **Search Flights**. The results should appear on the page with airline, price, duration, stops, departure, and arrival information.

## 9. How the application works

```text
React frontend
      |
      | HTTP request
      v
FastAPI backend
      |
      | MCP client connection (STDIO)
      v
Flight MCP server
      |
      | HTTPS API request
      v
Duffel API
      |
      | Flight offers returned
      v
React displays the results
```

- **React** provides the search form and displays the results.
- **FastAPI** provides the HTTP endpoint used by React.
- **MCP client** in the backend connects to the MCP server and calls its tool.
- **Flight MCP server** exposes the `search_flights` tool.
- **Duffel** supplies the flight-offer data.

The FastAPI backend starts the MCP server as a subprocess for a search request using the STDIO transport.

## 10. Troubleshooting

### React cannot connect to the backend

- Check that FastAPI is still running in Terminal 1.
- Check that the frontend is calling `http://127.0.0.1:8000/search-flights`.
- Check that the FastAPI CORS configuration allows `http://localhost:5173`.

### Duffel authentication fails

- Check that `.env` is in the project root, next to `flight_server.py`.
- Check that the variable is named `DUFFEL_ACCESS_TOKEN`.
- Check that the token is valid and is a Duffel test-mode token.
- Restart FastAPI after changing `.env`.

### The frontend does not start

Make sure the terminal is inside `frontend`, then run:

```powershell
npm install
npm run dev
```

### The backend does not start

Make sure the terminal is in the project root, the `.venv` environment is active, and the Python dependencies have been installed.

## 11. Security notes

- Do not upload `.env`, API tokens, passwords, or other secrets to GitHub.
- Do not upload `.venv/` or `frontend/node_modules/`; these folders can be recreated using the setup instructions.
- Keep the Duffel token private.
- The project uses Duffel test-mode data. Do not treat the displayed offers as live availability or confirmed prices.

## 12. Current project scope

The current application supports one-way economy flight searches and displays the returned offers. It is a learning project and does not currently book tickets or process payments.
