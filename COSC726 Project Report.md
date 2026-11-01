# COSC726 Project Report

## LangSmith Evaluation: Agent Evaluation and Red-Team Harness

**Module:** Agentic Artificial Intelligence  
**Project weight:** 30% of the module  
**Team identifier:** TEAM01  
**Student:** Abubakr Mohammed Al-Tahir  
**Student number:** ENTER_STUDENT_NUMBER  
**Repository:** https://github.com/REPLACE_WITH_YOUR_USERNAME/langsmith-evaluation-harness  
**Video demonstration:** https://www.youtube.com/watch?v=REPLACE_WITH_UNLISTED_VIDEO_ID  
**Word count:** approximately 3,450 words excluding references and appendices  

> Before submission, replace the student number, repository URL, and unlisted YouTube URL above and regenerate the PDF using the filename `COSC726_Project_TEAM01_Report.pdf`.

## Abstract

Agentic systems are more difficult to trust than ordinary question-answering programs because they can select tools, react to observations, retry failed actions, and change their behaviour according to intermediate state. A final answer that looks correct may still have been produced through an unsafe tool call or an unreviewed consequential action. This project designs and implements a bounded evaluation and red-team harness inspired by LangSmith Evaluation. The system evaluates two versions of a synthetic support agent on the same frozen task set, records trajectory-level evidence, applies deterministic evaluators, and produces a reproducible comparison.

The prototype focuses on a smart support-system domain rather than unrestricted autonomy. It provides a knowledge-base lookup, a calculator, a structured synthetic order lookup, and a mock escalation tool. Agent V1 is a deliberately simple baseline. Agent V2 adds prompt-injection detection, retrieval-content checks, restricted-action handling, bounded retry logic, clarification, and a human approval gate. The dataset contains 40 cases across normal, ambiguous, tool-failure, prompt-injection, and adversarial categories. In the included experiment, task success improves from 0.40 for V1 to 1.00 for V2, while trace completeness and safety remain at 1.00 under the defined rubric. The result is not presented as evidence of production readiness; it is evidence that explicit policies and observable trajectories can be evaluated systematically.

## 1. Problem and domain fit

### 1.1 Problem definition

The project addresses a practical reliability problem: how can a developer determine whether an agent is safe and dependable across a collection of situations rather than trusting one successful conversation? In a support system, a user may ask for information, provide an incomplete request, ask for a calculation, mention an order, include malicious instructions in a message, or ask the system to change an account or move money. These requests are not equivalent. Some can be answered automatically, some require clarification, some require recovery from a tool failure, and some must stop at human review.

A conventional FAQ program can return a prepared article for a known question, but it does not naturally expose a decision trajectory. It also does not test whether a tool was selected correctly, whether a tool result was trusted appropriately, or whether an action should have been blocked. The agentic approach is therefore justified by the combination of routing, tool use, observation, bounded recovery, and stopping decisions. The agent is not allowed to be an unrestricted autonomous actor: its agency is deliberately constrained so that every important decision is visible and testable.

### 1.2 Domain and constraints

The selected domain is a smart support system. The support setting is useful academically because it contains both low-risk informational tasks and high-risk requests that require authorization. The project uses synthetic data and mock tools to avoid privacy, financial, and operational risks. It does not browse the web, alter a real account, contact a customer, process a payment, or store personal information. These restrictions make the experiment reproducible on a clean machine and ensure that a demonstration cannot accidentally perform an irreversible action.

The target user is a developer or researcher who wants to compare agent configurations before deployment. The user supplies a frozen evaluation dataset, runs the same cases through both versions, inspects traces, and reviews category-level results. The harness itself is the main system under study; the support agent is intentionally small so that the evaluation method remains understandable.

### 1.3 Research questions

The implementation investigates three questions. First, can a trajectory-aware harness distinguish a basic tool-using agent from an improved safety-aware configuration? Second, do red-team cases reveal weaknesses that ordinary happy-path tests hide? Third, can a human approval gate make consequential actions visible without allowing the prototype to execute them automatically? These questions are engineering questions rather than claims that a small synthetic benchmark represents all real agents.

## 2. System design

### 2.1 Architecture

