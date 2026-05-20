# Section 12 Decision Matrix (Updated 2026-05-14)

Source documents:
- `/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/codes_phased_plan_customer_assist_mvp0plus_p1.md`
- `/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Project_Status_Audit_20260513.md`
- `/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Thread_Handoff_20260514_P1_Closeout.md`

Audit note:
- Stakeholder confirmations for blocking items `7`, `8`, `10`, `11`, `12`, `13` were provided in-thread on `2026-05-14`.
- This matrix records those decisions as governance-confirmed inputs for next-phase planning.

## 1) Decision Status (Items 1-19)

Legend:
- Status: `Confirmed` / `Unresolved`
- Owner Name: real stakeholder name if present in repo evidence; otherwise `TBD (not documented)`
- Decision Date: stakeholder confirmation date if present; otherwise `TBD`

| ID | Topic | Current Outcome | Status | Owner Name | Decision Date | Evidence Note |
|---|---|---|---|---|---|---|
| 1 | Business scope | First MVP business domain not yet formally signed off | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 2 | Business scope | Initial scope boundary not yet formally signed off | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 3 | Business scope | Intent count target (30/50/100) not selected | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 4 | Intent data | Real de-identified utterance provision not confirmed | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 5 | Intent data | Per-intent example quota commitment not confirmed | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 6 | Knowledge mapping | FAQ/SOP ID mapping not confirmed | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 7 | Runtime policy | P0 does not need to be fully offline | Confirmed | Stakeholder (thread) | 2026-05-14 | Confirmed in-thread: offline-only is not required |
| 8 | Runtime policy | OpenRouter free LLM/embedding/reranker is allowed; architecture must support later switch to GCP embedding/reranker services | Confirmed | Stakeholder (thread) | 2026-05-14 | Confirmed in-thread with migration requirement |
| 9 | Runtime policy | Mac-local priority not formally confirmed | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 10 | Deployment target | For now, local runtime is the only required target; defer GCP/internal deployment decision | Confirmed | Stakeholder (thread) | 2026-05-14 | Confirmed in-thread: prioritize high-quality local run |
| 11 | Acceptance | `Top-1 Accuracy >= 70%` is accepted | Confirmed | Stakeholder (thread) | 2026-05-14 | Confirmed in-thread |
| 12 | Acceptance | `Top-3 Hit Rate >= 85%` is accepted | Confirmed | Stakeholder (thread) | 2026-05-14 | Confirmed in-thread |
| 13 | Acceptance | Human review is deferred for now; revisit after integrating real LLM/embedding/reranker services | Confirmed | Stakeholder (thread) | 2026-05-14 | Confirmed in-thread |
| 14 | Frontend | Demo-only frontend usage policy not confirmed | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 15 | Frontend/governance | Business direct intent-edit permission model not confirmed | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 16 | Frontend roadmap | Business-friendly editor is in `P1-C` completed scope | Confirmed | TBD (not documented) | 2026-05-13 | Confirmed by audit: P1-C complete |
| 17 | Feedback loop | Record-only feedback policy not formally signed off | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 18 | Feedback loop | Feedback export reporting requirement not confirmed | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |
| 19 | Feedback loop | Intent-level feedback aggregation requirement not confirmed | Unresolved | TBD (not documented) | TBD | No signed decision in current artifacts |

## 2) Exact Outcome for Blocking Set (7, 8, 10, 11, 12, 13)

- `7`: Confirmed. Pilot is not required to remain fully offline.
- `8`: Confirmed. OpenRouter free LLM/embedding/reranker may be used, and implementation should keep a clean switch path to GCP embedding/reranker later.
- `10`: Confirmed. Current scope requires strong local runtime only; deployment-target decision is intentionally deferred.
- `11`: Confirmed. `Top-1 Accuracy >= 70%` is accepted.
- `12`: Confirmed. `Top-3 Hit Rate >= 85%` is accepted.
- `13`: Confirmed. Human review is deferred until after real LLM/embedding/reranker integration.

## 3) P2 Planning Gate Decision

Gate status:
- `Triggered`

Reasons:
1. All six blocking decisions (`7`, `8`, `10`, `11`, `12`, `13`) are now confirmed.
2. Runtime and acceptance baselines required for P2 planning are explicitly set.
3. Scope guardrail remains intact: prioritize local runtime first and defer broader deployment decisions.

## 4) Remaining Blockers and Next Governance Agenda

Remaining blockers:
- Primary blockers: `None` (blocking set closed)
- Secondary unresolved items for governance completeness: `1`, `2`, `3`, `4`, `5`, `6`, `9`, `14`, `15`, `17`, `18`, `19`

Recommended next governance meeting (target date: `2026-05-21`):
1. Freeze technical implementation assumptions from confirmed decisions (`7`, `8`, `10`, `11`, `12`, `13`) into a P2 execution plan.
2. Define OpenRouter token onboarding and provider abstraction for future GCP service switch.
3. Freeze eval dataset and reporting format aligned to accepted thresholds (`11`, `12`).
4. Define deferred-review activation criteria for item `13` (when to start human review after real-model integration).
5. Continue closing non-blocking governance items and replace remaining `TBD` owners with real names.
