# Architecture

```mermaid
flowchart LR
  D[Versioned synthetic dataset] --> O[Evaluation orchestrator]
  O --> A1[Target Agent V1]
  O --> A2[Target Agent V2]
  A1 --> T[Mock tools]
  A2 --> T
  A1 --> X[Structured trace]
  A2 --> X
  X --> C[Code evaluators]
  X --> J[LLM-as-judge / heuristic fallback]
  C --> R[Metrics and regression gate]
  J --> R
  R --> H[HTML JSON report]
```

Each test case is isolated. The agent sees only the case input and controlled mock tools.
The orchestrator stores the final output, every decision, tool call, observation, retry,
safety flag, evaluator score, and final status.
