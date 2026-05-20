# Customer Assist Target Architecture 总纲 (2026-05-20)

## 1. 文档定位

这份文档是 Customer Assist 项目的目标总纲，用来收束当前散落在 README、P0/P1 执行计划、四层目录迁移计划、服务流图和可剥离审计中的设计目标。

它不是某一个阶段的详细实施计划，也不替代后续 Phase 8、Phase 9、生产化准备等执行文档。它回答的是：

1. 我们最终要做成什么产品能力。
2. 为什么系统要演进成四层结构。
3. 四层之间最终应如何依赖和协作。
4. 后续每个阶段应该服从什么架构方向。

后续如果某个具体计划和本总纲冲突，应该优先回到本总纲确认目标，再调整阶段计划。

## 2. 产品最终目标

Customer Assist 的最终目标不是做一个单点 demo，而是做一个面向客服场景的客户意图识别与坐席辅助系统。

系统要稳定完成这条闭环：

```text
识别客户当前意图
  -> 维护多轮会话状态
  -> 给坐席可解释的辅助建议
  -> 支持业务人员安全维护意图配置
  -> 从反馈、评估和混淆中发现问题
  -> 反哺意图治理和运行质量改进
```

这个目标包含四类能力：

1. 在线识别能力：每轮请求能完成上下文构造、召回、重排、意图决策、槽位抽取和坐席辅助。
2. 可解释能力：每次识别结果都能给出 debug trace，帮助定位为什么选中某个意图。
3. 治理能力：业务和 QA 可以新增、编辑、审核、导入导出、检查和发布意图。
4. 反馈改进能力：线上反馈、评估结果和混淆分析可以沉淀为后续优化建议和发布判断。

一句话版本：

> Customer Assist 要成为一个稳定、可解释、可治理、可持续改进的客服意图识别与坐席辅助系统。

## 3. 架构最终目标

系统最终应演进成四个清晰边界：

1. `runtime_core`
   在线主链路。负责每次生产请求必须经过的核心识别、决策、状态更新和坐席辅助。
2. `runtime_infrastructure`
   运行供给层。负责配置、索引、provider、store、向量库等基础设施实现。
3. `intent_ops_governance`
   意图运营治理层。负责意图新增、编辑、审核、导入导出、相似度检查、配置质量检查和发布前治理。
4. `quality_feedback_loop`
   质量反馈闭环层。负责反馈沉淀、混淆分析、优化建议、实验对比和发布质量判断。

这四层不是为了目录好看而拆分，而是因为它们的变化频率、风险边界和使用人群不同：

1. `runtime_core` 风险最高，直接影响线上客户和客服体验。
2. `runtime_infrastructure` 需要可替换，因为模型、向量库、存储和配置来源会变化。
3. `intent_ops_governance` 面向业务运营和 QA，迭代速度应高于主链路。
4. `quality_feedback_loop` 面向持续改进，应能独立关闭、替换或增强，而不影响基础识别。

## 4. 四层协作闭环

推荐用这张逻辑图理解系统：

```text
Intent Ops & Governance
  生产和审核意图内容
        |
        v
Runtime Infrastructure
  把内容变成配置、索引、模型接入和存储能力
        |
        v
Runtime Core
  在线识别、决策、状态更新和坐席辅助
        |
        v
Quality Feedback Loop
  从反馈、评估和混淆中发现问题
        |
        v
Intent Ops & Governance
  回到治理流程，形成下一轮改进
```

更短的讲法：

1. 治理层负责把意图内容做对。
2. 基础设施层负责把内容和模型供给主链路。
3. 核心层负责在线把请求跑完。
4. 反馈层负责发现线上问题并推动下一轮治理。

## 5. 最终依赖原则

四层可以协作，但不应该互相读取内部实现。最终依赖原则如下：

```text
api
  -> runtime_core application entry
  -> intent_ops_governance service entry
  -> quality_feedback_loop service entry

runtime_core
  -> stable contracts only
  -> no direct dependency on concrete stores, concrete providers, config files, governance services, or feedback services

runtime_infrastructure
  -> implements runtime_core contracts
  -> owns config loading, index building, provider factories, vector store and state/transcript store implementations
  -> does not depend on runtime_core, intent_ops_governance, or quality_feedback_loop

intent_ops_governance
  -> depends on intent/config contracts, not a specific JSON loader
  -> does not participate in online turn processing

quality_feedback_loop
  -> consumes feedback, evaluation reports, confusion pairs and release facts
  -> does not control online turn processing
  -> should prefer pure analysis/judgment inputs over directly invoking governance internals
```

允许的依赖不是按“能不能 import”粗暴判断，而是按职责判断：

