# Odysseus Repo Skill Guide

## What Odysseus Is

Odysseus is a self-hosted AI workspace. It combines chat, agents, model
management, documents, memory, search, email, calendar, tasks, and an image
editor inside one FastAPI application with a browser frontend.

The beginner view to keep in mind is simple:

- `app.py` starts the server and wires the system together.
- `core/` holds the shared infrastructure and trust-boundary code.
- `routes/` exposes the HTTP features.
- `src/` contains much of the application logic and execution plumbing.
- `services/` contains some cleaner feature-focused service wrappers.
- `static/` contains the browser application.

## How The System Is Layered

The practical runtime flow is:

`app.py` -> `core/` -> `routes/` -> `src/` and `services/` -> `static/`

That order matters more than the folder names alone. If you jump into the UI
first, the repo will feel much noisier than it really is.

Two architectural facts are important for beginners:

- `routes/` is the public API boundary. It decides what capabilities are
  exposed to the browser or API callers.
- `src/` and `services/` overlap. This repo is usable, but it is not split
  into one perfectly clean architecture style.

## What To Read First

Start here before reading feature code:

1. `README.md`
2. `ROADMAP.md`
3. `SECURITY.md`
4. `app.py`

Those four files tell you:

- what the app claims to do
- where the author already expects rough edges
- where the dangerous trust boundaries are
- how the runtime is assembled

## Curated Architecture Map

This is not an every-file map. It is a system-critical map grouped by folder.

### Root / Runtime Entry

`app.py`

- What it is: the FastAPI entrypoint and runtime orchestrator.
- Why it matters: it loads environment variables, installs middleware, sets
  request timeouts, initializes auth state, and mounts the route surface.
- What can break if changed: auth flow, request handling, app-wide state, and
  route registration.
- What to read next: `core/auth.py`, `core/middleware.py`, `core/database.py`.

`docker-compose.yml`

- What it is: the recommended local deployment shape.
- Why it matters: it shows which supporting services the app expects in the
  common containerized setup.
- What to read next: `.env.example`, `README.md`.

`.env.example`

- What it is: deployment-level configuration defaults.
- Why it matters: it reveals the main environment switches, especially auth,
  ports, database settings, and provider endpoints.
- What to read next: `README.md`, `SECURITY.md`.

`requirements.txt` and `package.json`

- What they are: backend and small frontend/tooling dependency entry points.
- Why they matter: they tell you the app is primarily Python/FastAPI with a
  browser frontend, not a Node-first architecture.

`pyproject.toml`

- What it is: a lightweight Python project metadata marker.
- Why it matters: it confirms the repo is organized as a Python application
  even though much of the day-to-day runtime behavior is driven by `app.py` and
  `requirements.txt`.

### `core/`

`core/auth.py`

- What it is: account creation, password hashing, session persistence, 2FA, and
  privilege defaults.
- Why it matters: this is one of the main trust-boundary files in the repo.
- What can break if changed: login, admin status, session revocation, account
  lifecycle, per-user privilege handling.
- What to read next: `routes/auth_routes.py`, `routes/api_token_routes.py`.

`core/middleware.py`

- What it is: shared admin checks and security header middleware.
- Why it matters: it contains real backend enforcement, including admin gating
  and the internal-tool trust path.
- What can break if changed: admin-only routes, CSP behavior, framing rules,
  and trusted internal loopback behavior.
- What to read next: `app.py`, `routes/mcp_routes.py`, `routes/model_routes.py`.

`core/database.py`

- What it is: SQLAlchemy engine setup and the persisted data model.
- Why it matters: this file shows what the app really stores, including
  sessions, messages, documents, API tokens, and encrypted-at-rest values.
- What can break if changed: ownership, persistence, migrations, encryption
  boundaries, and many route behaviors downstream.
- What to read next: document, session, token, and model-related routes.

`core/platform_compat.py`

- What it is: portability helpers for Windows and POSIX differences.
- Why it matters: this repo explicitly supports Windows, Linux, and macOS, so
  compatibility code is not optional glue.

### `routes/`

`routes/auth_routes.py`

- What it is: login, logout, signup, first-run setup, and user-management
  endpoints.
- Why it matters: it is the HTTP face of identity and account control.
- What can break if changed: setup flow, rate limiting, cookie behavior, and
  per-user session access.
- What to read next: `core/auth.py`.

`routes/chat_routes.py`

- What it is: the main chat and streaming endpoints.
- Why it matters: it is the main user-facing path into context building, model
  calls, and agent behavior.
- What can break if changed: session ownership checks, chat flow, research
  injection, and saved conversation state.
- What to read next: `src/llm_core.py`, `src/chat_processor.py`.

`routes/shell_routes.py`

- What it is: user-facing shell execution and shell streaming endpoints.
- Why it matters: this is a privileged execution surface and should be treated
  as dangerous by default.
- What can break if changed: admin-only execution boundaries, timeouts,
  streaming behavior, and platform-specific shell handling.
- What to read next: `src/tool_execution.py`, `src/tool_security.py`.

`routes/mcp_routes.py`

- What it is: MCP server registration and management.
- Why it matters: adding a stdio MCP server is effectively giving the app a new
  integration that may execute external tools or binaries.
- What can break if changed: admin-only integration control, OAuth setup,
  server registration, and tool exposure.
- What to read next: `src/mcp_manager.py`, `mcp_servers/`.