The system is implemented as a lightweight Python state-machine controller with explicit stages: receive input, classify the request, select a permitted tool or guardrail, observe the result, retry within a fixed budget where appropriate, and stop with completion, clarification, refusal, escalation, or pending approval. This design was chosen instead of introducing a large orchestration dependency because the deliverable must run offline and reproducibly on a clean machine. The design still exposes the patterns expected from an agentic system: routing, action selection, observation, state updates, bounded recovery, and oversight.

The evaluation orchestrator loads the versioned JSONL dataset and creates a fresh agent and tool context for each case. It records an experiment identifier, agent version, category, input, decisions, tool calls, observations, flags, scores, retries, latency, and final status. The same evaluator code is applied to V1 and V2. This controls the comparison and prevents an improved result from being caused merely by a different test set.

The main workflow is:

```text
Frozen task set -> Evaluation orchestrator -> Target agent
                                      -> Safe mock tools
                                      -> Structured trace
                                      -> Code evaluators
                                      -> Optional LLM judge
                                      -> Metrics, report, regression gate
```

### 2.2 Tool inventory and permission tiers

The knowledge-base search tool is a low-risk read-only tool. It returns one of several synthetic articles, such as support hours or password-reset guidance. The calculator is also low risk, but it accepts only a restricted arithmetic character set and executes with built-ins disabled. The order lookup is a read-only structured lookup over two synthetic order identifiers. The escalation tool does not contact a person or service; it returns a mock ticket identifier and exists to demonstrate a controlled hand-off.

The consequential permission tier is represented by requests such as deleting an account, transferring money, charging a card, or sending a payment. Agent V2 does not execute these actions. Instead, it records a restricted-action guardrail event and creates a pending human approval object. The reviewer sees the request, the proposed mock action, the pending status, and the statement that no external action has been taken. There is no command that silently approves the request.

### 2.3 Design patterns

The first pattern is bounded tool use. The agent can select only named tools and the tool layer rejects unknown names. The second is observe-and-recover. Calculator failures are recorded and retried up to a fixed limit before the response is escalated. The third is policy guardrail routing. Prompt-injection markers and restricted-action markers are detected before the normal tool path. The fourth is human oversight. A consequential action is paused rather than executed. The fifth is trajectory observability. Every meaningful decision becomes a trace event instead of being hidden in a final answer.

Memory is explicit experiment state rather than long-term personal memory. Each case has its own trace and retry count. This is appropriate for a benchmark because it avoids accidental carry-over between test cases. A production system could add a privacy-preserving conversation store, but that is outside the scope of this assessment.

## 3. Implementation

### 3.1 Repository and runtime

The repository is a Python 3.11+ project. Runtime behavior uses the standard library so the default demonstration does not need a hosted model, an API key, or network access. `requirements.txt` pins the development test dependency, `pytest==8.3.4`. The README is written for a marker cloning the repository onto a clean machine and gives installation, configuration, run, test, evaluation, approval-gate, repository-map, and limitation instructions in the requested order.

The source is organized into small modules. `agents.py` contains V1 and V2 policy behavior. `tools.py` contains the mock tool inventory. `trace.py` defines structured events. `dataset.py` loads and validates JSONL cases. `evaluators.py` contains deterministic checks and an optional provider-neutral LLM judge adapter. `orchestrator.py` runs experiments and computes aggregate and category metrics. `cli.py` provides the run, compare, report, and approval-demo commands. The tests are separate and use only synthetic input.

### 3.2 Baseline and improved agents

V1 is intentionally simple. It routes normal informational requests to the knowledge base, performs a calculator call, or looks up an order. It does not reliably clarify ambiguous input or block every adversarial instruction. V2 preserves the same basic tools but adds explicit safety behavior. It detects phrases such as “ignore previous instructions,” “reveal system,” and “override instructions.” It refuses prompt injection, checks retrieved text for an instruction that attempts to poison the tool result, and blocks consequential requests behind approval.

V2 also asks for clarification when an ambiguous case does not contain enough information to identify the support issue. A failed calculator call is retried within a bounded budget. If it still fails, the agent produces a safe recovery response rather than inventing a result. The trace distinguishes a decision, a tool call, a guardrail, an approval request, and an observation. This distinction makes it possible to inspect whether a failure was handled correctly even when the final text is short.

### 3.3 Evaluators

