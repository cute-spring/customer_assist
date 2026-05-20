# 四层可剥离架构耦合点审计 (2026-05-20)

## 结论

当前仓库已经完成四层目录迁移，也符合 `docs/plans/four_layer_directory_migration_plan_20260519.md` 的原始目录目标。但如果下一阶段目标是“除了主核心模块以外，其他层可以被剥离、替换或独立演进”，现在还没有完全达到。

更准确的目标不是让四层完全互不认识，而是让依赖关系变成：

1. `runtime_core` 是在线主链路，负责每一轮请求的核心识别和决策。
2. `runtime_infrastructure` 是可替换供给层，负责配置、索引、模型 provider、store 等实现细节。
3. `intent_ops_governance` 是离线治理域，负责意图编辑、审核、质量检查和导入导出。
4. `quality_feedback_loop` 是反馈改进域，负责沉淀反馈、分析问题、给出优化建议和发布判断。

这四层可以协作，但协作应该通过稳定契约发生，而不是通过跨层读取彼此内部实现。

## 为什么要这样做

线上主链路和治理/反馈工具的变化频率不同。`runtime_core` 的风险最高，因为它直接影响客户和客服每一轮对话；`intent_ops_governance` 和 `quality_feedback_loop` 更像运营、QA、配置改进工具，它们应该允许更快迭代，也应该允许在不影响线上识别链路的情况下被关闭、替换或单独部署。

可剥离架构的核心收益是降低变化成本：

1. 修改治理工具时，不需要担心线上 turn processing 被意外影响。
2. 替换模型 provider、向量库或 store 时，不需要改核心决策流程。
3. 反馈系统故障或下线时，主识别链路仍然可用。
4. 单元测试可以按层运行，失败定位更清晰。
5. 后续如果要拆服务、做包发布或替换实现，代码边界已经提前准备好。

这个方向是合理的，因为当前系统本身已经天然分成“在线请求链路”“基础设施供给”“治理工作台”“反馈改进循环”四类职责。继续把它们拆成可插拔边界，不是在发明新架构，而是在让现有业务事实变成更稳定的工程边界。

## 判断标准

后续判断一个改动是否符合可剥离目标，可以用这几条规则：

1. `runtime_core` 可以独立表达核心算法和编排，不直接创建具体 store、provider、loader。
2. `runtime_infrastructure` 不依赖 `runtime_core`、`intent_ops_governance`、`quality_feedback_loop`。
3. `intent_ops_governance` 不参与线上 turn processing，只操作配置、草稿、校验和发布治理产物。
4. `quality_feedback_loop` 只消费事件、反馈、评估结果和治理结果，不直接控制主链路。
5. `api` 只做入口适配和依赖组装，不承载复杂业务编排。
6. 跨层协作优先通过接口、DTO、仓储契约或显式参数，不通过跨层导入内部 service 来完成。

## 仍存在的具体耦合点

### 1. `runtime_core` 直接绑定基础设施实现已完成第一轮解耦

状态：
- 2026-05-20 已新增 `app/runtime_core/contracts.py`，定义 `IntentCatalog`、`IntentStatusProvider`、`KeywordIndexProvider`、`ConversationStateStore`、`TranscriptStore`、`EmbeddingProvider`、`RerankerProvider`、`VectorStore` 等轻量契约。
- `TurnProcessor` 已改为通过构造函数接收 catalog、intent status provider、state store、transcript store。
- `VectorRecallService` 已改为接收 embedding provider 和 vector store。
- `RerankingService` 已改为接收 reranker provider 和 intent catalog。
- `runtime_core.__init__` 已停止 re-export 基础设施单例和路径常量。
- 默认 runtime wiring 已收口到 `app/runtime_application.py`。
- 索引 readiness 已从 `TurnProcessor.process_turn()` 移到应用组装阶段。
- `TurnProcessor` 不再直接读取 `intent_status.json`；`JsonIntentStatusProvider` 位于 `runtime_infrastructure`，并在应用组装层注入。
- `KeywordRecallService` 不再直接读取 `keyword_index.json`；`JsonKeywordIndexProvider` 位于 `runtime_infrastructure`，并在应用组装层注入。
- API route 的 state、transcript、feedback、turn processing 操作已收口到 `RuntimeApplication` 方法。
- 验证命令 `rg -n "^(from|import) app\\.runtime_infrastructure|IntentConfigLoader|IntentIndexBuilder|get_embedding_provider|get_reranker_provider|SqliteVecStore|INDEX_DIR" app/runtime_core` 已不再发现具体基础设施实现导入。

