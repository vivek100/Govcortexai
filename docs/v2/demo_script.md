# V2 Demo Script (Planned)

## Goal

Show why governed notebook memory improves consistency for analytics answers.

## Setup

- Open dual-lane chat UI.
- Keep same agent in both lanes.
- Use one shared question input.

## Step 1: Memory OFF

1. Set both lanes to `governed_memory_off`.
2. Ask: `Show monthly net revenue by region for last quarter`.
3. Show both lanes:
   - each explores schema and runs guarded queries
   - answers may differ in style/path

## Step 2: Memory ON

1. Set both lanes to `governed_memory_on`.
2. Ask the same question again.
3. Show both lanes:
   - notebook memory workflow is used
   - same approved formula path is applied
   - final outputs converge

## Step 3: Traceability

- Expand tool trace in each lane.
- Highlight:
  - SQL and Python steps used
  - notebook template/version used (ON mode)
  - preview-only data behavior

## Step 4: Hybrid Cell Demo (Notebook + Agent)

1. Keep mode as `governed_memory_on`.
2. Ask: `Using approved net revenue logic, show monthly net revenue by region for last quarter, then compute MoM growth per region and flag regions with >10% drop`.
3. In each lane trace, point out:
   - `notebook_runner` + notebook python cells (approved memory cells)
   - planner-generated python/sql cells (agent-built, pending approval candidates)
4. Click `Evaluate + Send` for each lane.
5. Open Memory Library page and show `Pending Approval` tab:
   - newly proposed agent-built cells are visible with `pending_approval` status
   - approved notebook cells remain in `Saved Cells` / `Notebook Memory`
6. If no planner-built cell appears for that run, evaluator auto-creates one clearly labeled simulated proposal for demo continuity.

## Key Message

Without governed memory, analytics responses can drift.
With governed executable notebook memory, responses become consistent and auditable.
