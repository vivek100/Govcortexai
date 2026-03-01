# GovCortexAI V2 Status

## Current Phase

Documentation-first rework planning.

## What Is Completed

- V2 direction aligned to product intent:
  - ReAct multi-turn agent with CrewAI
  - Two-lane side-by-side chat comparison
  - Mode switch for notebook memory ON/OFF
  - SQL + Python tool support
  - Notebook execution as governed memory
- `README.md` rewritten to match V2 concept.
- `SETUP_CHECKLIST.md` rewritten for plan-stage tracking.

## What Is Not Completed

- No Snowflake-backed execution in V2 tools yet (current tool outputs are demo previews).
- No persistent database-backed session store yet (in-memory only).
- No production notebook execution engine yet (template execution is currently stubbed).
- No comprehensive mode-policy integration tests yet.
- No full approval workflow wiring in V2 yet.

## Key Product Intent for V2

- Memory OFF:
  - Same question to same agent in two lanes.
  - Lanes may produce different styles or reasoning paths.
- Memory ON:
  - Agent can execute approved notebook workflows.
  - Lanes should converge on canonical answer.

## Known Risks to Address in Implementation

- Agent variability in OFF mode must be useful, not random noise.
- ON mode must be deterministic enough for demo reliability.
- Guardrails must prevent accidental large/raw data dumps.
- Streaming events must remain responsive across both lanes.

## Immediate Next Engineering

- Replace demo tool stubs with Snowflake-backed schema/query execution.
- Implement notebook template storage and real cell execution pipeline.
- Add integration tests for OFF divergence and ON convergence behavior.
- Add approval gating for generated notebook memory artifacts.