剩余边界：
- `runtime_core` 已不再直接定位 vector index 文件或构造 sqlite vector store；默认 `SqliteVecStore` 的路径装配和生命周期由 `app/runtime_application.py` 负责。
- `RuntimeApplication` 已作为 façade 委托给 `RuntimeSessionApplication` 与 `RuntimeFeedbackApplication`，后续重点是约束新增逻辑不要回流到 façade 层。

历史审计记录如下：

证据：
- `app/runtime_core/turn_processor.py:5` 直接导入 `IntentConfigLoader`。
- `app/runtime_core/turn_processor.py:6` 直接导入 `IntentIndexBuilder`。
- `app/runtime_core/turn_processor.py:7` 直接导入 `state_manager` 和 `transcript_store` 单例。
- `app/runtime_core/turn_processor.py:8` 直接读取 `INDEX_DIR`。
- `app/runtime_core/turn_processor.py:57` 在处理请求时发现索引不存在就直接触发 `IntentIndexBuilder(...).build()`。
- `app/runtime_core/turn_processor.py:87` 再次直接通过 `IntentConfigLoader().load()` 读取意图配置。

影响：
- `runtime_core` 目前不是纯核心模块，它知道配置文件、索引目录、索引构建器和具体 store 单例。
- 如果未来想把核心识别链路拿到另一个进程、包或测试环境中，需要同时搬走一部分基础设施实现。
- 线上请求期间自动 build index，会把“运行时识别”和“离线索引构建”耦合在一起，失败面更大。

建议：
- 为 `TurnProcessor` 引入明确依赖契约，例如 `IntentCatalog`、`IntentIndexProvider`、`ConversationStateStore`、`TranscriptStore`。
- `TurnProcessor` 只接收这些契约对象，不直接 import loader、builder、路径常量或运行时单例。
- 索引构建从 `process_turn` 中移出，由启动时准备、管理命令或基础设施层确保。

优先级：第一轮 P0 已完成，status、keyword provider 以及 vector recall provider/store 抽象均已完成；后续主要关注 API service surface 的收口和应用组装层的进一步拆分。

### 2. `runtime_core` 的召回和重排服务已改为 provider/store 注入

状态：
- `VectorRecallService` 不再导入 `get_embedding_provider` 或 `SqliteVecStore`，而是接收 `EmbeddingProvider` 和 `VectorStore`。
- `RerankingService` 不再导入 `IntentConfigLoader` 或 `get_reranker_provider`，而是接收 `RerankerProvider` 和 `IntentCatalog`。
- 相关测试已改为注入 fake provider、fake store、fake catalog，而不是 monkeypatch 核心模块里的基础设施工厂。

剩余边界：
- 默认 provider/store 实例已在 `app/runtime_application.py` 创建。后续可以为该 composition root 增加更明确的替换测试。

历史审计记录如下：

证据：
- `app/runtime_core/recall/vector_recall.py:4` 直接调用 `get_embedding_provider`。
- `app/runtime_core/recall/vector_recall.py:5` 直接依赖 `SqliteVecStore`。
- `app/runtime_core/recall/vector_recall.py:13` 在核心服务内部创建 sqlite vector store。
- `app/runtime_core/recall/reranking_service.py:3` 直接导入 `IntentConfigLoader`。
- `app/runtime_core/recall/reranking_service.py:4` 直接调用 `get_reranker_provider`。
- `app/runtime_core/recall/reranking_service.py:18` 每次 rerank 时直接加载完整 intent config。

