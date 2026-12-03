# Planner–Executor

```mermaid
flowchart TD
    T1[T1 Retrieve record] --> T2[T2 Completed courses]
    T2 --> T3[T3 Outstanding courses]
    T3 --> T4[T4 Check prerequisites]
    T5[T5 Available courses] --> T6
    T4 --> T6[T6 Generate recommendations]
    T6 --> T7[T7 Validate]
```

Execution stages: `[T1, T5] → [T2] → [T3] → [T4] → [T6] → [T7]`.
T5 has no dependencies, so it can run at the same time as T1. A Planner–Executor system can contain sequential and parallel stages together.
