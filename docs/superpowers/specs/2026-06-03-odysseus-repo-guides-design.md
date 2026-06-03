# Odysseus Repo Guides Design

Date: 2026-06-03
Scope: Local-only design for an architecture-first and security-second review of Odysseus, plus two repo guide files for beginners and future code agents.

## Objective

Create a small local documentation set that does three things:

1. Explains Odysseus to a beginner in plain language.
2. Reviews the system architecture using a curated "system-critical files first" map grouped by folder.
3. Gives a future agent concrete navigation rules for safe, consistent repo analysis.

This work is explicitly local-only. No push, PR, or publication should happen from this checkout.

## Constraints

- Do not push to the upstream repository.
- Local unpushed file edits are allowed.
- Ignore contributor-onboarding review as a primary goal.
- Review order is:
  1. Architecture
  2. Security
- The review should be beginner-readable without becoming vague.
- The guide should help both humans and agents, but not by mixing both audiences into a single unclear narrative.

## Deliverables

Create a new local folder:

`docs/repo-guides/`

Planned files:

- `docs/repo-guides/SKILL.md`
- `docs/repo-guides/AGENT.md`

## File Roles

### `SKILL.md`

Primary audience: beginner human reader.

Purpose:

- Explain what Odysseus is.
- Explain how the system is layered.
- Walk through the repo using a curated set of system-critical files.
- Highlight architectural responsibilities and common points of confusion.
- Add beginner-level security callouts where the code is privileged or risky.

### `AGENT.md`

Primary audience: future code agent or advanced reviewer.

Purpose:

- Define a stable repo navigation order.
- Point to authoritative files first.
- Warn about architectural overlap and trust-boundary pitfalls.
- Provide concrete review rules for future architecture and security analysis.

## Recommended Structure

### Folder

`docs/repo-guides/`

### `SKILL.md` sections

1. What Odysseus is
2. How the system is layered
3. What to read first
4. Curated folder-by-folder architecture map
5. Security-sensitive parts of the repo
6. Known architectural tensions
7. Suggested reading path for beginners

### `AGENT.md` sections

1. Mission and scope
2. Repo reading order
3. Source-of-truth files
4. Folder priority and dependency flow
5. Security hotspots
6. Safe assumptions vs unsafe assumptions
7. Review workflow by subsystem

## Architecture Review Method

The architecture review should follow runtime flow before static structure.

Recommended order:

1. `README.md`, `ROADMAP.md`, `SECURITY.md`
2. Root runtime and config files
3. `app.py`
4. `core/`
5. `routes/`
6. `src/`
7. `services/`
8. `static/`
9. `mcp_servers/`, `scripts/`, `tests/`, `docs/`

This avoids two common mistakes:

- treating the repo as a flat list of files
- starting in the frontend before understanding backend control flow

## Curated Folder Map

The review should not try to explain every file equally. It should explain the critical files first, grouped by folder.

### Root / runtime entry

Priority files:

- `app.py`
- `docker-compose.yml`
- `.env.example`
- `requirements.txt`
- `package.json`
- `pyproject.toml`

### `core/`

Priority files:

- `core/auth.py`
- `core/middleware.py`
- `core/database.py`
- `core/constants.py`
- `core/models.py`
- `core/platform_compat.py`

### `routes/`

Priority files:

- `routes/auth_routes.py`
- `routes/chat_routes.py`
- `routes/shell_routes.py`
- `routes/mcp_routes.py`
- `routes/api_token_routes.py`
- `routes/model_routes.py`
- `routes/research_routes.py`
- `routes/upload_routes.py`
- `routes/email_routes.py`
- `routes/task_routes.py`
- `routes/memory_routes.py`

### `src/`

Priority files:

- `src/llm_core.py`
- `src/agent_loop.py`
- `src/tool_execution.py`
- `src/tool_security.py`
- `src/chat_processor.py`
- `src/model_context.py`
- `src/mcp_manager.py`
- `src/prompt_security.py`
- `src/request_models.py`
- `src/secret_storage.py`

### `services/`

Priority files:

- `services/memory/service.py`
- `services/search/service.py`
- `services/research/service.py`
- `services/shell/service.py`
- `services/hwfit/*`

### `static/`

Priority files:

- `static/index.html`
- `static/app.js`
- `static/style.css`
- major feature modules under `static/js/`

### Support areas

Priority areas:

- `mcp_servers/`
- `scripts/`
- `tests/`
- `docs/`

## Per-File Review Template

Each critical file entry should use a stable beginner-friendly format:

- What it is
- Why it matters
- What it depends on
- What can break if changed
- What to read next

This format keeps the review readable and also gives an agent navigational edges between files.

## Security Review Method

Security review comes after the architecture map so the reader understands what the dangerous components actually do.

Security buckets:

1. Auth and identity
2. Dangerous execution surfaces
3. Data and secrets
4. Network and external integrations
5. Frontend trust boundary

## Security Focus Areas

### Auth and identity

Files:

- `core/auth.py`
- `core/middleware.py`
- `routes/auth_routes.py`
- `routes/api_token_routes.py`

Questions:

- How is identity established?
- How is admin authority checked?
- What bypasses exist and why?

### Dangerous execution surfaces

Files:

- `routes/shell_routes.py`
- `routes/mcp_routes.py`
- `src/tool_execution.py`
- `src/tool_security.py`

Questions:

- Who can execute commands or register tools?
- Which protections are route-level versus tool-level?
- Which paths would become remote code execution if mis-gated?

### Data and secrets

Files:

- `core/database.py`
- `src/secret_storage.py`
- upload/document/memory-related routes and services
- `.env.example`

Questions:

- What data is stored?
- What data is encrypted?
- What data must never be committed or exposed?

### Network and external integrations

Files:

- `src/llm_core.py`
- model, email, webhook, research, and MCP-related routes

Questions:

- What leaves the machine?
- Which endpoints are trusted?
- Where do timeouts and validation matter?

### Frontend trust boundary

Files:

- `static/`
- `core/middleware.py`

Questions:

- Which controls are browser-only?
- Which controls are actually enforced server-side?

## Agent Navigation Rules

`AGENT.md` should contain concrete rules, not only repo descriptions.

Required rules:

1. Start with `README.md`, `ROADMAP.md`, and `SECURITY.md`.
2. Treat `app.py` as the runtime entrypoint.
3. Treat `routes/` as the public API boundary.
4. Treat `core/` as shared infrastructure and trust-boundary code.
5. Treat `src/` and `services/` as potentially overlapping layers; verify actual usage before making architecture claims.
6. Review security-sensitive routes before reviewing convenience features.
7. Use `tests/` as behavioral evidence when intent is unclear.
8. Do not assume frontend checks are sufficient; confirm backend enforcement.
9. Group findings by subsystem and risk, not alphabetically.

## Expected Findings Tone

The review should be direct and beginner-readable:

- plain language first
- accurate terminology second
- no performative jargon
- no fake certainty where the repo appears transitional

## Implementation Boundary

This design only covers the content and structure of:

- `docs/repo-guides/SKILL.md`
- `docs/repo-guides/AGENT.md`

It does not propose code refactors, security fixes, or route behavior changes in this step.

## Acceptance Criteria

The result is successful when:

- a beginner can understand where the important backend and frontend pieces live
- an agent can follow a deterministic repo reading order
- the architecture review is curated rather than exhaustive
- the security review clearly marks privileged and dangerous surfaces
- all changes remain local and unpushed