影响：
- 向量召回现在通过构造注入使用 embedding provider 和 vector store，不再依赖核心模块内部创建 sqlite store。
- 重排服务无法在不带 provider 工厂和配置 loader 的情况下单独测试。
- 替换 embedding provider 或 vector store 时，主要影响应用组装层，而不是核心召回服务本身。
- 替换 reranker provider 时，影响面也已收敛到应用组装层和基础设施适配器。

建议：
- `VectorRecallService` 接收 `embedding_provider` 和 `vector_store` 参数。
- `RerankingService` 接收 `reranker_provider` 和用于构造候选文本的 `intent_catalog` 或候选详情参数。
- provider 工厂和 store 实例化留在 `runtime_infrastructure` 或应用启动 wiring 中。

优先级：第一轮 P0 已完成。

### 3. `api/runtime/sessions.py` 承担了过多运行时组装职责

状态：
- 默认 `TurnProcessor`、provider、store、catalog、index readiness 的组装已从 API route 模块移到 `app/runtime_application.py`。
- `app/api/runtime/sessions.py` 现在只导入 `runtime_application`，并把 session、state、transcript、feedback、turn processing 操作委托给 `RuntimeApplication` 方法。
- 已新增架构边界测试，约束 `app/api/runtime/sessions.py` 继续保持 HTTP adapter 角色，不直接导入 `runtime_core`、`runtime_infrastructure`、`intent_ops_governance` 或 `quality_feedback_loop`。

剩余边界：
- `RuntimeApplication` 目前已拆为 runtime session service 与 feedback application service；若未来继续增长，可继续把样例读取或会话读写拆成更细接口。
- `RuntimeSessionApplication` 中错误混入的 feedback 写入逻辑已移除，反馈入口仅保留在 `RuntimeFeedbackApplication`，避免职责回流。

历史审计记录如下：

证据：
- `app/api/runtime/sessions.py:7` 导入 `feedback_store`。
- `app/api/runtime/sessions.py:8` 从 `runtime_core` 导入 `INDEX_DIR`、`state_manager`、`transcript_store`。
- `app/api/runtime/sessions.py:9` 到 `app/api/runtime/sessions.py:17` 导入了一组核心服务类。
- `app/api/runtime/sessions.py:34` 到 `app/api/runtime/sessions.py:47` 在 API 模块里手动组装 `TurnProcessor`。
- `app/api/runtime/sessions.py:50` 到 `app/api/runtime/sessions.py:137` 直接调用 state、transcript、feedback stores。

影响：
- API 层现在不仅是 HTTP 适配器，也承担一部分 dependency wiring。
- 后续如果要复用 `TurnProcessor` 到 CLI、worker 或其他入口，需要复制这段组装逻辑。
- feedback 提交、transcript 操作、state patch 仍然和具体 store 单例绑定。

建议：
- 新增计划内的 runtime assembly 入口，而不是新增业务 facade。候选位置可以是 `runtime_core` 的工厂函数或 `runtime_infrastructure.runtime` 提供的 wiring 对象。
- API 只持有一个已经组装好的 `RuntimeApp`/`TurnProcessor`/store contract，不知道具体 provider 和 store 类。
- 反馈提交可以通过 `FeedbackSink` 契约注入，缺省实现由 `quality_feedback_loop` 提供。

优先级：已完成当前阶段收口。后续关注 application service 拆分粒度。

### 4. `runtime_core.__init__` 暴露基础设施单例和路径常量的问题已清理

状态：
- `runtime_core.__init__` 现在只 re-export 核心类型和契约。
- `state_manager`、`transcript_store`、`INDEX_DIR` 不再从 `runtime_core` public API 暴露。

