# Technical Design (V2)

## Scope

This is a planned technical design for V2. It documents target architecture and contracts before implementation.

## High-Level Architecture

- Frontend: Streamlit V2 dual-lane chat UI.
- Backend: FastAPI V2.
- Agent runtime: CrewAI ReAct orchestration.
- Data platform: Snowflake.
- Notebook memory: approved executable notebook templates (SQL + Python cells).

## Runtime Model

### Lane Concept

- A chat session has two lanes: `left` and `right`.
- Each lane has:
  - mode (`governed_memory_on` or `governed_memory_off`)
  - independent turn history
  - independent tool trace

### ReAct Loop (Per Turn)

1. Parse user question + lane context.
2. Decide next tool action.
3. Execute tool.
4. Observe tool output.
5. Repeat until answer is ready.
6. Emit final response with provenance.

## Tool Contracts

### `schema_explorer`

- Purpose: discover DB structure without scanning full data.
- Allowed operations:
  - table listing
  - column discovery
  - lightweight metadata queries

### `sql_runner`

- Purpose: execute guarded analytics SQL.
- Safety policy:
  - preview row limits
  - anti-dump restrictions
  - reject unsafe patterns

### `python_runner`

- Purpose: post-query analytics transformations.
- Input: limited query preview datasets.
- Output: summarized computed results.

### `notebook_runner`

- Purpose: execute approved notebook templates.
- Availability:
  - enabled only in `governed_memory_on`
  - disabled in `governed_memory_off`
- Execution pattern:
  - bind input cell values
  - execute dependent SQL/Python cells in order
  - return preview outputs + provenance

## Mode Policy

### `governed_memory_off`

- Notebook tools inaccessible.
- Agent derives answer from live exploration tools.
- Lane-to-lane divergence is acceptable.

### `governed_memory_on`

- Notebook tools enabled.
- Agent should prioritize approved notebook workflows when relevant.
- Lane outputs should converge to canonical formula/application.

## Streaming Protocol

### Transport

- Server-Sent Events (SSE), one stream per lane-run.

### Event Types

- `turn_started`
- `intent_ready`
- `tool_selected`
- `tool_result`
- `notebook_step_result`
- `intermediate_summary`
- `turn_completed`
- `turn_failed`

### Event Payload Fields

- `session_id`
- `lane_id`
- `mode`
- `event_type`
- `message`
- `data`
- `timestamp`

## Planned V2 API

- `POST /api/v2/chat/turn`
  - Submit one user turn for one lane.
- `POST /api/v2/chat/turns/dual`
  - Submit same user prompt to both lanes.
- `GET /api/v2/chat/stream/{session_id}/{lane_id}`
  - SSE stream for lane events.
- `GET /api/v2/chat/session/{session_id}`
  - Fetch session and lane history.

## Planned Data Entities

- `chat_sessions`
- `chat_messages`
- `notebook_templates`
- `notebook_cells`
- `notebook_template_versions`
- `execution_traces`

## Observability

- Log all tool invocations with:
  - tool name
  - sanitized input summary
  - execution duration
  - success/failure status
- Persist final provenance:
  - SQL used
  - notebook template/version (if used)
  - Python transformations applied