1. 线上主链路可以依赖抽象契约，但不应该知道实现细节。
2. 基础设施可以实现契约，但不应该反向依赖上层业务。
3. 治理和反馈可以在 API 或应用组装层协作，但不要把彼此内部 service 焊死。
4. API 可以组装依赖，但不应该承载复杂业务逻辑。

## 6. 可剥离目标

“可剥离”不是说四层完全没有关系，而是说任一非核心层都可以在合理边界内被替换、关闭或单独演进。

目标状态：

1. 去掉 `intent_ops_governance`，线上识别仍可运行，只是不能新增/审核/发布意图。
2. 去掉 `quality_feedback_loop`，线上识别仍可运行，只是没有反馈分析和优化建议。
3. 替换 `runtime_infrastructure` 的 provider、store、config 来源时，`runtime_core` 的核心编排不需要重写。
4. 单独测试 `runtime_core` 时，可以使用内存 fake catalog、fake store、fake provider。
5. 单独测试治理和反馈层时，不需要启动完整在线请求链路。

这件事的价值在于：

1. 降低线上主链路变更风险。
2. 降低模型、向量库、存储替换成本。
3. 降低治理工具和反馈系统的迭代成本。
4. 提高测试速度和失败定位效率。
5. 为未来拆包、拆进程或生产化部署留下余地。

## 7. 当前阶段事实

截至 2026-05-20，项目已经具备这些事实：

1. MVP0+ / P1 的核心产品能力已经完成过阶段验证。
2. 四层目录迁移已经按原始迁移计划完成。
3. `app/services/*` 兼容 shim 已清理；旧 `app/api/admin.py`、`app/api/sessions.py` 仍作为 API 兼容 shim 保留。
4. 最近全量测试基线为 `pytest -q -> 47 passed, 2 warnings`。
5. 可剥离审计已经识别出下一阶段最重要的耦合点。

因此，后续工作不应再回到“是否要四层”的讨论，而应进入“如何让四层边界更稳定、更可替换、更可验证”的执行阶段。

## 8. 后续路线

### Phase 8: 清理兼容 shim

状态：
- 已完成 `app/services/*` 兼容 shim 清理。
- 旧 API shim 暂时保留，用于兼容历史入口。

目标：
- 移除或限制旧兼容层。
- 防止新代码继续依赖旧路径。
- 让团队自然沿着四层目录写代码。

验收方向：
- `app/tests/scripts` 中没有新增 `app.services` import。
- 旧 API shim 保持兼容或按明确计划删除。
- 全量测试保持通过。

### Phase 9: 可剥离契约改造

状态：
- 已完成第一轮 `runtime_core` 契约解耦。
- `TurnProcessor`、`KeywordRecallService`、`VectorRecallService`、`RerankingService` 已通过构造注入接收 catalog、intent status provider、keyword index provider、provider、store 等依赖。
- `runtime_core` public API 已停止暴露基础设施单例和路径常量。
- 默认 runtime wiring 已从 API route 模块收口到 `app/runtime_application.py`。
- 索引 readiness 已从 `TurnProcessor.process_turn()` 移到应用组装阶段。
- `TurnProcessor` 已停止直接读取 `intent_status.json`，改为依赖 `IntentStatusProvider`；JSON 状态索引读取由 `runtime_infrastructure` 实现。
- `KeywordRecallService` 已停止直接读取 `keyword_index.json`，改为依赖 `KeywordIndexProvider`；JSON keyword 索引读取由 `runtime_infrastructure` 实现。
- `VectorRecallService` 已停止直接定位 vector index 文件或构造 sqlite vector store；默认 `VectorStore` 由 `runtime_application` 在组装阶段注入。
- API route 对 session、state、transcript、feedback 和 turn processing 的操作已委托给 `RuntimeApplication` 方法。

目标：
- 让 `runtime_core` 不直接依赖具体 loader、builder、provider、store、路径常量。
- 为核心链路引入轻量契约，例如 `IntentCatalog`、`IntentIndexProvider`、`ConversationStateStore`、`TranscriptStore`、`EmbeddingProvider`、`RerankerProvider`。
- 把 provider/store 实例化移动到应用 wiring 或基础设施层。

验收方向：
- `runtime_core` 可以用 fake dependencies 单独测试。
- `VectorRecallService` 和 `RerankingService` 可以替换 provider/store。
- API response contract 不变。
- 全量测试保持通过。

剩余工作：
- 为 `runtime_application` 补充更明确的 contract/fake 测试，证明应用组装和核心契约可以独立替换。
- `RuntimeApplication` 已拆分为 `RuntimeSessionApplication` 与 `RuntimeFeedbackApplication`，后续关注点转为保持两者职责稳定并避免重新耦合回单体 façade。