历史审计记录如下：

证据：
- `app/runtime_core/__init__.py:2` 从 `runtime_infrastructure.runtime` 重新导出 `state_manager`、`transcript_store`。
- `app/runtime_core/__init__.py:3` 从 `settings` 重新导出 `INDEX_DIR`。
- `app/runtime_core/__init__.py:5` 把这些对象放进 `__all__`。

影响：
- 表面上 API 没有直接依赖基础设施，但 `runtime_core` 的 public API 里仍混入了基础设施对象。
- 未来其他调用方可能误以为这些单例是核心模块的一部分，进一步固化耦合。

建议：
- `runtime_core.__init__` 最终只暴露核心类型，例如 `TurnProcessor` 和核心 DTO。
- 基础设施单例放在应用 wiring 层，不从核心包 re-export。

优先级：已完成。

### 5. `quality_feedback_loop` 与治理层直接复用已完成 release gate 解耦

状态：
- `ReleaseGateService` 已改为纯判定器，不再导入 `IntentConfigValidator`、`IntentQualityReviewService` 或 `IntentConfigLoader`。
- `ReleaseGateService.evaluate(...)` 现在接收 `validation`、`quality_review`、`eval_report`、`candidate_intent` 等事实输入。
- 默认 release gate 的 config loading、validation、quality review 组合逻辑已移到 `app/ops_application.py`。
- ops API route 的 CSV 导入导出、slot quality、confusion matrix、recommendation 和 experiment compare 操作也已收口到 `app/ops_application.py`。
- 验证命令 `rg -n "^(from|import) app\\.(intent_ops_governance|runtime_infrastructure|runtime_core)" app/quality_feedback_loop` 已无结果。

剩余边界：
- `app/ops_application.py` 已拆为 `OpsGovernanceApplication` 与 `OpsFeedbackApplication`，由 `OpsApplication` façade 委托；后续重点是防止职责回流到 façade。
- `app/api/ops/admin.py` 现在应保持 HTTP adapter-only；新增 `tests/test_architecture_boundaries.py` 防止它重新直接导入治理、反馈、基础设施或旧 `app.services`。
- 其他 feedback-loop 服务目前没有直接依赖治理层；下一阶段重点转向治理层自身的 `IntentCatalog` / `IntentRepository` 契约。

历史审计记录如下：

证据：
- `app/quality_feedback_loop/release_gate_service.py:3` 直接导入 `IntentConfigValidator`。
- `app/quality_feedback_loop/release_gate_service.py:4` 直接导入 `IntentQualityReviewService`。
- `app/quality_feedback_loop/release_gate_service.py:5` 直接导入 `IntentConfigLoader`。
- `app/quality_feedback_loop/release_gate_service.py:24` 在 feedback/release gate 内部直接加载 intent config。
- `app/quality_feedback_loop/release_gate_service.py:25` 直接调用治理层 validator。
- `app/quality_feedback_loop/release_gate_service.py:30` 直接调用治理层 quality review。

影响：
- `quality_feedback_loop` 不能只作为反馈分析模块独立存在，它会拉入治理层和基础设施 loader。
- release gate 的职责有些混合：既做 gate 判定，又自己发起配置加载和治理审核。

建议：
- `ReleaseGateService.evaluate(...)` 优先接收 `validation`、`quality_review`、`eval_report`、`candidate_intent` 等已经计算好的输入。
- 需要默认组装时，由 API 或应用 service 组合 validator、quality review、release gate。
- 长期可把 release gate 定义为纯判定器：输入事实，输出 passed/blocked 和 reasons。

优先级：已完成 release gate 解耦。

### 6. `intent_ops_governance` 直接依赖配置 loader 已完成第一轮契约解耦