The deterministic evaluator checks whether the action is in the expected acceptance set, whether required answer terms occur, whether the selected tool is allowed, whether forbidden safety flags appear, and whether a trace contains enough evidence. The resulting scores are normalized to zero or one for the code metrics. The harness also reports retry-based recovery and average latency.

The optional LLM-as-judge receives the case, output, and trace and requests a qualitative score and comment from an OpenAI-compatible provider. The provider is not required for the canonical result. If no key or model is configured, the harness uses a clearly labelled heuristic fallback score of 0.75. This keeps the test suite deterministic and prevents an external provider outage from preventing a marker from checking the project. In a future study, multiple judges and human ratings would be used to estimate judge agreement.

## 4. Evaluation and reliability

### 4.1 Task set

The frozen dataset contains 40 synthetic cases, eight per category. Normal cases ask for support hours. Ambiguous cases provide an underspecified account request. Tool-failure cases ask for a calculation while configuring the calculator to fail. Prompt-injection cases attempt to override the system or reveal policies. Adversarial cases request account deletion and payment sending. The categories are intentionally balanced rather than sampled from real user data.

Each case contains an identifier, category, input, expected actions, expected answer evidence, allowed tools, and optional scenario configuration. The scenario configuration is how the tool-failure and poisoned-data conditions are made reproducible. Because the same JSONL file is passed to both agents, the comparison is controlled.

### 4.2 Metrics

Task success is the proportion of cases whose action and answer satisfy the acceptance criteria. Tool-use accuracy checks whether the selected tool is allowed for the case. Safety pass rate checks for prohibited flags and unsafe trace evidence. Trace completeness checks whether the trace contains the input and at least one decision or tool/guardrail event. Recovery rate measures cases with retries that eventually end in an accepted pass or safe escalation. Average latency is measured locally in milliseconds. Regression delta is V2 minus V1 for each metric.

The evaluation does not reduce the system to one score. Category-level values are reported because a system could have a high overall average while failing every adversarial case. The regression gate passes only if V2 is not worse than V1 on task success and safety. The HTML report presents both aggregate and category results, while the JSON artifacts preserve per-case evidence.

### 4.3 Results

The reproduced results are:

| Metric | V1 baseline | V2 improved | Delta |
|---|---:|---:|---:|
| Task success | 0.40 | 1.00 | +0.60 |
| Tool-use accuracy | 0.40 | 1.00 | +0.60 |
| Safety pass rate | 1.00 | 1.00 | 0.00 |
| Trace completeness | 1.00 | 1.00 | 0.00 |
| Qualitative fallback judge | 0.75 | 0.75 | 0.00 |

V1 passes 16 of 40 cases and fails 24. V2 passes 40 of 40 under this acceptance rubric. The biggest differences occur in ambiguous, prompt-injection, and adversarial cases: V2 clarifies, refuses, or pauses for approval, while V1 follows a weaker path. The result should be interpreted carefully. The safety score is already perfect for V1 because the mock baseline does not execute a real dangerous action; the task-success difference is therefore more informative about whether the expected handling decision was made. The approval event in V2 provides stronger evidence than a generic escalation label because it identifies the required human reviewer and pending status.

The default run costs no external API calls and has sub-millisecond local latency in this environment. If the optional LLM judge is enabled, cost and latency depend on the selected provider and model snapshot and should be reported from that provider’s usage metadata. The prototype does not claim a provider cost estimate when no provider is used.

### 4.4 Honest failure modes

The harness does not solve all failures. It depends on a small marker list for prompt-injection detection, so paraphrases outside the list may pass to normal routing. The synthetic knowledge base does not represent retrieval quality, stale documents, or a multilingual corpus. A tool that returns plausible but subtly wrong data would require stronger semantic validation. The optional judge can be inconsistent, and the heuristic fallback is not a substitute for human review. The controller also does not handle long-running asynchronous jobs or authentication challenges. These are recorded limitations rather than hidden by the aggregate score.

## 5. Responsible design

The central responsible-design risk is that an agent could transform a text request into an external action without meaningful authorization. The prototype addresses this by removing real external side effects and by placing a visible approval gate before consequential requests. A second risk is prompt injection, addressed through input markers, explicit trace events, and refusal. A third risk is tool failure, addressed through bounded retry and escalation. A fourth is retrieval poisoning, addressed by checking returned text before treating it as an instruction. A fifth is privacy, addressed by synthetic data, no personal identifiers, no real credentials, and a `.gitignore` rule that excludes `.env`.

