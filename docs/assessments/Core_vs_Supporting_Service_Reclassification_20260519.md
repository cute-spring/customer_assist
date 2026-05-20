# 核心链路与辅助能力重新分类建议 (2026-05-19)

## 结论先说

如果按“功能核心度”而不是按“P0 / P1 阶段”来重新规划，这个项目更适合拆成下面 3 层：

1. `L1 运行时核心链路`
   生产环境每次处理一轮对话时，必须直接或间接调用的服务。
2. `L2 运行保障与内容供给层`
   不一定每次请求都调用，但核心链路依赖它们提供配置、索引、模型接入、运行容器。
3. `L3 辅助治理与运营层`
   不参与每次线上识别请求，但用于测试、评估、意图新增、意图维护、QA、发布把关、实验对比。

这样分比现在按 P0/P1 看更清楚，因为它直接回答了两个问题：
- 哪些服务属于“系统活着必须有”的骨架？
- 哪些服务属于“系统变得更好、更可管、更可运营”的增强？

---

## 1. 第一类：生产运行时必须调用的最核心链路

这部分是“少一个都不行”的主干。

### 1.1 入口与编排

| 服务 | 角色 | 是否核心 |
| :--- | :--- | :--- |
| [app/api/sessions.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/sessions.py) | 运行时会话 API，承接 `/sessions`、`/turns` 请求 | 核心 |
| [app/services/runtime.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/runtime.py) | 运行时单例容器，组织 state/transcript/feedback store | 核心 |

### 1.2 会话状态与上下文

| 服务 | 角色 | 是否核心 |
| :--- | :--- | :--- |
| [app/services/transcript_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/transcript_store.py) | 保存对话逐轮 transcript | 核心 |
| [app/services/state_manager.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/state_manager.py) | 保存会话状态、state_version、当前主意图等 | 核心 |
| [app/services/context_builder.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/context_builder.py) | 把当前轮与历史轮整理成 `query_text` | 核心 |

### 1.3 候选召回与排序

| 服务 | 角色 | 是否核心 |
| :--- | :--- | :--- |
| [app/services/keyword_recall.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/keyword_recall.py) | 基于关键词召回候选意图 | 核心 |
| [app/services/vector_recall.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/vector_recall.py) | 基于 embedding + vector db 召回候选意图 | 核心 |
| [app/services/candidate_merger.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/candidate_merger.py) | 合并 keyword/vector 候选 | 核心 |
| [app/services/reranking_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/reranking_service.py) | 对候选做精排 | 核心 |

### 1.4 意图决策与输出

| 服务 | 角色 | 是否核心 |
| :--- | :--- | :--- |
| [app/services/intent_decision_lite.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_decision_lite.py) | 选出当前主意图与候选序 | 核心 |
| [app/services/slot_extractor.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/slot_extractor.py) | 抽取业务槽位与缺失槽位 | 核心 |
| [app/services/agent_assist_generator.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/agent_assist_generator.py) | 给坐席生成下一问、提示、知识预览 | 核心 |
| [app/services/debug_trace_collector.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/debug_trace_collector.py) | 汇总 debug 解释与诊断信息 | 核心 |

### 1.5 这些核心服务直接或间接依赖的底层供给

这些服务不一定在每一轮 turn 里显式出现，但核心链路离不开它们。

| 服务 | 角色 | 是否属于核心依赖 |
| :--- | :--- | :--- |
| [app/services/intent_config_loader.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_config_loader.py) | 读取意图配置 | 核心依赖 |
| [app/services/model_provider.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/model_provider.py) | 提供 embedding / reranker provider | 核心依赖 |
| [app/services/sqlite_vec_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/sqlite_vec_store.py) | 向量检索存储 | 核心依赖 |

### 1.6 一句话定义

这一类服务的判断标准是：

> 如果线上来了一个用户请求，系统为了完成一次意图识别和坐席辅助，必须直接或间接依赖它，那它就是“运行时核心链路服务”。

---

## 2. 第二类：辅助性的测试、QA、意图维护、意图新增、治理服务

这一类不属于“每次线上请求必须经过”的链路，但它们决定系统是否好维护、可扩展、能发布、能持续改进。

