# TripMate

TripMate is a local AI travel-planning assistant that creates structured Rome itineraries, checks them against trip requirements, and pauses for human approval before returning a final plan.

It combines:

- **LangGraph** for orchestration and revision loops
- **Ollama** for local language-model inference
- **ChromaDB** and **Sentence Transformers** for retrieval-augmented generation (RAG)
- **Model Context Protocol (MCP)** for budget and local travel-information tools
- **FastAPI** for the HTTP API
- **Streamlit** for the browser interface

> **Project scope:** TripMate currently includes curated travel knowledge for Rome. Other destinations can be entered, but the local knowledge source and MCP destination search are Rome-specific.

---

## Features

- Generate a 1–14 day itinerary for a selected destination
- Specify a total budget and one or more interests
- Retrieve relevant Rome attractions from a persistent local ChromaDB collection
- Use Pydantic models to validate the planner's structured output
- Calculate daily budgets through an MCP tool
- Ask a reviewer agent to approve or revise the itinerary
- Limit automatic revisions to two planning cycles
- Pause for human approval or rejection
- Display approved plans through a Streamlit interface
- Preserve each in-progress trip in memory by a LangGraph thread ID

---

## How It Works

### Planning workflow

The LangGraph workflow runs in this order:

```text
START
  |
  v
Retriever --> retrieves Rome knowledge from ChromaDB
  |
  v
Planner --> creates structured itinerary with Ollama
  |
  +--> MCP tool call? --> calculate daily budget --> back to Planner
  |
  v
Reviewer --> checks destination, duration, cost, interests, and facts
  |
  +--> NEEDS_REVISION --> back to Planner (maximum two revisions)
  |
  +--> APPROVED --> Human approval interrupt
                         |
                         +--> approved --> final itinerary
                         |
                         +--> rejected --> no final itinerary
```

### Workflow state

The shared state contains:

| Field | Purpose |
|---|---|
| `destination` | Requested destination |
| `days` | Number of itinerary days |
| `budget` | Total budget |
| `daily_budget` | Budget divided by the number of days |
| `interests` | Traveler interests |
| `retrieved_context` | Relevant text retrieved from ChromaDB |
| `itinerary` | Current structured itinerary |
| `review` | Planner/reviewer feedback |
| `revision_count` | Number of planner executions |
| `human_approved` | Whether the human approved the plan |
| `final_itinerary` | Final approved itinerary |
| `messages` | LangGraph chat/tool messages |

The state and itinerary schemas are defined in [`app/graph/state.py`](app/graph/state.py).

---

## Architecture

```text
Streamlit UI
      |
      | HTTP
      v
FastAPI API
      |
      v
LangGraph workflow
      |
      +--> Retriever --> ChromaDB --> Sentence Transformers
      |
      +--> Planner --> Ollama llama3.1
      |
      +--> MCP client --> MCP server --> budget/calculator tools
      |
      +--> Reviewer --> Ollama llama3.1
      |
      +--> Human approval interrupt
```

### Important modules

| Module | Responsibility |
|---|---|
| [`app/api/main.py`](app/api/main.py) | FastAPI routes and trip/thread lifecycle |
| [`app/ui/streamlit_app.py`](app/ui/streamlit_app.py) | Browser-based trip form and approval interface |
| [`app/graph/workflow.py`](app/graph/workflow.py) | Retriever, planner, reviewer, routing, and approval nodes |
| [`app/graph/state.py`](app/graph/state.py) | LangGraph state and Pydantic itinerary schemas |
| [`app/llm/ollama.py`](app/llm/ollama.py) | Ollama model configuration and structured tool binding |
| [`app/rag/`](app/rag) | Document loading, chunking, embeddings, and vector retrieval |
| [`app/mcp/client.py`](app/mcp/client.py) | MCP server connection and LangChain tool adapter |
| [`app/mcp/server.py`](app/mcp/server.py) | MCP tools for destination information, budgets, and attractions |
| [`data/documents/rome_attractions.txt`](data/documents/rome_attractions.txt) | Curated source document for Rome |
| [`data/chroma/`](data/chroma) | Persistent ChromaDB database |

See [`docs/architecture.md`](docs/architecture.md), [`docs/ai_concepts.md`](docs/ai_concepts.md), and [`docs/development_plan.md`](docs/development_plan.md) for the project design notes.

---

## Prerequisites

### Required software

