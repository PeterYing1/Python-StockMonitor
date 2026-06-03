# Agent Instructions

## Project Rule: Documentation First

For this project, and for new projects created from this working pattern, start with documentation before implementation.

Required first steps for a new project:

1. Create or update `DESIGN.md`.
2. Create or update `AGENTS.md`.
3. Wait for review when the user explicitly asks to review documentation before implementation.
4. Implement only after the design and agent instructions are accepted or the user asks to proceed.

`DESIGN.md` is the source of truth for intended product behavior and architecture. `AGENTS.md` is the source of truth for how coding agents should work in this repository.

## Working Principles

- Preserve user changes. Do not revert edits you did not make unless the user explicitly asks.
- Avoid destructive Git operations such as hard resets or forced checkouts unless explicitly requested.
- Keep edits scoped to the requested task and aligned with `DESIGN.md`.
- Prefer clear, typed Python with focused modules and testable boundaries.
- Use enterprise-style layering: API, services, providers, core utilities, models, web assets, and tests.
- Do not put external provider logic directly in API routes.
- Mock external market data in tests.
- Keep runtime configuration explicit and environment-friendly.
- Add concise comments only where they clarify non-obvious behavior.

## Python Application Standards

- Use FastAPI for the web application unless `DESIGN.md` is revised.
- Use typed functions and data models where they improve correctness and readability.
- Validate API inputs and return stable error responses.
- Keep business logic in services rather than route handlers.
- Isolate yfinance access behind a provider interface.
- Use structured logging for startup, provider failures, and unexpected errors.
- Use in-memory TTL caching for the first version unless the design changes.

## Frontend Standards

- The dashboard should be the first screen at `/`.
- Use lightweight JavaScript and Chart.js for interactive charting.
- Include loading, empty, and error states.
- Keep the interface responsive and practical for repeated use.
- Do not present market data as financial advice.

## Testing Standards

- Add pytest tests for new behavior.
- Test service logic separately from API routing.
- Mock yfinance and other external data sources.
- Include API tests for successful and invalid requests.
- Include at least one dashboard smoke test.

## Delivery Checklist

Before presenting implementation work as complete:

- Confirm changed files match the requested scope.
- Run the relevant test suite when dependencies are available.
- Mention any tests that could not be run and why.
- Provide the local app URL if a dev server is started.