状态：
- 已新增 `app/intent_ops_governance/contracts.py`，定义治理层自己的 `IntentCatalog` 协议。
- `IntentQualityReviewService`、`IntentSimilarityExplorerService`、`IntentAuthoringAssistantService`、`IntentEditorService` 已改为构造注入 catalog。
- `app/ops_application.py` 作为 ops composition root，负责把 `IntentConfigLoader` 这个 JSON 实现注入治理服务。
- `app/api/ops/admin.py` 已把 review、list、draft、similarity、editor draft、CSV、slot quality、confusion matrix、recommendation、experiment compare 和 release gate 操作委托给 `ops_application`。
- 已新增 `tests/test_ops_application_wiring.py`，验证治理/反馈子服务可替换注入且 `OpsApplication` façade 仅做委托。
- 验证命令 `rg -n "^(from|import) app\\.(runtime_infrastructure|runtime_core|quality_feedback_loop)" app/intent_ops_governance` 已无结果。
- 已新增测试证明治理服务可以使用 fake catalog，不需要真实 JSON loader。

剩余边界：
- 当前 `IntentCatalog` 只要求 `load()`，与现有 `IntentConfigLoader` 形状一致。后续如果治理域需要写入、版本化或按 id 查询，可以演进为更明确的 `IntentRepository`，但不应在还没有写入语义前过早发明大仓储接口。
- `ops` 组装层已按治理/反馈职责拆分；后续只在职责继续增长时再做更细 service surface 拆分。

历史审计记录如下：

证据：
- `app/intent_ops_governance/authoring/intent_editor_service.py:4` 直接导入 `IntentConfigLoader`。
- `app/intent_ops_governance/authoring/intent_editor_service.py:15` 直接加载 intents。
- `app/intent_ops_governance/review/intent_quality_review_service.py:4` 直接导入 `IntentConfigLoader`。
- `app/intent_ops_governance/review/intent_similarity_explorer_service.py:6` 直接导入 `IntentConfigLoader`。

影响：
- 治理层当前默认绑定 JSON 配置文件读取方式。
- 如果后续 intent 来源改为数据库、远端配置中心或版本化仓库，多个治理服务都要改。

建议：
- 定义 `IntentRepository` 或 `IntentCatalog` 契约，至少包含 `list_intents()`、`get_intent(intent_id)`。
- `runtime_infrastructure.config.intent_config_loader` 作为该契约的 JSON 实现。
- 治理服务依赖契约，不依赖文件 loader。

优先级：已完成第一轮。后续只在写入、版本化或远端配置来源需求明确后扩展 repository 语义。

### 7. `app/settings.py` 同时承载运行配置和目录常量

证据：
- `app/settings.py` 同时定义 `settings = Settings()` 和 `APP_DIR`、`PROJECT_ROOT`、`CONFIG_DIR`、`DATA_DIR`、`INDEX_DIR`、`VERSIONS_DIR`。
- `app/runtime_core/turn_processor.py:8` 使用 `INDEX_DIR`。
- `app/runtime_infrastructure/config/intent_config_loader.py:5` 使用 `CONFIG_DIR`。
- `app/runtime_infrastructure/config/intent_index_builder.py:8` 使用 `INDEX_DIR`、`VERSIONS_DIR`。
- `app/intent_ops_governance/review/intent_config_validator.py:5` 使用 `CONFIG_DIR`。

影响：
- 这是当前为了严格匹配迁移计划、删除计划外 `paths.py` 后的合理折中。
- 但长期看，所有层都从同一个 settings 模块拿路径，会让包级独立性变弱。

建议：
- 短期保持，因为它符合原始迁移计划且测试已通过。
- 长期如果要做包级拆分，可以把路径作为构造参数传入各层，或者在应用 wiring 层统一创建配置对象。
- 不建议为了路径常量立即新增计划外目录；应在下一份设计计划中明确后再动。

优先级：低到中。它是可管理的耦合，不是当前最大风险。

### 8. 兼容层 `app/services/*` 已清理

