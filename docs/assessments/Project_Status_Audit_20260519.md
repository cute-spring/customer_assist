# Project Status Audit (2026-05-19)

## Scope

- Target plan: [four_layer_directory_migration_plan_20260519.md](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/plans/four_layer_directory_migration_plan_20260519.md)
- Supporting assessments:
  - [Four_Layer_Service_Flow_Map_20260519.md](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Four_Layer_Service_Flow_Map_20260519.md)
  - [Core_vs_Supporting_Service_Reclassification_20260519.md](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Core_vs_Supporting_Service_Reclassification_20260519.md)

## Executive Verdict

The four-layer migration is **not fully complete**.

Current repo state shows:

- **Completed:** Phase 1, Phase 2, Phase 3
- **Not completed:** Phase 4, Phase 5, Phase 6

So the migration is best described as:

- `runtime_core`: substantially completed
- `runtime_infrastructure`: substantially completed
- `intent_ops_governance`: not yet migrated into target package
- `quality_feedback_loop`: not yet migrated into target package
- API directory split into `app/api/runtime` and `app/api/ops`: not yet completed

## Status Table

| Phase | Planned Outcome | Status | Evidence |
| :--- | :--- | :--- | :--- |
| Phase 1 | Extract `TurnProcessor` from `app/api/sessions.py` | Complete | [app/runtime_core/turn_processor.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_core/turn_processor.py), [app/api/sessions.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/sessions.py) |
| Phase 2 | Move runtime core services into `app/runtime_core/` with shims | Complete | [app/runtime_core](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_core), [app/services/context_builder.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/context_builder.py), [app/services/reranking_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/reranking_service.py) |
| Phase 3 | Move runtime infrastructure into `app/runtime_infrastructure/` with shims | Complete | [app/runtime_infrastructure](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure), [app/runtime_infrastructure/config/intent_index_builder.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/config/intent_index_builder.py), [app/runtime_infrastructure/providers/model_provider.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/providers/model_provider.py), [app/runtime_infrastructure/stores/sqlite_vec_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/stores/sqlite_vec_store.py) |
| Phase 4 | Move governance services into `app/intent_ops_governance/` | Not complete | No `app/intent_ops_governance/` package exists; governance code still lives under [app/services](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services) and [app/api/admin.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/admin.py) |
| Phase 5 | Move feedback/quality loop into `app/quality_feedback_loop/` | Not complete | No `app/quality_feedback_loop/` package exists; services like [app/services/feedback_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/feedback_store.py) and [app/services/confusion_matrix_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/confusion_matrix_service.py) remain in place |
| Phase 6 | Split API into `app/api/runtime/` and `app/api/ops/` | Not complete | API files are still [app/api/sessions.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/sessions.py) and [app/api/admin.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/admin.py) |

## Evidence Summary

### What is already done

Runtime core is real and independently structured:

- [app/runtime_core/turn_processor.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_core/turn_processor.py)
- [app/runtime_core/context_builder.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_core/context_builder.py)
- [app/runtime_core/recall](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_core/recall)
- [app/runtime_core/decision](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_core/decision)
- [app/runtime_core/assist](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_core/assist)

Runtime infrastructure is real and directly consumed by runtime core:

- [app/runtime_infrastructure/runtime.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/runtime.py)
- [app/runtime_infrastructure/config/intent_config_loader.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/config/intent_config_loader.py)
- [app/runtime_infrastructure/config/intent_index_builder.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/config/intent_index_builder.py)
- [app/runtime_infrastructure/providers/model_provider.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/providers/model_provider.py)
- [app/runtime_infrastructure/stores/state_manager.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/stores/state_manager.py)
- [app/runtime_infrastructure/stores/transcript_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/stores/transcript_store.py)
- [app/runtime_infrastructure/stores/sqlite_vec_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/stores/sqlite_vec_store.py)

Compatibility shim pattern is already in place for migrated runtime files:

- [app/services/intent_config_loader.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_config_loader.py)
- [app/services/intent_index_builder.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_index_builder.py)
- [app/services/model_provider.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/model_provider.py)
- [app/services/runtime.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/runtime.py)

### What is not done yet

The target governance package does not exist:

- Missing: `app/intent_ops_governance/`
- Current governance imports still point at `app.services`, for example in [app/api/admin.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/admin.py)

The target feedback-loop package does not exist:

- Missing: `app/quality_feedback_loop/`
- Feedback/analysis services remain under [app/services](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services)

The target API directory split does not exist:

- Missing: `app/api/runtime/sessions.py`
- Missing: `app/api/ops/admin.py`
- Current structure still uses [app/api/sessions.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/sessions.py) and [app/api/admin.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/admin.py)

## Remaining `app.services` Evidence

The current remaining `app.services` references are consistent with incomplete later phases rather than a fully finished migration.

Examples:

- [app/api/admin.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/admin.py) still imports governance and feedback services from `app.services.*`
- [app/runtime_infrastructure/runtime.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/runtime_infrastructure/runtime.py) still imports `FeedbackStore` from `app.services.feedback_store`
- [tests/test_p1_b_governance.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/tests/test_p1_b_governance.py) and [tests/test_p1_c_enhancements.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/tests/test_p1_c_enhancements.py) still reference old service-layer locations

These are expected if Phase 4, Phase 5, and Phase 6 have not yet been executed.

## Quality Gate Snapshot

Most recent verified runtime baseline observed during migration work:

- `python scripts/validate_intents.py` passed
- `python scripts/build_intent_index.py` passed
- `pytest -q tests/test_p0_2_pipeline.py tests/test_p2_provider_abstraction.py` passed
- `pytest -q` passed with `47 passed, 2 warnings`

This means the migration is currently **stable through Phase 3**, but stability is not the same thing as full completion of the entire plan.

## Gap Analysis

### Major gaps versus plan

1. `intent_ops_governance` package tree has not been created.
2. `quality_feedback_loop` package tree has not been created.
3. API runtime/ops directory split has not been created.
4. `app/services` still contains active non-shim governance and feedback implementations.

### Why this matters

- The plan’s end state is not just “runtime_core exists”.
- It requires a full four-layer package layout plus the API entry split.
- As long as governance and feedback code still live in `app/services`, the architecture is only partially migrated.

## Audit Conclusion

**Answer: No, the repo has not fully completed `four_layer_directory_migration_plan_20260519.md`.**

Best factual summary:

- **Completed through:** Phase 3 / Batch 3
- **Not yet completed:** Batch 4 and Batch 5, corresponding to:
  - Phase 4: `intent_ops_governance`
  - Phase 5: `quality_feedback_loop`
  - Phase 6: API directory migration

## Recommended Next Priority

Follow the plan in this order:

1. Execute Batch 4:
   - migrate `intent_ops_governance`
   - migrate `quality_feedback_loop`
2. Execute Batch 5:
   - move API files to `app/api/runtime/` and `app/api/ops/`
3. Re-run remaining import cleanup to confirm `app.services` only contains intentional compatibility shims
