# Requirements (V2)

## Product Goal

Build a governed analytics ReAct agent that supports side-by-side comparison:
- Memory OFF mode: same agent, same question, two lanes, potentially different approaches.
- Memory ON mode: same agent uses approved notebook workflows and converges to consistent canonical outputs.

## Primary Users

- Business user asking analytics questions.
- Analyst validating calculations and traceability.
- Data reviewer approving notebook-memory workflows.

## Functional Requirements

### Chat and Session

- Multi-turn chat in each lane.
- Session context persists across turns.
- User can ask follow-up questions repeatedly.

### Dual-Lane Behavior

- UI must support two simultaneous chat lanes.
- Same prompt can be sent to both lanes at once.
- Each lane has independent execution trace and output.

### Memory Modes

- `governed_memory_off`:
  - Notebook memory tools disabled.
  - Agent answers via live schema/query/python exploration.
- `governed_memory_on`:
  - Notebook memory tools enabled.
  - Agent can execute approved notebook templates with input values.

### Notebook Memory

- Notebook memory consists of approved, versioned executable templates.
- Templates include:
  - input cell contract
  - SQL/Python execution cells
  - output cell contract
- Agent receives preview outputs from notebook execution.

### Tooling

- Agent can run SQL and Python.
- Agent can explore Snowflake schema and metadata.
- Agent can execute notebook workflows when memory mode is ON.

### Guardrails

- Prevent unrestricted data dumps.
- Enforce preview-only row limits for result inspection.
- Favor aggregate and scoped queries for analytics.
- Block unsafe or non-analytic query patterns.

### Streaming

- Live event stream for each lane:
  - intent
  - tool call
  - observation
  - intermediate summary
  - final answer

## Non-Functional Requirements

- Demo reliability over maximum feature breadth.
- Deterministic behavior in memory ON mode.
- Transparent provenance of tools, notebooks, and formulas used.
- Local run capability for demo environment.

## Success Criteria

- User asks one analytics question to both lanes.
- Memory OFF shows differing styles/paths.
- Memory ON shows converged canonical answer.
- Streamed tool trace is visible in real time.
- No raw full-table dumping during demo.