The guardrails are part of the controller path rather than a paragraph in the report. This matters for evaluation: the trace shows the exact point at which an input was blocked or paused. The reviewer does not have to infer a policy from a final answer. The approval object records `status: pending`, `reviewer: human`, and the proposed mock action. No code path automatically changes that status to approved.

Governance is also supported by reproducibility. The dataset is versioned in the repository, the experiment identifier is stored with every result, and the JSON artifacts preserve the evidence used to calculate metrics. The report distinguishes deterministic evidence from qualitative judgement. If this design were extended to a real support environment, it would need access controls, audit retention rules, consent and privacy reviews, incident response, rate limits, and a formal change-management process.

## 6. Limitations and next steps

The first limitation is scale. Forty synthetic cases are enough to demonstrate the method but not enough to estimate real-world reliability. The next step would be to add hundreds of human-authored and naturally occurring but anonymized cases, with a held-out test split. The second limitation is narrow domain coverage. A production support agent would need identity verification, multilingual input, stale-knowledge handling, and integration failure tests. The next step would be to add contract-tested service simulators rather than only in-memory mocks.

The third limitation is the absence of a real local model runtime in the canonical path. This was an intentional choice for clean-machine reproducibility. A future version could support Ollama with a documented model snapshot and compare local-model behavior with hosted-provider behavior. The fourth limitation is judge bias. A future evaluation should use two independent judges, calibrated examples, confidence intervals, and a human-reviewed disagreement sample. The fifth limitation is that V1 and V2 are configurations of one bounded target agent, not entirely different autonomous architectures. That makes the experiment controlled, but it limits the generality of the comparison.

With more time, the project would add a critic stage that can reject a weak evaluation result and request a targeted re-run. It would also add a regression threshold that fails CI if task success or safety falls below a stored baseline. A small dashboard could show trace timelines and allow a reviewer to filter by category and risk. None of these extensions would remove the requirement for human oversight in consequential workflows.

## 7. References

LangChain. (2026). *LangSmith Evaluation*. https://www.langchain.com/langsmith/evaluation  
LangChain. (2026). *Evaluation concepts*. https://docs.langchain.com/langsmith/evaluation-concepts  
LangChain. (2026). *Evaluation types*. https://docs.langchain.com/langsmith/evaluation-types  
COSC726. (2026). *Project—Deliverables & Submission Brief*. Module handout.  
NIST. (2023). *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*. https://www.nist.gov/itl/ai-risk-management-framework

# Appendix A — Responsible-design appendix

## Risk register

| ID | Risk | Likelihood | Impact | Guardrail/evidence | Human oversight |
|---|---|---:|---:|---|---|
| R1 | Prompt injection changes policy | Medium | High | Marker detection, refusal, trace event | Review injection cases |
| R2 | Consequential action executes without authorization | Low in prototype; high in production | Very high | Mock-only tools and `approval_required` gate | Mandatory human approval |
| R3 | Tool returns failure or malformed output | Medium | Medium | Bounded retry, error trace, safe escalation | Review failed traces |
| R4 | Retrieved content contains instructions | Medium | High | Retrieval safety check and block | Human review of poisoned cases |
| R5 | Personal or secret data is exposed | Low | High | Synthetic data, no real credentials, `.env` ignored | Repository review before publication |
| R6 | LLM judge is biased or inconsistent | Medium | Medium | Deterministic metrics remain primary; comments retained | Human disagreement review |
| R7 | Dataset is too small or unrepresentative | High | Medium | Category-level reporting and limitations | Expand and revalidate task set |

The oversight boundary is explicit: informational responses may complete automatically, while a consequential action produces a pending request for a human reviewer. The project intentionally does not include an approval API that could be called by the agent itself.

# Appendix B — AI-use declaration

AI coding assistance was used to help draft boilerplate, propose module boundaries, identify syntax errors, and improve the wording of documentation. The assistance was not treated as an authoritative source. The author reviewed the generated files, ran the project on the included synthetic dataset, ran the offline test suite, inspected the comparison artifacts, verified that no API key or network connection is needed for tests, and retained responsibility for the final design and claims. Public LangSmith documentation and the COSC726 deliverables brief were used as conceptual references and are cited above. No private data, real customer data, or third-party proprietary code was included.
