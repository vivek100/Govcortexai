# GovCortexAI V2 Setup Checklist (Plan Stage)

This checklist tracks prerequisites and planning readiness for V2.
It does not indicate V2 code implementation status yet.

## Environment Prerequisites

- [ ] Python 3.11+ installed
- [ ] Virtual environment created
- [ ] Virtual environment activated (`venv\\Scripts\\activate` on Windows)
- [ ] `.env` file present with Snowflake credentials
- [ ] `.env` contains `OPENAI_API_KEY` if fallback model path is used
- [ ] `.env` contains `COMPOSIO_API_KEY` if Composio tool path is used

## Snowflake Prerequisites

- [ ] Snowflake account active
- [ ] Target warehouse available
- [ ] Existing demo tables available (`orders`, `customers`, `bi_cells`, `bi_reports`)
- [ ] Permissions validated for schema discovery and query execution

## V2 Documentation Readiness

- [x] `README.md` updated for dual-lane memory ON/OFF concept
- [x] `docs/requirements.md` finalized for product behavior
- [x] `docs/technical.md` finalized for architecture and interfaces
- [x] `docs/implementation_plan.md` finalized with phased build plan
- [x] `SETUP_STATUS.md` updated with accurate V2 progress

## V2 Design Decisions (Locked)

- [x] CrewAI ReAct multi-turn runtime
- [x] Same agent in both lanes
- [x] Memory OFF mode disables notebook memory tools
- [x] Memory ON mode enables approved notebook workflow usage
- [x] SQL plus Python tool execution supported
- [x] Analytics guardrails (preview limits, anti-dump behavior)
- [x] Side-by-side chats as primary demo mode

## Pre-Implementation Acceptance

- [x] API contracts documented for lane chat and stream events
- [x] Notebook template contract documented (input cell and execution order)
- [x] Tool access policy documented per mode
- [ ] Error handling and fallback behavior documented
- [x] Demo script documented for OFF divergence and ON convergence

## Start Implementation When

Start coding V2 only after all unchecked items in:
- `V2 Documentation Readiness`
- `Pre-Implementation Acceptance`

are completed.
