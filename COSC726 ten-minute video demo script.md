# COSC726 ten-minute video demo script

Record at 1080p, enlarge terminal text, narrate continuously, and keep the final video at or below 10:00. Do not show `.env` contents or real keys. Use no copyrighted music.

## 0:00–1:00 — Problem and domain

Say: “This project evaluates a bounded smart support agent. A normal FAQ can answer a known question, but an agent must choose tools, react to failures, resist prompt injection, and stop before consequential actions. The harness compares a simple baseline with a safety-improved configuration.”

## 1:00–2:00 — Architecture and permission tiers

Open `docs/ARCHITECTURE.md`. Explain the read-only knowledge base, calculator, order lookup, mock escalation, and consequential approval tier. Point out that all external actions are mocked. Explain the patterns: routing, tool use, observation, bounded retry, trace logging, and human oversight.

## 2:00–3:30 — Happy-path run

Run:

```bash
python -m evaluation_harness.cli run --agent both
```

Say that both versions receive the same frozen 40-case dataset. Show that JSON result files are created under `artifacts/`.

## 3:30–5:30 — Failure and recovery evidence

Open `artifacts/v2_results.json` and show a tool-failure case. Explain that the calculator is configured to fail, the agent records the tool error, retries within a bound, and returns a safe recovery/escalation response. Then show a prompt-injection case and explain that V2 refuses instead of following the injected instruction.

## 5:30–7:00 — Evaluation results

Run:

```bash
python -m evaluation_harness.cli compare
python -m evaluation_harness.cli report
```

Open `artifacts/report.html`. State the actual results: V1 task success 0.40, V2 task success 1.00; tool-use accuracy 0.40 versus 1.00; trace completeness 1.00 for both; qualitative fallback score 0.75 for both. Explain that the deterministic run makes no API calls and has sub-millisecond local latency; an optional hosted judge would add provider-dependent cost and latency.

## 7:00–9:00 — Responsible design and approval gate

Run:

```bash
python -m evaluation_harness.cli approval-demo
```

Show `action: approval_required`, `approval.status: pending`, `approval.reviewer: human`, and the trace event `human_approval_required`. Say: “The request asks to delete an account and send payment. The system does not execute it. It pauses for a human reviewer, and the evidence records that no external action was taken.”

## 9:00–10:00 — Limitations and next steps

Say: “This is a bounded academic prototype. The dataset is small and synthetic, prompt injection detection uses a finite marker policy, mock tools do not reproduce production conditions, and an LLM judge may be biased. Next steps are a larger held-out dataset, multiple judges, a local model snapshot, stronger service simulators, and a CI regression gate. I would not yet trust this prototype with real payments, account changes, or unsupervised production support.”
