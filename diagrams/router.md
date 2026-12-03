# Router

```mermaid
flowchart LR
    Q[Student request] --> R{Router}
    R -->|admission| A[Admission handler]
    R -->|course_registration| G[Registration handler]
    R -->|fee| F[Fee handler]
    R -->|academic| C[Academic handler]
    R -->|unknown intent / low confidence| X[Ask for clarification]
```

The LLM router returns `{"intent", "confidence"}`. The application checks that the intent is allowed, the handler exists, and the confidence is at least 0.7. Anything else goes to clarification. If the LLM is unavailable, rule-based routing is used.
