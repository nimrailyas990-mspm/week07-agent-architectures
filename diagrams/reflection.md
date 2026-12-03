# Reflection and Evaluator–Optimizer

```mermaid
flowchart LR
    G[Generate draft] --> V{Review / Evaluate}
    V -->|problems found| O[Revise / Optimize]
    O --> V
    V -->|meets criteria or limit reached| F[Final output]
```

- **Reflection** asks: *"Can I improve my answer?"* The draft is reviewed against the academic record, so completed courses and courses with missing prerequisites are removed.
- **Evaluator–Optimizer** asks: *"Does this answer meet the specified criteria, and what must change?"* It uses explicit criteria (eligibility, completion status, credit-hour limit, availability, program relevance) and a maximum of 3 iterations.
