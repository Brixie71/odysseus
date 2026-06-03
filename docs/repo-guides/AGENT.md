# Odysseus Repo Agent Guide

## Mission And Scope

Use this guide when reviewing Odysseus locally and you need a deterministic way
to navigate the repo.

Default priorities for this repo:

1. Architecture first
2. Security second
3. Contributor guidance only when explicitly requested

Local-only rule for this checkout:

- Do not push from this repo unless the user explicitly changes that
  instruction.

## Repo Reading Order

Read in this order unless the user asks for a narrower path:

1. `README.md`
2. `ROADMAP.md`
3. `SECURITY.md`
4. `app.py`
5. Root runtime and config files such as `.env.example`,
   `docker-compose.yml`, `requirements.txt`, and `package.json`
6. `core/`
7. High-risk `routes/`
8. `src/`
9. `services/`
10. `static/`
11. `tests/`

Reasoning:

- The docs tell you intended behavior, known weak spots, and declared trust
  boundaries.
- `app.py` tells you how the runtime is actually assembled.
- `core/` tells you where trust is enforced.
- `routes/` tells you what capabilities are exposed.
- `src/` and `services/` tell you how exposed capabilities turn into work.
- `static/` explains UX, not final trust.

## Source-Of-Truth Files

`README.md`

- Use for product intent, feature inventory, deployment shape, and the
  advertised architecture summary.

`ROADMAP.md`

- Use for active pain points, rough edges, and known cleanup targets.

`SECURITY.md`

- Use for declared deployment guidance and sensitive-surface expectations.

`app.py`

- Use for middleware, auth state wiring, request timeout policy, and the
  top-level route and static app setup.

`core/auth.py`

- Use for account lifecycle, privilege defaults, session persistence, and 2FA.

`core/middleware.py`

- Use for backend admin enforcement and security header behavior.

`core/database.py`

- Use for persisted data truth: sessions, messages, documents, tokens, and
  encrypted fields.

## Folder Priority And Dependency Flow

Treat the repo like this:

`app.py` -> `core/` -> `routes/` -> `src/` and `services/` -> `static/`

Folder interpretation rules:

- `core/` is shared infrastructure and trust-boundary code.
- `routes/` is the public API boundary.
- `src/` is mixed application logic and execution plumbing.
- `services/` is cleaner feature-focused logic where present.
- `static/` is the browser app and should not be treated as final security
  enforcement.

Structural caution:

- Do not assume `src/` owns all logic or `services/` owns all modern logic.
  Verify actual call paths before making architecture claims.

## Security Hotspots

Always inspect these before convenience features:

- `core/auth.py`
- `core/middleware.py`
- `routes/auth_routes.py`
- `routes/api_token_routes.py`
- `routes/shell_routes.py`
- `routes/mcp_routes.py`
- `routes/model_routes.py`
- `src/tool_execution.py`
- `src/tool_security.py`
- `src/secret_storage.py`
- `core/database.py`

Hotspot categories:

- Auth, sessions, and machine tokens
- Shell and tool execution
- MCP server registration and tool exposure
- Model download, model serving, and provider endpoint management
- Uploads, documents, and user-owned persistent content
- Email, webhook, and outbound integration secrets
- Anything that touches `data/`, `.env`, or admin-only routes

## Safe Assumptions Vs Unsafe Assumptions

Safe assumptions:

- `app.py` is the runtime starting point.
- `README.md`, `ROADMAP.md`, and `SECURITY.md` are the best first-pass context.
- high-risk routes deserve review before convenience routes.
- backend enforcement matters more than frontend hiding.
- tests can clarify intended behavior when structure is noisy.

Unsafe assumptions:

- a frontend restriction means a backend restriction exists
- a route is admin-gated because its name sounds sensitive
- `src/` versus `services/` ownership is clean without checking imports and
  call paths
- a helper is harmless because it is small
- a file is dead because it looks old
- a token or loopback bypass is safe without checking how it is validated

## Review Workflow By Subsystem

### Full-repo architecture review

1. Read `README.md`, `ROADMAP.md`, and `SECURITY.md`.
2. Read `app.py`.
3. Read `core/auth.py`, `core/middleware.py`, and `core/database.py`.
4. Read high-risk routes first: auth, tokens, shell, MCP, model management.
5. Read downstream execution files in `src/`.
6. Read service wrappers in `services/`.
7. Read `static/app.js` and feature modules only after backend flow is clear.
8. Use `tests/` to confirm behavior before making strong claims.

### Security review

1. Confirm identity and admin checks in backend code, not UI state.
2. Confirm which routes or tools allow execution, file access, or integration
   control.
3. Confirm what data is persisted and what is encrypted at rest.
4. Confirm which features rely on loopback, internal tokens, or local-only
   trust assumptions.
5. Confirm whether the route behavior matches the repo's written security
   policy.

### Frontend review

1. Start at `static/app.js` because it is the browser-side orchestrator.
2. Follow feature imports by task, not by folder order.
3. Treat redirects, hidden controls, and disabled buttons as UX behavior until
   backend enforcement is confirmed.

### Evidence rules

- Prefer `rg --files` for structure discovery.
- Prefer reading the concrete file over inferring from folder names.
- Use `tests/` to settle ambiguity.
- Start with `tests/test_security_regressions.py` and
  `tests/test_shell_routes.py` when reviewing privileged surfaces.
- Group findings by subsystem and risk, not alphabetically.
