# AI Task Router

A lightweight AI-powered backend service that classifies natural language tasks and is designed to route them to specialized handlers.

Built with Python, FastAPI, Pydantic, and the OpenAI SDK, with support for local and cloud-based LLMs.

## Features

- AI-powered intent classification.
- Structured outputs with Pydantic.
- Asynchronous LLM communication.
- Configurable LLM provider.
- Dependency injection.
- Application lifecycle management.
- LLM error handling.
- Automated backend tests.

## Architecture

The project follows a modular architecture with a clear separation of responsibilities. Each component has a specific role, making the system easier to test, maintain, and extend.

```mermaid
flowchart TD
    A[API Client] --> B[FastAPI]
    B --> C[Intent Classifier]
    C --> D[LLM Service]
    D --> E[LLM Provider]
    E --> D
    D --> C
    C --> B
```
The project uses a modular task routing system.

The Intent Classifier identifies the task type, and the Task Router selects the correct handler from a registry.

Each handler follows a common interface defined with a Python Protocol. This makes it possible to add new handlers without changing the main routing logic.

```mermaid
flowchart TD
    A[Task Request] --> B[Intent Classifier]
    B --> C[Task Router]
    C --> D[Handler Registry]
    D --> E[Summarize Handler]
    E --> F[LLM Service]
    F --> G[LLM Provider]
    F --> H[Structured Result]
```

### Main Components

| Component | Responsibility |
|---|---|
| API Layer | Handles HTTP requests and responses. |
| Intent Classifier | Identifies the task type from user instructions. |
| LLM Service | Manages communication with the LLM provider. |
| Models | Defines data structures and validation rules. |
| Configuration | Manages application settings and environment variables. |
| Dependencies | Provides shared components to API endpoints. |
| Task Router | Selects and executes the correct handler. |
| Task Handler | Defines a common interface for all handlers. |
| Summarize Handler | Generates text summaries using an LLM. |

The LLM client is initialized during application startup, shared across requests, and closed during shutdown.
The routing system can currently execute summarization tasks through a standalone script. Full API integration and additional handlers are planned for the next version.

## Technology Stack

- Python 3.12
- FastAPI
- Pydantic
- Pydantic Settings
- OpenAI SDK
- AsyncIO
- uv
- Pytest
- Ruff
- Mypy

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks the API status. |
| GET | `/capabilities` | Lists planned task types. |
| POST | `/route` | Classifies a natural language instruction. |
| POST | `/tasks` | Task execution endpoint (placeholder). |

## Getting Started

Create and activate a virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Install the project and development dependencies:

```bash
uv sync
```

Create the environment configuration:

```bash
cp .env.example .env
```

Update the `.env` file with your LLM provider settings.

Start the application:

```bash
uvicorn app.main:app --reload
```

API documentation is available at:

http://localhost:8000/docs

## Testing and Code Quality

The project includes automated unit and integration tests.

Mock and AsyncMock are used to simulate LLM responses and provider errors. FastAPI dependency overrides allow API testing without external services.

The test suite covers:

- API endpoints and request validation.
- Intent classifier behavior.
- LLM service communication.
- Structured response handling.
- Provider errors and timeouts.
- LLM client cleanup.

All automated tests can run without a real LLM or API key.

### Run Tests

```bash
uv run pytest -v
```

### Code Coverage

```bash
uv run pytest --cov=app --cov-branch
```

### Code Quality

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy app tests
```

LLM response quality and classification accuracy will be measured in a future version.
```

## Roadmap

- [x] Backend Foundation
- [x] Backend Testing
- [x] LLM Integration
- [x] FastAPI Integration
- [x] AI Testing
- [-] Intelligent Task Routing
- [ ] Specialized Task Handlers
- [ ] LLM Evaluation and Observability
- [ ] Docker and CI/CD
- [ ] Cloud Deployment

## Project Status

Current version: **0.3.0**

The project is under active development, with the goal of building an extensible architecture for intelligent task routing and agent-based systems.