### 2.1 配置质量与意图新增

| 服务 | 主要用途 | 分类建议 |
| :--- | :--- | :--- |
| [app/services/intent_config_validator.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_config_validator.py) | 校验意图配置质量 | 辅助治理 |
| [app/services/intent_quality_review_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_quality_review_service.py) | 新意图质量评审 | 辅助治理 |
| [app/services/intent_authoring_assistant_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_authoring_assistant_service.py) | 帮助生成意图草稿 | 辅助治理 |
| [app/services/intent_editor_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_editor_service.py) | 业务友好编辑器草稿能力 | 辅助治理 |
| [app/services/csv_exchange_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/csv_exchange_service.py) | CSV 导入导出 | 辅助治理 |

### 2.2 质量分析、QA 与发布把关

| 服务 | 主要用途 | 分类建议 |
| :--- | :--- | :--- |
| [app/services/confusion_matrix_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/confusion_matrix_service.py) | 汇总混淆对 | 辅助 QA |
| [app/services/release_gate_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/release_gate_service.py) | 发布前 gate 判定 | 辅助 QA |
| [app/services/slot_quality_review_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/slot_quality_review_service.py) | 槽位质量检查 | 辅助 QA |
| [app/services/intent_similarity_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_similarity_service.py) | 相似意图分析 | 辅助 QA |
| [app/services/intent_similarity_explorer_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_similarity_explorer_service.py) | 浏览相似意图 | 辅助 QA |
| [app/services/intent_recommendation_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_recommendation_service.py) | 给出 merge/split 等建议 | 辅助 QA |
| [app/services/model_experiment_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/model_experiment_service.py) | 试验对比 | 辅助 QA |

### 2.3 反馈与持续优化

| 服务 | 主要用途 | 分类建议 |
| :--- | :--- | :--- |
| [app/services/feedback_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/feedback_store.py) | 保存坐席反馈 | 边界型服务 |

`feedback_store.py` 比较特殊：
- 对“基础识别”不是必须的。
- 但对“线上闭环优化”很重要。

所以建议把它从纯核心链路里拆出来，放到 `运行后闭环层`，而不是混在最核心识别主路径里。

### 2.4 管理端 API

| 服务 | 主要用途 | 分类建议 |
| :--- | :--- | :--- |
| [app/api/admin.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/admin.py) | 暴露治理、编辑、评估、实验 API | 辅助治理入口 |

### 2.5 测试与脚本

这类不是 service，但在重新规划时建议明确单列成一个层：

| 组件 | 主要用途 | 分类建议 |
| :--- | :--- | :--- |
| [scripts/build_intent_index.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/scripts/build_intent_index.py) | 构建索引 | 运维/离线构建 |
| [scripts/validate_intents.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/scripts/validate_intents.py) | 校验配置 | QA 工具 |
| [scripts/run_eval.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/scripts/run_eval.py) | 评估识别效果 | QA 工具 |
| [tests/test_turns_pipeline.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/tests/test_turns_pipeline.py) | 主链路测试 | 测试 |
| [tests/test_p1_a_governance.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/tests/test_p1_a_governance.py) | 治理能力测试 | 测试 |
| [tests/test_p1_b_governance.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/tests/test_p1_b_governance.py) | QA / gate 测试 | 测试 |
| [tests/test_p1_c_enhancements.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/tests/test_p1_c_enhancements.py) | 编辑 / 实验 / 建议测试 | 测试 |

---

## 3. 建议的重新规划方式

我建议不要再主要按 `P0/P1` 来组织后续认知，而改成下面这套“按系统职责分层”的结构。

## 3.1 新的一级分类

### A. Runtime Core

只放生产请求必经链路：
- `sessions API`
- `transcript_store`
- `state_manager`
- `context_builder`
- `keyword_recall`
- `vector_recall`
- `candidate_merger`
- `reranking_service`
- `intent_decision_lite`
- `slot_extractor`
- `agent_assist_generator`
- `debug_trace_collector`

目标：
- 高可用
- 低延迟
- 易观测
- 可回滚

### B. Runtime Dependencies