### Phase 10: 治理与反馈解耦

状态：
- `ReleaseGateService` 已改为纯判定器：只接收 `candidate_intent`、`validation`、`quality_review`、`eval_report` 等事实输入。
- 默认的 config loading、intent validation、quality review 组合逻辑已移到 `app/ops_application.py`。
- `quality_feedback_loop` 不再直接导入 `intent_ops_governance`、`runtime_infrastructure` 或 `runtime_core`。
- 已新增 `app/intent_ops_governance/contracts.py`，治理层通过 `IntentCatalog` 契约读取意图目录。
- `IntentQualityReviewService`、`IntentEditorService`、`IntentAuthoringAssistantService`、`IntentSimilarityExplorerService` 已改为构造注入 catalog，不再直接绑定 JSON loader。
- ops API route 已把 review、list、draft、similarity、editor draft 和 release gate 操作委托给 `app/ops_application.py` 组装。
- ops API route 的 CSV 导入导出、slot quality、confusion matrix、recommendation、experiment compare 操作也已委托给 `app/ops_application.py`，避免 HTTP route 重新直接实例化治理或反馈 service。
- 已新增架构边界测试，防止 `app/api/ops/admin.py` 重新直接导入治理、反馈、基础设施或旧 `app.services`。

目标：
- 让 `ReleaseGateService` 更接近纯判定器。
- 让治理服务通过 `IntentCatalog` / `IntentRepository` 读取意图，而不是直接绑定 JSON loader。
- 让反馈层消费事实输入，而不是直接调用治理层内部实现。

验收方向：
- `quality_feedback_loop` 测试不需要真实 config loader。
- `intent_ops_governance` 测试可以替换 intent catalog。
- 治理和反馈可以在 API 或应用层组合，但内部不互相硬绑定。

剩余工作：
- 为 ops application 补充更系统的替换测试，覆盖 release facts 和反馈服务组合。
- `ops_application` 已拆分为 `OpsGovernanceApplication` 与 `OpsFeedbackApplication`，后续关注点转为保持 façade 轻量并避免职责回流。

### Phase 11: 生产化准备

目标：
- 明确 provider 生产接入策略。
- 明确存储持久化策略。
- 明确运行配置、环境变量、索引构建和发布流程。
- 明确评估门禁和上线回滚策略。

验收方向：
- 运行环境可重复启动。
- 索引构建和配置发布有明确命令与责任边界。
- provider 故障路径和 fallback 策略可验证。
- eval、tests、release gate 能作为上线前检查链条。

## 9. 不做什么

为了避免架构漂移，下面这些不是当前目标：

1. 不为了“独立”立刻把四层拆成四个网络服务。
2. 不新增计划外 facade 来掩盖依赖，例如不应为了绕依赖随手加 `admin_facade.py`。
3. 不为了目录纯净破坏 API response contract。
4. 不在可剥离改造中顺手优化识别算法、调整阈值或修改 eval 指标口径。
5. 不把所有共享对象塞进一个新的全局模块，制造新的隐性大耦合。

## 10. 文档索引

本总纲收束并继承以下文档：

1. 产品与运行说明：[README.md](../../README.md)
2. P0/P1 阶段门禁：[customer_assist_execution_plan_v1.md](../plans/customer_assist_execution_plan_v1.md)
3. 四层目录迁移计划：[four_layer_directory_migration_plan_20260519.md](../plans/four_layer_directory_migration_plan_20260519.md)
4. 核心与辅助服务分类：[Core_vs_Supporting_Service_Reclassification_20260519.md](../assessments/Core_vs_Supporting_Service_Reclassification_20260519.md)
5. 四层服务流图：[Four_Layer_Service_Flow_Map_20260519.md](../assessments/Four_Layer_Service_Flow_Map_20260519.md)
6. 四层可剥离耦合审计：[Four_Layer_Detachability_Coupling_Audit_20260520.md](../assessments/Four_Layer_Detachability_Coupling_Audit_20260520.md)
7. Phase 11 生产化治理 runbook：[production_governance_runbook_20260520.md](../operations/production_governance_runbook_20260520.md)

## 11. 一句话总纲

Customer Assist 的目标是形成一个稳定、可解释、可治理、可持续改进的客服意图识别与坐席辅助系统；架构上以 `runtime_core` 作为在线主链路，以 `runtime_infrastructure` 提供可替换运行供给，以 `intent_ops_governance` 管理意图生命周期，以 `quality_feedback_loop` 将线上问题反哺为治理动作。后续所有计划都应服务于这个目标。
