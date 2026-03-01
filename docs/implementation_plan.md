# Implementation Plan (V2)

## Objective

Implement a dual-lane ReAct analytics agent where memory OFF can diverge and memory ON converges via approved notebook workflows.

## Phase 0: V2 Scaffolding

- Create `src_v2` packages:
  - `api`
  - `agents`
  - `orchestrator`
  - `models`
  - `ui`
- Define lane/session/mode data contracts.
- Add placeholder API and UI entrypoints.

## Phase 1: ReAct Core

- Implement CrewAI ReAct loop with persistent lane context.
- Add per-turn execution state model.
- Add same-question dual-lane dispatch endpoint.

Acceptance:
- Two lanes can receive the same question and respond independently.

## Phase 2: Tool Layer and Guardrails

- Implement `schema_explorer`.
- Implement guarded `sql_runner`.
- Implement `python_runner` for analysis transforms.
- Add policy middleware for anti-dump protections.

Acceptance:
- Agent can answer analytics questions with SQL+Python while respecting preview limits.

## Phase 3: Notebook Memory Engine

- Implement approved notebook template storage and retrieval.
- Implement `notebook_runner`:
  - input binding
  - ordered cell execution
  - preview output extraction
- Enforce mode gate:
  - ON can use notebook_runner
  - OFF cannot use notebook_runner

Acceptance:
- Memory ON lane uses approved notebooks when relevant.
- Memory OFF lane cannot call notebook memory tools.

## Phase 4: Streaming

- Implement SSE event pipeline for lane turns.
- Emit structured ReAct and tool events.
- Wire UI to consume per-lane streams.

Acceptance:
- User sees live progress for both lanes.

## Phase 5: Streamlit Dual-Lane UI

- Build side-by-side chat panels.
- Add mode switch and dual-send action.
- Show:
  - response
  - tool trace
  - notebook usage indicator
  - provenance metadata

Acceptance:
- Same question can be sent to both lanes in one click.
- OFF and ON outcomes are visibly comparable.

## Phase 6: Validation and Demo Hardening

- Add test cases:
  - OFF mode notebook tool denial
  - ON mode notebook tool usage
  - dual-lane same-question run
  - streaming event integrity
  - SQL guardrail enforcement
- Add deterministic settings for ON mode convergence demos.

Acceptance:
- Stable demo run with expected OFF divergence and ON convergence behavior.

## Documentation Deliverables

- Keep docs aligned while implementing:
  - `README.md`
  - `SETUP_CHECKLIST.md`
  - `SETUP_STATUS.md`
  - `docs/requirements.md`
  - `docs/technical.md`
  - `docs/implementation_plan.md`

## Out of Scope for First V2 Cut

- Skyfire/autonomous data purchase integration.
- Broad role-based auth model.
- Full production observability stack.