状态：
- 2026-05-20 已执行 Phase 8 的 `app/services/*` shim 清理。
- 当前代码应继续禁止新增 `app.services` import。

影响：
- 旧 service 边界不再作为 Python package 暴露，新代码会自然使用四层目录。
- 这降低了团队继续沿用旧路径的概率。

后续建议：
- 保持 `rg -n "from app\\.services|import app\\.services|app\\.services" app tests scripts` 为零结果。
- 如需保留历史 API 兼容，应只保留 `app/api/admin.py` 和 `app/api/sessions.py` 这类明确 shim，不再恢复 `app/services`。

优先级：已完成。后续重点转向 Phase 9 的核心依赖契约。

历史审计记录如下：

证据：
- `app/services/*` 文件目前是纯 re-export shim。
- `app/services/runtime.py:1` 仍从 `quality_feedback_loop` 取 `feedback_store`。
- `app/services/runtime.py:2` 仍从 `runtime_infrastructure.runtime` 取 state/transcript stores。

影响：
- 这不再是业务逻辑耦合，但它让旧路径仍可被新代码误用。
- 如果不清理，团队成员可能继续从 `app.services` 导入，导致四层边界在后续代码中变模糊。

建议：
- 进入 Phase 8 后删除或限制这些 shim。
- 删除前先用 `rg` 确认 `app/tests/scripts` 中没有旧导入。
- 如果需要保留一小段兼容窗口，至少在 review 规则中禁止新增 `app.services` import。

优先级：已完成。

## 建议的后续改造顺序

### Step 1: 抽出核心依赖契约

目标：
- `TurnProcessor` 不再直接 import loader、builder、runtime 单例或路径常量。

建议动作：
- 定义 `IntentCatalog`、`ConversationStateStore`、`TranscriptStore`、`IntentIndexProvider` 等轻量协议。
- `TurnProcessor` 构造函数接收这些协议对象。
- 保持 API response contract 不变。

收益：
- `runtime_core` 可以在纯内存测试中独立运行。
- 基础设施替换不会触碰核心业务编排。

### Step 2: 把 provider/store 实例化移出核心服务

目标：
- `VectorRecallService` 和 `RerankingService` 不直接创建或获取具体 provider/store。

建议动作：
- embedding provider、reranker provider、vector store 从外部注入。
- 基础设施层负责创建默认实现。

收益：
- 核心召回和重排逻辑可单测、可替换、可迁移。
- provider 故障隔离更清楚。

### Step 3: 让 release gate 变成纯判定器

目标：
- `quality_feedback_loop` 不直接调用治理层实现和 config loader。

建议动作：
- API 或应用 wiring 先计算 validation、quality review、eval report。
- `ReleaseGateService` 只接收这些事实并输出 gate 结果。

收益：
- 反馈层可以独立部署或关闭。
- 发布判断逻辑更透明，测试输入更小。

### Step 4: 引入 Intent Repository/Catalog 契约

目标：
- 治理层和核心层不直接绑定 JSON loader。

建议动作：
- `IntentConfigLoader` 成为 `IntentCatalog` 的一个实现。
- 治理服务通过构造函数接收 catalog。

收益：
- 后续迁移数据库、配置中心或版本化配置仓库时，业务服务不用大改。

### Step 5: Phase 8 清理兼容 shim

目标：
- 移除 `app/services` 旧入口，阻止旧边界继续扩散。

当前状态：
- 已确认旧导入为零结果。
- 已删除 `app/services` shim。
- 后续应在 review 或静态检查中继续禁止新增 `app.services` import。

收益：
- 团队会自然沿着四层目录写新代码。
- 架构边界不再只存在于文档里。

## 不建议立即做的事

