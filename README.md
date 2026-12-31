# Project 03: Oracle Fusion Enterprise AI Agent

## Project objective
Build a conversational enterprise agent that interprets questions, selects invoice, payment, or supplier lookup tools, and returns information through a FastAPI service.

## Business problem
Enterprise users need a controlled natural-language interface for read-oriented ERP inquiries, with authentication, role checks, request tracking, and audit events.

## Concepts learned
Tool routing, LLM-assisted intent handling, REST adapters, JWT authentication, OAuth-style client credential validation, role-based access control, correlation IDs, structured errors, and audit logging.

## Architecture
`Client -> authenticated FastAPI agent -> LLM/tool router -> ERP REST client -> local Fusion backend -> SQLite`. A separate audit store records security and request events. The local backend exposes invoice, payment, and supplier lookup routes.

## Technologies
Python, FastAPI, Pydantic, Requests, Ollama, PyJWT, python-dotenv, SQLite, and pytest.

## Implementation
The `app/` package contains the agent, security/authentication, request middleware, tools, ERP client, and audit service. `fusion_backend/` provides the local ERP-style API and database. `tests/` contains agent, auth/tool, REST client, and backend tests.

## Installation
Use Python 3.10 or later. Create and activate a virtual environment, then install the dependencies:

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set local JWT and OAuth client values in `.env` before starting the agent. Keep `.env` private. Ollama must be available at the configured local endpoint for LLM-backed requests. The checked-in local `.env` is excluded and must never be copied into a repository.

## Execution
Start the local backend and agent in separate terminals from the project directory:

```powershell
python -m uvicorn fusion_backend.main:app --reload --port 8001
python -m uvicorn app.main:app --reload --port 8000
```

Use the API documentation at `http://127.0.0.1:8000/docs`. Configure `ERP_BASE_URL` in `.env` to point to the local backend as specified by `.env.example`.

## Testing and validation
`tests/` contains automated tests for the agent, authentication, tools, REST client, and SQLite backend. Run `python -m pytest`. Tests were not run as part of this repository preparation.

## Simulation versus real integration
The repository includes a local SQLite-backed ERP-style service for learning. It does not establish a live Oracle Fusion connection. Ollama is a local model integration when configured and running.

## Known limitations
The ERP backend is a local simulation, not Oracle Fusion. The project has no pre-existing dependency lock file, and deployment, secret management, and production identity integration require additional work. Existing local databases, logs, and `.env` are excluded from version control.

## Future enhancements
Add pinned and reviewed dependencies, a documented deployment profile, integration tests against a dedicated disposable backend, and a separately implemented Oracle Fusion adapter with managed credentials.

## Learning documents

See [`docs/learning/`](docs/learning/README.md) for the selected master implementation guide. Its request and audit examples describe the local learning environment.
