# Week 07 — Agent Architecture Patterns

**Agentic AI Systems Engineering (FA26)**

The teacher's problem statement:

> *"I am an MSCS student. Analyze my academic progress, identify outstanding courses, recommend suitable courses for the next semester, and check whether the recommendations satisfy program requirements."*
> The system must not invent academic information or make unauthorized registration changes.

Each architecture pattern is implemented with **ordinary Python** (framework-light) on a shared mock university environment, so the architecture stays visible and testable. The router and planner can optionally use a local LLM (Ollama), and their output is always validated.

| Pattern | File | Main responsibility | Scenario |
|---|---|---|---|
| Sequential | `agents/sequential/agent.py` | dependent tasks in order | identify student → program → transcript → outstanding → recommend → validate |
| Parallel | `agents/parallel/agent.py` | independent tasks concurrently | completed courses, credit hours, failed/withdrawn at the same time |
| Routing | `agents/router/agent.py` | choose the processing path | helpdesk: admission / registration / fee / academic |
| Planner–Executor | `agents/planner_executor/` | break down and execute a complex goal | plan T1–T7 with dependencies; T5 runs independently |
| Reflection | `agents/reflection/agent.py` | review and revise own output | removes completed / ineligible courses from the draft |
| Evaluator–Optimizer | `agents/evaluator/evaluator.py` | evaluate against criteria, revise | eligibility, completion, credit limit, availability, relevance |
| Human-in-the-loop | `agents/human_in_the_loop/agent.py` | human approval for consequential actions | registration change needs approval; a changed request needs re-approval |

Shared code: `common/tools.py` (mock student, program and course data plus deterministic tools), `common/state.py` (workflow state), `common/llm.py` (optional Ollama client). Diagrams are in `diagrams/`.

Student `STU-101` (MSCS) has passed CS502 and CS504, failed CS501 and withdrew from CS603. Every pattern arrives at the same valid recommendation: **CS501 Advanced Algorithms + CS503 Software Architecture**.

## Setup and run

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
$env:PYTHONPATH="src"               # Linux/macOS: export PYTHONPATH=src
python src/main.py                  # all patterns, no LLM needed
python src/main.py --llm            # also LLM routing and LLM planning (needs Ollama + llama3.2)
pytest -q
```

## Comparing the patterns

| Pattern | Advantages | Limitations |
|---|---|---|
| Sequential | easy to understand, debug and validate | one slow or failed step blocks the rest |
| Parallel | faster for independent tasks (Tp = max vs Ts = sum) | only for tasks with no dependencies; coordination overhead |
| Rule routing | predictable, testable | misses intent when keywords mislead (see the "admission … select my courses" example) |
| LLM routing | understands varied wording | must validate intent, handler and confidence; falls back to rules |
| Planner–Executor | handles multi-step goals; mixes sequential and parallel stages | plans must be validated (allowed tools, dependencies, no cycles) |
| Reflection | catches obvious mistakes in a draft | does not guarantee correctness; combine with objective checks |
| Evaluator–Optimizer | explicit, measurable criteria; bounded iterations | only as good as its criteria |
| Human-in-the-loop | control over consequential actions with an audit trail | slower; use only where policy requires it |
