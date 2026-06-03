# Odysseus Repo Guides Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create `docs/repo-guides/SKILL.md` and `docs/repo-guides/AGENT.md` as local-only repo guides that explain Odysseus's architecture first and security second.

**Architecture:** The implementation adds one new documentation folder and two focused Markdown guides. `SKILL.md` is the beginner-facing system map; `AGENT.md` is the deterministic navigation and review guide for future agents and advanced reviewers.

**Tech Stack:** Markdown, Git, PowerShell, existing Python/FastAPI repo structure

---

### Task 1: Create the repo-guides folder and starter files

**Files:**
- Create: `docs/repo-guides/SKILL.md`
- Create: `docs/repo-guides/AGENT.md`
- Verify: `README.md`
- Verify: `ROADMAP.md`
- Verify: `SECURITY.md`

- [ ] **Step 1: Create the starter files with top-level headings**

```markdown
# Odysseus Repo Skill Guide

## What Odysseus Is

## How The System Is Layered

## What To Read First

## Curated Architecture Map

## Security-Sensitive Areas

## Known Architectural Tensions

## Suggested Reading Path
```

```markdown
# Odysseus Repo Agent Guide

## Mission And Scope

## Repo Reading Order

## Source-Of-Truth Files

## Folder Priority And Dependency Flow

## Security Hotspots

## Safe Assumptions Vs Unsafe Assumptions

## Review Workflow By Subsystem
```

- [ ] **Step 2: Write the files into place**

Run: create the files with `apply_patch`, not shell redirection.

Expected: `docs/repo-guides/SKILL.md` and `docs/repo-guides/AGENT.md` exist with the section headings above.

- [ ] **Step 3: Verify the files were created**

Run: `rg --files docs/repo-guides`

Expected:

```text
docs/repo-guides/SKILL.md
docs/repo-guides/AGENT.md
```

- [ ] **Step 4: Verify the repo context documents are available for cross-checking**

Run: `rg --files README.md ROADMAP.md SECURITY.md`

Expected:

```text
README.md
ROADMAP.md
SECURITY.md
```

- [ ] **Step 5: Commit**

```bash
git add docs/repo-guides/SKILL.md docs/repo-guides/AGENT.md
git commit -m "docs: add repo guide scaffolds"
```

### Task 2: Write the beginner-facing architecture and security guide

**Files:**
- Modify: `docs/repo-guides/SKILL.md`
- Verify: `app.py`
- Verify: `core/auth.py`
- Verify: `core/middleware.py`
- Verify: `core/database.py`
- Verify: `routes/chat_routes.py`
- Verify: `routes/shell_routes.py`
- Verify: `routes/mcp_routes.py`
- Verify: `src/llm_core.py`
- Verify: `src/tool_execution.py`
- Verify: `src/tool_security.py`
- Verify: `services/memory/service.py`

- [ ] **Step 1: Add the beginner overview and layered-system explanation**

```markdown
## What Odysseus Is

Odysseus is a self-hosted AI workspace. It combines chat, agents, local and remote model access, documents, search, memory, email, calendar, tasks, and an image editor inside one FastAPI app with a browser frontend.

## How The System Is Layered

At a high level, the system starts in `app.py`, uses `core/` for shared infrastructure such as auth, middleware, and database models, exposes features through `routes/`, keeps much of the application logic in `src/`, adds some cleaner feature-specific services in `services/`, and serves the UI from `static/`.

The important beginner warning is that `src/` and `services/` overlap. This repo is understandable, but it does not follow one perfectly clean architecture line. Read runtime flow first, then folder structure.
```

- [ ] **Step 2: Add the curated folder-by-folder architecture map**

