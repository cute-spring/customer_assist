# 项目状态审核与进度分析报告 (2026-05-14)

## 1. 审核概览 (Audit Overview)

本报告基于当前基线计划与最新代码实现进行阶段性审计，重点覆盖 `P0-0` 至 `P1-C` 已交付能力的稳定性，以及 `P2` 首批技术落地点（provider 抽象、OpenRouter rerank、本地 `sqlite-vec` 向量检索）。

审计基线文档：
- [codes_phased_plan_customer_assist_mvp0plus_p1.md](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/codes_phased_plan_customer_assist_mvp0plus_p1.md)
- [Thread_Handoff_20260514_P1_Closeout.md](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Thread_Handoff_20260514_P1_Closeout.md)
- [Section12_Decision_Matrix_20260514.md](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Section12_Decision_Matrix_20260514.md)

核心结论：
- `P0-0 ~ P1-C` 主体交付状态保持完成且可回归验证。
- section 12 阻塞集（7/8/10/11/12/13）已在矩阵中记录为确认，`P2` 规划门禁已触发。
- 最新实现已完成 `OpenRouter /rerank` 正式接入与 `sqlite-vec` 本地向量库接入。
- 策略已按最新决策收敛为“简化优先”：`vector recall` 不再使用 JSON fallback，`reranking` 不再使用 fallback 公式或 tie-break fallback。
- 自动化进度脚本输出 `0%` 仍然是文档格式偏差（非 `[x]/[ ]` 待办风格），不代表真实完成度。

---

## 2. 计划执行审计 (Audit of Planned Goals)

| 计划项 | 状态 | 审计说明 |
| :--- | :--- | :--- |
| P0-0 ~ P0-5 基础链路 | ✅ | 服务/API/前端演示/测试交付保持可用，相关路径持续存在于 [app/api/sessions.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/sessions.py) 与 [README.md](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/README.md)。 |
| P1-A ~ P1-C 治理能力 | ✅ | 治理与增强服务仍在代码中并可回归通过，见 [app/services/release_gate_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/release_gate_service.py) 等。 |
| Section 12 阻塞决策闭环 | ✅ | 决策矩阵已更新阻塞集确认状态，见 [Section12_Decision_Matrix_20260514.md](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/assessments/Section12_Decision_Matrix_20260514.md)。 |
| P2 首批技术落地：provider 抽象 + OpenRouter rerank | ✅ | 已有统一 provider 层与 OpenRouter `/rerank` 调用，见 [model_provider.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/model_provider.py)。 |
| P2 首批技术落地：本地 vector db (`sqlite-vec`) | ✅ | 已新增 sqlite-vec 存储与检索，且 `vector recall` 仅使用 sqlite-vec 路径，见 [sqlite_vec_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/sqlite_vec_store.py)、[intent_index_builder.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_index_builder.py)、[vector_recall.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/vector_recall.py)。 |
| P2 策略收敛：去 fallback 简化 | ✅ | `reranking` 已改为 provider 直评分，不再依赖 fallback 公式，见 [reranking_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/reranking_service.py)。 |

验证证据（本轮）：
- `pytest -q tests/test_p0_2_pipeline.py tests/test_turns_pipeline.py tests/test_p2_provider_abstraction.py tests/test_p1_b_governance.py tests/test_p1_c_enhancements.py`
- 结果：`14 passed`
- `python scripts/build_intent_index.py`
- 结果含：`"vector_backend": "sqlite-vec"`, `"sqlite_vec_status": "success"`

---

## 3. 偏差与调整分析 (Deviation & Adjustment Analysis)

### 3.1 进度脚本与真实完成度偏差
- 现状：`analyze_progress.py` 对本项目文档解析为 `0` 任务（无 checkbox）。
- 影响：自动统计不能直接反映阶段完成度，需以代码与测试证据为准。
- 依据：当前计划文档以阶段叙述和验收条款为主，不是 `[x]/[ ]` 风格任务清单。

### 3.2 模型路径策略调整（按最新治理决策简化）
- 现状：排序主路径已切换为外部 reranker 直评分；fallback 公式与 tie-break fallback 均已移除。
- 影响：逻辑更直接、可维护性提升；同时对外部 provider 可用性与质量一致性的依赖上升。
- 依据： [reranking_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/reranking_service.py)、[model_provider.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/model_provider.py)。

### 3.3 本地向量存储升级（super-achieved）
- 现状：原计划 P0 仅要求 fallback vector recall；当前已升级到 SQLite + `sqlite-vec` 检索，并收敛为单一路径。
- 影响：向量数据面更一致，便于后续替换至其他 vector db；但需要保证 sqlite-vec 扩展加载在目标环境稳定可用。
- 依据： [sqlite_vec_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/sqlite_vec_store.py)、[requirements.txt](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/requirements.txt)。

---

## 4. 下一步优先级执行计划 (Next Priorities)

### **Priority 1: 稳定化 `sqlite-vec` 单一路径**
- 核心目标：确保不同环境下 `sqlite-vec` 加载与检索稳定，避免无 fallback 条件下的检索不可用风险。
- 首要任务：补充启动前健康检查与错误信息，明确 extension 加载失败时的阻断提示。

### **Priority 2: 固化 provider-only rerank**
- 核心目标：保持“无 fallback”排序策略的一致性，避免后续变更引入隐性双轨逻辑。
- 首要任务：补充 provider 异常场景测试与可观测性（如空分数返回、超时、API 限流）。

### **Priority 3: 完成未闭环治理项（非阻塞）**
- 核心目标：关闭 section 12 次级未决事项（owner/流程/反馈运营），降低治理债务。
- 首要任务：在下一次治理会议补齐真实 owner 名单与决策日期，并更新矩阵。

---

## 5. 决策记录 (Decision Log)

- **2026-05-14**: 采用 OpenRouter 专用 `/rerank` 路径，模型固定为 `cohere/rerank-v3.5` 作为当前 rerank 基线。
- **2026-05-14**: `sqlite-vec` 作为本地向量检索后端接入，并收敛为单一路径（不保留 JSON fallback）。
- **2026-05-14**: 排序策略收敛为 provider-only rerank（不使用 fallback 公式/tie-break fallback）。
- **2026-05-14**: 本地 Ollama reranker 试验路径从主配置中清理，不作为当前执行路径。