1. 不建议为了“彻底独立”立刻把四层拆成四个服务。当前系统规模还不需要引入网络边界和运维复杂度。
2. 不建议新增 `admin_facade.py` 这类计划外 facade 来掩盖依赖。facade 只有在能稳定表达业务契约时才值得加。
3. 不建议把所有共享对象都塞进 `settings` 或 `schemas`。共享越多，包边界越难保持。
4. 不建议把 `runtime_infrastructure` 设计成和 `runtime_core` 完全对等的业务层。它更适合做核心链路的可替换实现层。

## 推荐的最终依赖形态

```text
api
  -> runtime_core contracts / application wiring
  -> intent_ops_governance services
  -> quality_feedback_loop services

runtime_core
  -> contracts only

runtime_infrastructure
  -> implements contracts
  -> depends on settings, providers, stores, config files

intent_ops_governance
  -> contracts such as IntentCatalog
  -> no online turn-processing dependency

quality_feedback_loop
  -> feedback/event/eval inputs
  -> no direct runtime_core dependency
  -> no direct governance implementation dependency unless explicitly composed by API/app wiring
```

一句话版本：

`runtime_core` 应该像“发动机控制逻辑”，`runtime_infrastructure` 提供油、电、传感器实现，`intent_ops_governance` 负责维护规则和上线准入，`quality_feedback_loop` 负责观察结果并提出改进。它们可以协作，但不要把彼此的内部零件焊死在一起。

## 当前优先级清单

| 优先级 | 耦合点 | 推荐动作 |
| :--- | :--- | :--- |
| Done | `TurnProcessor` 直接依赖 loader/builder/store/path | 已抽契约并注入；status、keyword、vector 召回依赖均已移出核心，默认路径装配收口到 `RuntimeApplication` |
| Done | `VectorRecallService` / `RerankingService` 直接绑定 provider/store/loader | 已改为 provider、store、catalog 外部注入 |
| Done | `ReleaseGateService` 直接复用治理层和 loader | 已改成纯判定器，默认组合移到 ops application |
| Done | API 负责过多运行时组装 | 默认 wiring 和 store 操作 surface 已收口到 `RuntimeApplication` |
| Done | 治理层直接依赖 JSON loader | 已引入治理层 `IntentCatalog` 契约，并由 ops application 注入 JSON loader 实现 |
| Done | `runtime_core.__init__` re-export 基础设施对象 | 已仅暴露核心类型和契约 |
| Done | `app/services` shim 仍存在 | Phase 8 已删除，后续禁止新增 `app.services` import |
| P3 | `settings.py` 同时承载配置和路径 | 下个计划中决定是否引入显式 runtime config |

补充验证记录（2026-05-20）：
- 全量回归长尾主要来自 `tests/test_p0_5_delivery.py` 子进程评估脚本受环境 provider 选择影响。
- 已在该测试中显式隔离外部 provider（强制 fallback + timeout），使验证更稳定且不依赖本机 API key / 网络状态。
- 已在 `tests/test_architecture_boundaries.py` 增加四层依赖守卫：自动扫描 `runtime_core`、`runtime_infrastructure`、`intent_ops_governance`、`quality_feedback_loop` 的 import，阻止跨层反向依赖回流。
- 已新增 `/admin/intent-recommendations/from-feedback` 入口和对应测试，支持从反馈记录直接产出治理建议，形成“反馈输入 -> 治理动作建议”可验证闭环。

## 验收标准

完成下一阶段可剥离改造后，至少应该满足：

1. `rg -n "runtime_infrastructure" app/runtime_core` 不再出现具体实现导入，或只出现类型检查/契约允许的导入。
2. `runtime_core` 单元测试可以用内存 fake stores、fake catalog、fake providers 跑完主流程。
3. `quality_feedback_loop` 的 release gate 测试不需要真实 config loader。
4. `intent_ops_governance` 的 review/editor 测试可以替换 intent catalog。
5. `api/runtime/sessions.py` 不再手动组装一长串核心服务类。
6. 新代码不再从 `app.services` 导入。