```markdown
## Curated Architecture Map

### Root / Runtime Entry

- `app.py`
  - What it is: the FastAPI entrypoint and runtime orchestrator.
  - Why it matters: it wires middleware, auth, routes, timeouts, and app state together.
  - What to read next: `core/middleware.py`, `core/auth.py`, then `routes/`.

### `core/`

- `core/auth.py`
  - What it is: user accounts, password hashing, session storage, and privilege defaults.
  - Why it matters: this is one of the main trust-boundary files.
  - What can break if changed: login, admin checks, session persistence.

- `core/middleware.py`
  - What it is: shared admin checks and response security headers.
  - Why it matters: it contains a real backend security boundary, not just UI logic.
  - What can break if changed: admin gating, CSP behavior, internal tool trust flow.

- `core/database.py`
  - What it is: SQLAlchemy models and database setup.
  - Why it matters: this shows what persistent data the app actually stores.
  - What can break if changed: session data, documents, tokens, ownership, encrypted values.

### `routes/`

- `routes/chat_routes.py`
  - What it is: the main chat and streaming endpoints.
  - Why it matters: this is the user-facing path into model calls, context building, and agent behavior.

- `routes/shell_routes.py`
  - What it is: browser-facing shell execution endpoints.
  - Why it matters: this is a privileged execution surface and should be treated as dangerous by default.

- `routes/mcp_routes.py`
  - What it is: MCP server registration and management.
  - Why it matters: adding a stdio MCP server is equivalent to giving the app a new code-execution-capable integration.

### `src/`

- `src/llm_core.py`
  - What it is: outbound model-call transport and provider adaptation.
  - Why it matters: it is the center of remote/local LLM communication.

- `src/tool_execution.py`
  - What it is: agent tool dispatcher.
  - Why it matters: this is where tool use becomes real execution.

- `src/tool_security.py`
  - What it is: server-side rules for blocking dangerous tools from non-admin users.
  - Why it matters: it explains what the app already considers privileged.

### `services/`

- `services/memory/service.py`
  - What it is: a cleaner memory service wrapper over stored and vector-backed memory.
  - Why it matters: it shows the service-style design direction that coexists with older `src/` logic.

### `static/`

- `static/index.html`, `static/app.js`, `static/style.css`
  - What they are: the frontend shell.
  - Why they matter: they hold the user experience, but they are not the final security boundary.
```

- [ ] **Step 3: Add security-sensitive areas, architectural tensions, and a reading path**

```markdown
## Security-Sensitive Areas

- Auth and identity live in `core/auth.py`, `core/middleware.py`, and auth/token routes.
- Dangerous execution surfaces live in shell, tool, MCP, upload, and model-management paths.
- Data and secret handling live in `.env`, `data/`, `core/database.py`, and `src/secret_storage.py`.
- Frontend checks are helpful UX, but backend routes are the real trust boundary.

## Known Architectural Tensions

- `src/` and `services/` both contain business logic, which suggests ongoing evolution rather than a finished architecture split.
- `routes/` has a large feature surface, so reviewing routes by risk is better than reading them alphabetically.
- `static/js/` is broad enough that a beginner should only dive in after understanding the backend entry path.

## Suggested Reading Path

1. `README.md`
2. `ROADMAP.md`
3. `SECURITY.md`
4. `app.py`
5. `core/auth.py`
6. `core/middleware.py`
7. `core/database.py`
8. `routes/chat_routes.py`
9. `routes/shell_routes.py`
10. `routes/mcp_routes.py`
11. `src/llm_core.py`
12. `src/tool_execution.py`
13. `services/memory/service.py`
```

- [ ] **Step 4: Run content verification against the critical files**

Run:

```powershell
Get-Content app.py -TotalCount 120
Get-Content core\auth.py -TotalCount 120
Get-Content core\middleware.py -TotalCount 120
Get-Content core\database.py -TotalCount 120
Get-Content routes\chat_routes.py -TotalCount 120
Get-Content routes\shell_routes.py -TotalCount 120
Get-Content routes\mcp_routes.py -TotalCount 120
Get-Content src\llm_core.py -TotalCount 120
Get-Content src\tool_execution.py -TotalCount 120
Get-Content src\tool_security.py -TotalCount 120
Get-Content services\memory\service.py -TotalCount 120
```

Expected: the guide descriptions still match the actual responsibilities in those files.

- [ ] **Step 5: Commit**

```bash
git add docs/repo-guides/SKILL.md
git commit -m "docs: add beginner repo skill guide"
```

### Task 3: Write the agent-facing navigation and review guide

**Files:**
- Modify: `docs/repo-guides/AGENT.md`
- Verify: `README.md`
- Verify: `ROADMAP.md`
- Verify: `SECURITY.md`
- Verify: `app.py`
- Verify: `routes/`
- Verify: `core/`
- Verify: `src/`
- Verify: `services/`
- Verify: `tests/`

- [ ] **Step 1: Add mission, scope, and deterministic reading order**

```markdown
## Mission And Scope

Use this guide when reviewing Odysseus locally. The priority order is architecture first, security second, contributor guidance ignored unless the task explicitly asks for it.

Do not push from this checkout unless the user explicitly changes that instruction.

## Repo Reading Order

1. Read `README.md`, `ROADMAP.md`, and `SECURITY.md`.
2. Read root runtime files such as `app.py`, `.env.example`, `docker-compose.yml`, `requirements.txt`, and `package.json`.
3. Read `core/` to understand auth, middleware, models, and database setup.
4. Read high-risk routes before convenience routes.
5. Read `src/` and `services/` as overlapping application layers.
6. Read `static/` only after backend control flow is clear.
7. Use `tests/` to confirm behavior when naming or structure is ambiguous.
```

