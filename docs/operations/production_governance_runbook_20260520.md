# Production Governance Runbook (2026-05-20)

## 1. Purpose

本 runbook 用于 Phase 11 生产化准备，目标是把“可治理、可回滚、可验证”的要求落成可执行清单。

适用范围：

- `runtime_core` 在线识别主链路
- `runtime_infrastructure` provider/index/store 供给
- `intent_ops_governance` 治理发布流程
- `quality_feedback_loop` 反馈与建议闭环

## 2. Environment Matrix

| Environment | APP_ENV | EMBEDDING_PROVIDER | RERANKER_PROVIDER | INDEX_DIR | Notes |
| --- | --- | --- | --- | --- | --- |
| local-dev | `dev` | `fallback` | `fallback` | `data/index` | 默认无外部依赖，适合快速回归 |
| staging | `staging` | `openrouter` or `fallback` | `openrouter` or `fallback` | `data/index` | 必须验证 provider timeout/failure 行为 |
| prod | `prod` | approved provider | approved provider | mounted persistent path | 由变更审批记录 provider 型号与超时策略 |

最低配置要求：

1. `.env` 中必须显式设置 `EMBEDDING_PROVIDER`、`RERANKER_PROVIDER`、`PROVIDER_TIMEOUT_SEC`。
2. 生产环境必须记录 `OPENROUTER_*` 或替代 provider 的密钥来源与轮换策略。
3. 生产启动前必须保证索引目录包含 `keyword_index.json`、`vector_index.json`、`intent_status.json`、`strong_triggers.json`。

## 3. Pre-Release Gate Checklist

发布前必须按顺序执行，任何一步失败即阻断上线：

1. 代码回归：
   - `pytest -q`
2. 索引构建与配置有效性：
   - `python scripts/build_intent_index.py`
   - `python scripts/validate_intents.py`
3. 评估与质量门禁：
   - `python scripts/run_eval.py --cases examples/eval_cases.json`
   - `POST /admin/release-gate`（使用候选意图、eval 报告、overlap 结果）
4. 架构边界守卫：
   - `pytest -q tests/test_architecture_boundaries.py`
5. 生产化证据校验：
   - `python scripts/validate_phase11_evidence.py docs/operations/evidence/phase11_drill_record_template.json`
6. 本地证据生成（演练前自检）：
   - `python scripts/generate_phase11_local_evidence.py --output docs/operations/evidence/phase11_local_drill_record.json`
   - `python scripts/validate_phase11_evidence.py docs/operations/evidence/phase11_local_drill_record.json`
7. 证据目录审计（发布前）：
   - `python scripts/audit_phase11_evidence_dir.py --dir docs/operations/evidence`
8. Readiness 等级判定（发布决策）：
   - `python scripts/evaluate_phase11_readiness.py --dir docs/operations/evidence --target-level local-ready`
   - `python scripts/evaluate_phase11_readiness.py --dir docs/operations/evidence --target-level production-ready`
   - 期望：`local-ready`（本地阶段）或 `production-ready`（staging/prod 阶段）
9. 一键 preflight（建议在发布前执行）：
   - `python scripts/run_phase11_preflight.py --evidence-dir docs/operations/evidence --target-level local-ready`
   - `python scripts/run_phase11_preflight.py --evidence-dir docs/operations/evidence --target-level production-ready`
10. staging/prod 证据生成（真实演练后执行）：
   - `python scripts/generate_phase11_env_evidence.py --environment staging --output docs/operations/evidence/phase11_staging_record.json --executed-by <name> --drill-type provider_failure --scenario "<scenario>" --commands-executed "<cmd1>,<cmd2>" --vector-status-observed <status> --rerank-status-observed <status> --state-integrity-ok --eval-completed --turn-error-rate <float> --p95-latency-ms <float> --release-reason "<text>" --passed-minimum-bar --evidence-links "<dashboard_link>,<log_link>" --runtime-owner <name> --governance-owner <name> --quality-owner <name>`
   - `python scripts/generate_phase11_env_evidence.py --environment prod --output docs/operations/evidence/phase11_prod_record.json --executed-by <name> --drill-type release_gate --scenario "<scenario>" --commands-executed "<cmd1>,<cmd2>" --vector-status-observed <status> --rerank-status-observed <status> --state-integrity-ok --eval-completed --turn-error-rate <float> --p95-latency-ms <float> --release-reason "<text>" --passed-minimum-bar --evidence-links "<dashboard_link>,<log_link>" --runtime-owner <name> --governance-owner <name> --quality-owner <name>`

放行条件：

- 全量测试通过。
- eval 指标未低于当前发布基线（基线由运营治理记录维护）。
- release gate 返回 `can_release=true`。

## 4. Rollback Strategy

触发条件（任一满足即触发回滚）：

1. 线上主链路出现持续错误（turn processing 失败率超阈值）。
2. 新版意图配置导致大面积错误识别或客服不可操作。
3. provider 故障导致核心能力不可用且 fallback 无法维持最低服务质量。

回滚步骤：

1. 暂停当前候选发布，冻结新的 intent 变更写入窗口。
2. 回退到上一版 intent 版本记录（`data/versions/intent_version_*.json`）。
3. 重新执行：
   - `python scripts/build_intent_index.py`
   - `pytest -q tests/test_architecture_boundaries.py`
4. 运行最小验收：
   - `python scripts/run_eval.py --cases examples/eval_cases.json`
5. 在治理记录中标注回滚原因、影响范围、恢复时间和后续修复 owner。

## 5. Failure Drills

每次大版本发布前至少执行一次 provider 故障演练：

1. 模拟 provider 不可用（例如 staging 中移除 API key 或注入无效 endpoint）。
2. 验证系统能明确返回可诊断状态（如 vector/rerank status），且不会破坏会话 state 存取。
3. 验证 fallback 路径可完成核心回归命令：
   - `EMBEDDING_PROVIDER=fallback RERANKER_PROVIDER=fallback pytest -q`

验收记录必须包含：

- 演练日期
- 执行人
- 故障类型
- 观测结果
- 是否满足上线最低门槛

## 6. Ownership

| Area | Owner Role | Responsibility |
| --- | --- | --- |
| Runtime chain | Runtime engineer | 保证线上链路稳定、可回归 |
| Governance release | Intent ops owner | 维护意图发布门禁与版本记录 |
| Feedback loop | QA/quality owner | 维护反馈数据质量与建议闭环 |
| Operational readiness | Oncall/infra owner | 保障配置、密钥、回滚与演练流程 |