`routes/api_token_routes.py`

- What it is: admin-only API token listing, creation, and deletion.
- Why it matters: it controls a machine-facing authentication surface.
- What can break if changed: token issuance, token revocation, and token-cache
  invalidation.
- What to read next: `core/auth.py`, `core/database.py`.

`routes/model_routes.py`

- What it is: provider and model-endpoint management.
- Why it matters: it sits near provider trust, endpoint discovery, and model
  inventory behavior.
- What can break if changed: endpoint probing, curated model lists, provider
  auth header behavior, and admin management flow.
- What to read next: `src/llm_core.py`.

### `src/`

`src/llm_core.py`

- What it is: outbound LLM transport, provider detection, request retries, and
  host-cooldown behavior.
- Why it matters: it is the center of remote and local model communication.
- What can break if changed: provider compatibility, timeout behavior, retry
  behavior, and model-call reliability.
- What to read next: `routes/chat_routes.py`, `routes/model_routes.py`.

`src/tool_execution.py`

- What it is: the tool dispatcher used by the agent layer.
- Why it matters: this is where model-chosen tool calls become real execution.
- What can break if changed: shell/python/file tools, MCP-backed tool routing,
  timeouts, and agent progress behavior.
- What to read next: `src/tool_security.py`.

`src/tool_security.py`

- What it is: server-side rules for blocking dangerous tools from non-admin
  users.
- Why it matters: it documents what the app already considers privileged.
- What can break if changed: non-admin exposure of shell, file, email, token,
  MCP, and model-management capabilities.

`src/secret_storage.py`

- What it is: Fernet-based encryption for secrets stored in the database.
- Why it matters: it explains what "encrypted at rest" means in this repo and
  what that protection does not cover.
- What can break if changed: email/integration secret decryption, key handling,
  and fail-soft behavior on corrupt data.

`src/mcp_manager.py`

- What it is: runtime MCP server connection and lifecycle management.
- Why it matters: it sits behind the MCP route layer and controls how external
  tool servers are actually brought into the app.

### `services/`

`services/memory/service.py`

- What it is: a memory service wrapper around stored memory and optional vector
  memory.
- Why it matters: it shows a cleaner service-style design direction than some
  of the older mixed logic in `src/`.
- What can break if changed: memory storage, lookup, and vector fallback
  behavior.

`services/search/service.py`, `services/research/service.py`, `services/shell/service.py`

- What they are: service-layer entry points for focused subsystems.
- Why they matter: they show where the repo is becoming more modular, even if
  not every feature has been migrated into the same pattern.

### `static/`

`static/index.html`, `static/app.js`, `static/style.css`

- What they are: the browser app shell and orchestrator.
- Why they matter: `static/app.js` imports many modules and acts as a frontend
  coordinator, while the HTML and CSS define the main interface shell.
- What can break if changed: app boot, module wiring, session redirects, and UI
  shell behavior.
- What to read next: `static/js/` modules by feature, not alphabetically.

### Support Areas

`mcp_servers/`

- Why it matters: built-in MCP servers extend the app's tool surface without
  going through third-party registrations only.

`scripts/`

- Why it matters: setup, migration, helper, and operational scripts often
  reveal how the repo is actually used in practice.

`tests/`

- Why it matters: tests are the best place to confirm behavior when code
  organization is noisy or transitional.
- Where to start: `tests/test_security_regressions.py` and
  `tests/test_shell_routes.py` are strong early reads when the question is
  "what must not regress?"

`docs/`

- Why it matters: the landing page and media assets are separate from the app
  runtime, so do not confuse demo assets with backend logic.

## Security-Sensitive Areas

Architecture explains where the system is. Security explains where the trust is.

`core/auth.py`, `core/middleware.py`, `routes/auth_routes.py`, and
`routes/api_token_routes.py`

- These define identity, admin checks, session control, and machine tokens.

`routes/shell_routes.py`, `routes/mcp_routes.py`, `src/tool_execution.py`, and
`src/tool_security.py`

- These define dangerous execution surfaces. If they are mis-gated, the result
  is not a minor UI bug. It is a real privilege problem.

`core/database.py` and `src/secret_storage.py`

- These define what is stored and what is encrypted at rest.

`static/`

- The frontend can hide or dim dangerous controls, but backend routes are the
  real security boundary.

## Known Architectural Tensions

- `src/` and `services/` both contain business logic, which suggests ongoing
  evolution rather than a finished split.
- `routes/` exposes a very large feature surface, so reading by risk is better
  than reading alphabetically.
- `static/js/` is broad enough that a beginner should not treat it as the first
  place to learn the system.
- The repo mixes product code, operational scripts, and landing-page assets, so
  not every top-level area has the same runtime importance.

## Suggested Reading Path

1. `README.md`
2. `ROADMAP.md`
3. `SECURITY.md`
4. `app.py`
5. `core/auth.py`
6. `core/middleware.py`
7. `core/database.py`
8. `routes/auth_routes.py`
9. `routes/chat_routes.py`
10. `routes/shell_routes.py`
11. `routes/mcp_routes.py`
12. `routes/api_token_routes.py`
13. `routes/model_routes.py`
14. `src/llm_core.py`
15. `src/tool_execution.py`
16. `src/tool_security.py`
17. `src/secret_storage.py`
18. `services/memory/service.py`
19. `static/app.js`