放核心链路的依赖供给：
- `intent_config_loader`
- `model_provider`
- `sqlite_vec_store`
- `intent_index_builder`

目标：
- 配置与索引可控
- provider 可切换
- 向量库稳定

### C. Ops Feedback Loop

放运行后闭环能力：
- `feedback_store`
- `confusion_matrix_service`
- `intent_recommendation_service`

目标：
- 线上问题可沉淀
- 错误可聚类
- 优化有依据

### D. Intent Authoring & Governance

放意图新增、维护、审核、发布：
- `intent_config_validator`
- `intent_quality_review_service`
- `intent_authoring_assistant_service`
- `intent_editor_service`
- `csv_exchange_service`
- `intent_similarity_service`
- `intent_similarity_explorer_service`
- `slot_quality_review_service`
- `release_gate_service`

目标：
- 新意图可维护
- 低风险发布
- 避免意图爆炸和重叠

### E. Evaluation & Experimentation

放评估、实验和非线上分析：
- `model_experiment_service`
- `scripts/run_eval.py`
- `tests/*`

目标：
- 量化效果
- 支持方案对比
- 给发布提供证据

---

## 4. 为什么这样分更合理

### 原来的问题

当前仓库虽然已经做了很多功能，但容易让人混淆：
- 看起来 service 很多，不知道哪些是线上必经。
- QA / 维护 / 编辑 / 实验 与主链路摆在一起，容易让人误判“系统很重”。
- 后续做生产化时，团队很难决定优先保障哪些部分。

### 新分类的好处

按“核心 vs 辅助”分之后，会立刻清楚：
- 真正的线上系统其实核心链路并不长。
- 大量 P1 能力本质上是“运营治理后台”，不是“线上推理主路径”。
- 后续每次做规划时，可以分别制定不同目标：
  - 核心链路看 `可用性/延迟/准确率`
  - 辅助治理看 `效率/可维护性/发布质量`

---

## 5. 对后续 roadmap 的具体建议

### Priority A: 先把 Runtime Core 当成一个独立产品面

建议单独定义一个模块边界：
- `core_runtime`

包括：
- 对话输入
- 状态维护
- 召回
- 精排
- 决策
- 槽位
- assist
- debug

这部分以后所有规划都要优先看：
- 可用性
- 性能
- 错误处理
- provider fallback 策略

### Priority B: 把治理后台当成第二产品面

建议单独定义一个模块边界：
- `intent_ops_console`

包括：
- 意图新增
- 意图审核
- 相似度分析
- QA
- 发布 gate
- CSV 导入导出

这部分以后不应该和 runtime 混成一个里程碑，而应该有自己的目标：
- 减少人工维护成本
- 降低错误发布风险
- 提高意图演进效率

### Priority C: 把反馈闭环单独提出来

建议单独定义一个模块边界：
- `quality_feedback_loop`

包括：
- feedback capture
- confusion matrix
- recommendation
- eval report

这部分是“从线上问题到改进动作”的桥梁，既不是最底层 runtime，也不是纯后台编辑器，单独成层更合理。

### Priority D: 后续文档也按这个分类重写

建议后续不再只写：
- `P2 做什么`

而是写成：
- `Runtime Core 下一阶段`
- `Runtime Dependencies 下一阶段`
- `Intent Ops & Governance 下一阶段`
- `Quality Feedback Loop 下一阶段`

这样每个团队成员一看就知道自己在维护哪一层。

---

## 6. 最终建议版分类

如果要给项目做一个最清晰、最实用的重新分类，我建议直接定成这 5 类：

1. `Core Runtime`
   生产识别主链路，必须直接或间接参与每次请求。

2. `Runtime Infrastructure`
   配置、索引、provider、vector store 这类核心依赖。

3. `Quality Feedback Loop`
   feedback、confusion、recommendation、eval 这类闭环优化能力。

4. `Intent Ops & Governance`
   新增意图、编辑、审核、导入导出、发布 gate、QA 分析。

5. `Tests & Offline Tooling`
   eval、脚本、测试、离线构建工具。

这套分类最能回答你现在最关心的问题：
- 什么是“线上真正核心”的？
- 什么是“辅助但重要”的？
- 后续应该按什么边界重新规划？
