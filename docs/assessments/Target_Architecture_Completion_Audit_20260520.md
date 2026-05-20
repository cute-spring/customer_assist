# Target Architecture Completion Audit (2026-05-20)

## Scope

审计目标对应用户目标：

- 稳定：关键路径可回归、可重复验证。
- 可解释：运行结果包含可解释调试信息。
- 可治理：治理域与反馈域可独立演进并通过应用层组合。
- 可持续改进：反馈结果可以沉淀为后续治理动作。
- 四层边界：`runtime_core`、`runtime_infrastructure`、`intent_ops_governance`、`quality_feedback_loop` 边界稳定。
- 最终依赖原则：核心层不反向依赖基础设施/治理/反馈实现。
- 可剥离架构：应用层可组合替换，核心与支持层解耦可测。

## Evidence Matrix

| Requirement | Current Status | Evidence | Notes |
| --- | --- | --- | --- |
| runtime_core 不导入 runtime_infrastructure/ops/feedback/api | Proven | `tests/test_architecture_boundaries.py::test_runtime_core_respects_layer_dependencies` | 自动扫描 import 前缀并阻断回流 |
| runtime_infrastructure 不反向依赖 core/governance/feedback/api | Proven | `tests/test_architecture_boundaries.py::test_runtime_infrastructure_respects_layer_dependencies` | 与四层依赖方向一致 |
| intent_ops_governance 不反向依赖 runtime_core/runtime_infrastructure/feedback/api | Proven | `tests/test_architecture_boundaries.py::test_intent_ops_governance_respects_layer_dependencies` | 治理层保持独立 |
| quality_feedback_loop 不反向依赖 runtime_core/runtime_infrastructure/governance/api | Proven | `tests/test_architecture_boundaries.py::test_quality_feedback_loop_respects_layer_dependencies` | 反馈层保持事实输入导向 |
| runtime API route 仅做 HTTP adapter | Proven | `tests/test_architecture_boundaries.py::test_runtime_sessions_route_stays_http_adapter_only` | route 不直接导入四层内部实现 |
| ops API route 仅做 HTTP adapter | Proven | `tests/test_architecture_boundaries.py::test_ops_admin_route_stays_http_adapter_only` | route 委托 `ops_application` |
| runtime_application 仅做 runtime 组装，不反向耦合 API/ops/governance | Proven | `tests/test_architecture_boundaries.py::test_runtime_application_respects_composition_boundary` | 组装边界受测试保护 |
| ops_application 仅做治理/反馈组装，不反向耦合 API/runtime_core | Proven | `tests/test_architecture_boundaries.py::test_ops_application_respects_composition_boundary` | 组装边界受测试保护 |
| runtime_application 可替换注入 | Proven | `tests/test_runtime_application_wiring.py` | fake catalog/provider/store/state/transcript 均可注入 |
| ops_application 可替换注入 | Proven | `tests/test_ops_application_wiring.py` | 治理/反馈子服务可替换注入，façade 仅委托 |
| VectorRecallService 不直接定位索引文件 | Proven | `tests/test_architecture_boundaries.py::test_vector_recall_does_not_construct_or_locate_vector_index_files` | 路径装配位于组装层 |
| 稳定性（全量回归） | Proven | `pytest -q` latest: `77 passed, 2 warnings` | warnings 为 FastAPI 422 deprecation，非阻断 |
| 可解释（debug explainability） | Proven | `tests/test_p1_a_governance.py::test_turn_response_includes_debug_explanation` | 返回 `why_selected` / `why_not_others` |
| 可持续改进（反馈→评估→建议） | Proven | `tests/test_p1_a_governance.py::test_feedback_to_recommendation_loop_end_to_end`, `tests/test_ops_application_wiring.py` | 已通过 `/sessions/{id}/feedback` + `/admin/intent-recommendations/from-feedback` 证明闭环 |
| 生产化可治理（运行策略/回滚/SLO） | Proven | `docs/operations/production_governance_runbook_20260520.md`, `docs/operations/evidence/phase11_drill_record_template.json`, `docs/assessments/evidence/phase11_local_drill_record.json`, `docs/assessments/evidence/phase11_staging_record.json`, `docs/assessments/evidence/phase11_prod_record.json`, `docs/assessments/evidence/validation_report_latest.md`, `docs/assessments/evidence/readiness_local_ready_latest.md`, `docs/assessments/evidence/readiness_production_ready_latest.md`, `scripts/validate_phase11_evidence.py`, `scripts/generate_phase11_local_evidence.py`, `scripts/generate_phase11_env_evidence.py`, `scripts/audit_phase11_evidence_dir.py`, `scripts/evaluate_phase11_readiness.py`, `scripts/run_phase11_preflight.py`, `tests/test_phase11_production_governance.py`, `tests/test_phase11_evidence_validation.py`, `tests/test_phase11_evidence_generation.py`, `tests/test_phase11_env_evidence_generation.py`, `tests/test_phase11_evidence_audit.py`, `tests/test_phase11_readiness.py`, `tests/test_phase11_preflight.py` | staging/prod 演练记录与 SLO 观测已落地并通过严格校验；readiness 对 `local-ready` 与 `production-ready` 均达标 |

## Current Conclusion

- 四层依赖边界和最终依赖原则已形成“可执行测试守卫”并通过验证。
- 应用组装层已拆分并具备可替换注入能力（runtime 与 ops 均有证据）。
- 目标已可判定“完成”：四层边界、应用组装、反馈闭环与生产治理证据均有可执行验证与最新通过记录。

## Next Audit-Oriented Actions

1. 将 staging/prod 演练证据作为发布前固定门禁工件，按发布节奏刷新。
2. 持续跟踪 FastAPI 422 deprecation warnings，在依赖升级窗口处理。