- [ ] **Step 2: Add source-of-truth files, folder flow, and security hotspots**

```markdown
## Source-Of-Truth Files

- `README.md`: product intent and feature inventory.
- `ROADMAP.md`: known weak spots and active pain points.
- `SECURITY.md`: deployment and trust-boundary guidance.
- `app.py`: runtime wiring and middleware/auth registration.
- `core/auth.py`: identity and privilege model.
- `core/middleware.py`: admin checks and security headers.
- `core/database.py`: persisted data model.

## Folder Priority And Dependency Flow

Runtime flow should usually be read as:

`app.py` -> `core/` -> `routes/` -> `src/` and `services/` -> `static/`

Treat `routes/` as the public API boundary, `core/` as shared infrastructure, `src/` as mixed application logic, and `services/` as cleaner feature-focused logic where it exists.

## Security Hotspots

- Auth, sessions, and API tokens
- Shell and tool execution
- MCP server management
- Uploads and documents
- Email, webhooks, and external integrations
- Model download/serve management
- Anything that touches `data/`, secrets, or admin-only routes
```

- [ ] **Step 3: Add agent rules and subsystem review workflow**

```markdown
## Safe Assumptions Vs Unsafe Assumptions

Safe assumptions:
- `app.py` is the runtime starting point.
- security-sensitive features are more important than convenience features during review.
- tests can clarify intended behavior when code organization is noisy.

Unsafe assumptions:
- a frontend restriction means a backend restriction exists.
- a feature is safe because the file name sounds harmless.
- `src/` versus `services/` ownership is clean without checking call sites.
- a route is admin-gated without confirming the actual backend guard.

## Review Workflow By Subsystem

1. Start with docs and root runtime files.
2. Inspect trust-boundary code in `core/`.
3. Inspect high-risk routes such as auth, shell, MCP, tokens, uploads, and model controls.
4. Inspect the downstream execution logic in `src/`.
5. Inspect `services/` for the cleaner service abstractions and overlap points.
6. Inspect `static/` for UX flow only after backend enforcement is understood.
7. Check `tests/` for behavioral confirmation before making strong claims.
```

- [ ] **Step 4: Verify the guide reflects the repo structure**

Run:

```powershell
rg --files core routes services src static tests
Get-Content README.md -TotalCount 80
Get-Content ROADMAP.md -TotalCount 80
Get-Content SECURITY.md -TotalCount 80
Get-Content app.py -TotalCount 120
```

Expected: the reading order, trust-boundary rules, and folder descriptions match the repo as checked in this checkout.

- [ ] **Step 5: Commit**

```bash
git add docs/repo-guides/AGENT.md
git commit -m "docs: add repo agent guide"
```

### Task 4: Final consistency pass and local-only verification

**Files:**
- Modify: `docs/repo-guides/SKILL.md`
- Modify: `docs/repo-guides/AGENT.md`
- Verify: `docs/superpowers/specs/2026-06-03-odysseus-repo-guides-design.md`

- [ ] **Step 1: Compare the written guides against the approved design**

Run:

```powershell
Get-Content -Raw docs\superpowers\specs\2026-06-03-odysseus-repo-guides-design.md
Get-Content -Raw docs\repo-guides\SKILL.md
Get-Content -Raw docs\repo-guides\AGENT.md
```

Expected: both guide files cover the approved scope, preserve the architecture-first/security-second order, and keep the work local-only.

- [ ] **Step 2: Search for obvious omissions or placeholder language**

Run:

```powershell
Select-String -Path docs\repo-guides\SKILL.md,docs\repo-guides\AGENT.md -Pattern "TODO","TBD","placeholder","lorem","fix later"
```

Expected: no matches.

- [ ] **Step 3: Review the diff for only the intended local documentation changes**

Run:

```bash
git diff -- docs/repo-guides docs/superpowers/plans/2026-06-03-odysseus-repo-guides.md
```

Expected: only the new guide files and the plan file appear in the diff for this work.

- [ ] **Step 4: Verify working tree state before final handoff**

Run:

```bash
git status --short
```

Expected: the repo shows the intended documentation changes plus any unrelated pre-existing local changes outside this task.

- [ ] **Step 5: Commit**

```bash
git add docs/repo-guides/SKILL.md docs/repo-guides/AGENT.md docs/superpowers/plans/2026-06-03-odysseus-repo-guides.md
git commit -m "docs: add local odysseus repo guides"
```