- Python 3.10 or newer
- [Ollama](https://ollama.com/)
- [`uv`](https://docs.astral.sh/uv/) for starting the MCP server through the project client
- A browser

### Ollama model

TripMate uses the `llama3.1` model. Install and run it before starting the API:

```powershell
ollama pull llama3.1
ollama list
```

Keep Ollama running in the background. The application connects to the default local Ollama endpoint.

---

## Installation on Windows

From a PowerShell terminal in the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

To keep local configuration separate from source control, copy the example environment file:

```powershell
Copy-Item .env.example .env
```

The environment file is not required for the default setup; the Ollama model is configured directly in `app/llm/ollama.py`.

---

## Running TripMate

Start Ollama in one terminal:

```powershell
ollama serve
```

On another terminal, activate the environment and start FastAPI:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.api.main:app --reload
```

The API will be available at:

- API root: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/health
- Interactive Swagger docs: http://127.0.0.1:8000/docs

Start Streamlit in a third terminal:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app/ui/streamlit_app.py
```

Open http://localhost:8501 and enter a trip request.

---

## API Usage

### Health check

```powershell
curl.exe http://127.0.0.1:8000/health
```

### Create a plan

```powershell
curl.exe -X POST http://127.0.0.1:8000/plan `
  -H "Content-Type: application/json" `
  -d '{\"destination\":\"Rome\",\"days\":3,\"budget\":600,\"interests\":[\"history\",\"food\"]}'
```

Example response shape:

```json
{
  "trip_id": "generated-thread-id",
  "status": "pending_approval",
  "message": "Do you approve this itinerary?",
  "itinerary": {
    "destination": "Rome",
    "days": [],
    "total_estimated_cost": 0
  }
}
```

The generated `trip_id` identifies the LangGraph thread and is needed to resume the approval interrupt.

### Approve or reject a plan

Approve:

```powershell
curl.exe -X POST http://127.0.0.1:8000/trips/{trip_id}/approval `
  -H "Content-Type: application/json" `
  -d '{\"approved\":true}'
```

Reject:

```powershell
curl.exe -X POST http://127.0.0.1:8000/trips/{trip_id}/approval `
  -H "Content-Type: application/json" `
  -d '{\"approved\":false}'
```

Both endpoints use the same LangGraph checkpointer thread. The Streamlit interface performs these calls automatically.

---

## RAG and Vector Data

The vector store is loaded from [`data/documents/rome_attractions.txt`](data/documents/rome_attractions.txt).

On the first call, TripMate:

1. Reads the Rome knowledge document
2. Splits it into attraction-oriented chunks
3. Generates embeddings with `all-MiniLM-L6-v2`
4. Stores chunks and embeddings in `data/chroma`
5. Reuses the collection on later calls

The retriever requests three semantically relevant documents and filters results with a maximum embedding distance of `1.5`.

### Reset the local vector store

Stop the API first, delete the contents of [`data/chroma/`](data/chroma), and restart the API. TripMate will rebuild the collection from the source document.

> Be cautious when deleting `data/chroma/` because it is a local persistent database.

---

## MCP Tools

The MCP server exposes:

- `get_destination_info(destination)`
- `calculate_daily_budget(total_budget, number_of_days)`
- `search_attractions(keyword)`

The LangGraph client currently binds `calculate_daily_budget` to the planner model. The MCP server is started from `app/mcp/client.py` using `uv` and `app/mcp/server.py`.

Test the MCP server/client manually:

```powershell
python app/mcp/client.py
```

---

## Testing and Verification

Run the test suite:

```powershell
pytest
```

Useful diagnostic scripts are in [`scripts/`](scripts):

| Script | Purpose |
|---|---|
| `test_ollama.py` | Verify Ollama connectivity |
| `test_loader.py` | Verify source document loading |
| `test_chunker.py` | Inspect RAG text chunks |
| `test_embeddings.py` | Verify embedding generation |
| `test_vector_store.py` | Build/query the ChromaDB collection |
| `test_retrieval.py` | Inspect retrieved travel context |
| `test_state.py` | Verify itinerary Pydantic schemas |
| `test_graph.py` | Inspect graph compilation |
| `test_planner_full_loop.py` | Exercise the planner/reviewer loop |
| `test_planner_tool_execution.py` | Exercise MCP tool calls |

Run one diagnostic at a time, for example:

```powershell
python scripts/test_ollama.py
python scripts/test_retrieval.py
pytest tests/test_workflow.py -v
```

Several files in `tests/` and `evaluation/` are placeholders awaiting broader automated coverage.

---

## Configuration Notes

- The default model is `llama3.1` in [`app/llm/ollama.py`](app/llm/ollama.py).
- The model temperature is set to `0.2`.
- The API allows 1–14 days and a budget greater than zero.
- The API requires at least one interest.
- Trip state is stored in `MemorySaver`, so state is lost when the API process restarts.
- The trip ID is not a database ID and is only valid for a matching running LangGraph checkpointer instance.
- The UI API URL is fixed to `http://127.0.0.1:8000`.

---

## Repository Structure

```text
tripmate-ai/
|-- app/
|   |-- api/            FastAPI application
|   |-- agents/         Agent module placeholders
|   |-- config/         Application configuration
|   |-- graph/          LangGraph state and workflow
|   |-- llm/            Ollama model setup
|   |-- mcp/            MCP client and server
|   |-- rag/            Loading, chunking, embeddings, retrieval
|   |-- tools/          Travel tool modules
|   |-- ui/             Streamlit interface
|   |-- models/         Shared model schemas
|-- data/
|   |-- documents/      Local source knowledge
|   |-- chroma/         Persistent vector database
|-- docs/               Architecture and project documentation
|-- evaluation/         Evaluation placeholders and test cases
|-- scripts/            Manual integration and diagnostic scripts
|-- tests/              Automated pytest suite
|-- requirements.txt
`-- README.md
```

---

## Troubleshooting

### `ollama` is not found

Install Ollama and add it to `PATH`, or launch the Ollama desktop application.

### The model is missing

Run:

```powershell
ollama pull llama3.1
ollama list
```

### The API cannot connect to the UI

Confirm FastAPI is running on port `8000`, then open http://127.0.0.1:8000/health.

### MCP startup fails

Confirm `uv` is installed and available:

```powershell
uv --version
```

### ChromaDB is stale or malformed

Stop TripMate and rebuild the collection by deleting [`data/chroma/`](data/chroma), then rerun the API. Rebuilding is only safe when no process is writing to the database.

### Approval fails

Approval can only resume an in-progress trip while:

- the API process that created the trip is still running
- the same process is using the matching LangGraph thread ID
- the plan is still in `pending_approval`

Restarting the API clears the in-memory checkpointer state.

---

## Development

Main development areas include:

- Expanding travel knowledge beyond Rome
- Adding persistent workflow storage
- Completing automated tests and evaluation
- Adding more MCP tools and live data providers
- Supporting environment-based model and service configuration
- Adding authentication and concurrent request handling
- Deploying the API and UI as separate services

---

## License

No license has been specified for this repository.
