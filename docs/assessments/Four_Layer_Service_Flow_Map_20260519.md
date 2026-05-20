# 四类系统分层服务串联图 (2026-05-19)

## 设计目标

这份图不再按 `P0 / P1 / P2` 展示，而是完全按更贴近系统真实结构的 4 类来表达：

1. `Runtime Core`
2. `Runtime Infrastructure`
3. `Intent Ops & Governance`
4. `Quality Feedback Loop`

阅读方式建议：
- 先看“总览图”，理解四层之间的关系
- 再看每一层自己的“内部串联图”，理解每组 service 是怎么协作的

---

## 总览图

```mermaid
flowchart LR
    classDef core fill:#d9f7e8,stroke:#1f7a4c,color:#114d2c,stroke-width:1px;
    classDef infra fill:#e7f0ff,stroke:#175cd3,color:#123266,stroke-width:1px;
    classDef ops fill:#fff3cd,stroke:#a16b00,color:#6a4500,stroke-width:1px;
    classDef loop fill:#fde2e2,stroke:#b42318,color:#7a271a,stroke-width:1px;
    classDef neutral fill:#f2f4f7,stroke:#667085,color:#344054,stroke-width:1px;

    USER["客服/客户对话"]:::neutral
    BIZ["业务运营 / QA / 配置维护"]:::neutral

    subgraph RC["1. Runtime Core"]
      RC1["sessions API"]:::core
      RC2["transcript_store"]:::core
      RC3["state_manager"]:::core
      RC4["context_builder"]:::core
      RC5["keyword_recall"]:::core
      RC6["vector_recall"]:::core
      RC7["candidate_merger"]:::core
      RC8["reranking_service"]:::core
      RC9["intent_decision_lite"]:::core
      RC10["slot_extractor"]:::core
      RC11["agent_assist_generator"]:::core
      RC12["debug_trace_collector"]:::core
    end

    subgraph RI["2. Runtime Infrastructure"]
      RI1["intent_config_loader"]:::infra
      RI2["intent_index_builder"]:::infra
      RI3["model_provider"]:::infra
      RI4["sqlite_vec_store"]:::infra
    end

    subgraph IOG["3. Intent Ops & Governance"]
      IOG1["admin API"]:::ops
      IOG2["intent_config_validator"]:::ops
      IOG3["intent_quality_review_service"]:::ops
      IOG4["intent_authoring_assistant_service"]:::ops
      IOG5["intent_editor_service"]:::ops
      IOG6["csv_exchange_service"]:::ops
      IOG7["intent_similarity_service"]:::ops
      IOG8["intent_similarity_explorer_service"]:::ops
      IOG9["slot_quality_review_service"]:::ops
      IOG10["release_gate_service"]:::ops
    end

    subgraph QFL["4. Quality Feedback Loop"]
      Q1["feedback_store"]:::loop
      Q2["confusion_matrix_service"]:::loop
      Q3["intent_recommendation_service"]:::loop
    end

    USER --> RC1
    BIZ --> IOG1
    RC1 --> RC2 --> RC4
    RC1 --> RC3
    RC4 --> RC5 --> RC7
    RC4 --> RC6 --> RC7
    RC7 --> RC8 --> RC9 --> RC10 --> RC11 --> RC12
    RC9 --> RC3

    RI1 --> RC5
    RI1 --> RC8
    RI2 --> RC5
    RI2 --> RC6
    RI3 --> RC6
    RI3 --> RC8
    RI4 --> RC6

    IOG1 --> IOG2
    IOG1 --> IOG3
    IOG1 --> IOG4
    IOG1 --> IOG5
    IOG1 --> IOG6
    IOG1 --> IOG7
    IOG1 --> IOG8
    IOG1 --> IOG9
    IOG1 --> IOG10
    IOG2 --> RI2
    IOG5 --> RI2
    IOG6 --> RI2

    RC1 --> Q1
    Q1 --> Q2 --> Q3
    Q2 --> IOG10
    Q3 --> IOG5
    Q3 --> IOG4
```

一句话理解：
- `Runtime Core` 负责“每次线上请求怎么跑完”
- `Runtime Infrastructure` 负责“核心链路拿什么配置、模型和索引来跑”
- `Intent Ops & Governance` 负责“人怎么维护意图、审核意图、决定能不能发布”
- `Quality Feedback Loop` 负责“线上问题怎么沉淀成后续优化动作”

---

## 1. Runtime Core 串联图

这是生产运行时最核心、最直接的主链路。

```mermaid
flowchart TD
    classDef core fill:#d9f7e8,stroke:#1f7a4c,color:#114d2c,stroke-width:1px;
    classDef note fill:#f2f4f7,stroke:#667085,color:#344054,stroke-width:1px;

    A["/sessions/{id}/turns"]:::core
    B["state_manager<br/>读取当前会话状态"]:::core
    C["transcript_store<br/>追加本轮对话"]:::core
    D["context_builder<br/>构造 query_text"]:::core
    E["keyword_recall<br/>关键词召回候选"]:::core
    F["vector_recall<br/>向量召回候选"]:::core
    G["candidate_merger<br/>合并候选"]:::core
    H["reranking_service<br/>对候选重排"]:::core
    I["slot_extractor<br/>抽取槽位"]:::core
    J["intent_decision_lite<br/>确定主意图"]:::core
    K["state_manager<br/>回写新状态"]:::core
    L["agent_assist_generator<br/>生成下一问/提示"]:::core
    M["debug_trace_collector<br/>生成解释信息"]:::core
    N["返回 conversation_state + assist + debug"]:::note

    A --> B
    A --> C
    C --> D
    B --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> J
    B --> I
    A --> I
    I --> J
    J --> K
    K --> L
    E --> M
    F --> M
    G --> M
    H --> M
    J --> M
    L --> N
    M --> N
    K --> N
```

最容易记住的理解方式：
- 前半段是在“找候选”
- 中间是在“做决策”
- 后半段是在“给结果、给解释、回写状态”

---

## 2. Runtime Infrastructure 串联图

这层不是每次请求都直接看到，但它是 Runtime Core 的供给层。

```mermaid
flowchart TD
    classDef infra fill:#e7f0ff,stroke:#175cd3,color:#123266,stroke-width:1px;
    classDef core fill:#d9f7e8,stroke:#1f7a4c,color:#114d2c,stroke-width:1px;
    classDef note fill:#f2f4f7,stroke:#667085,color:#344054,stroke-width:1px;

    A["intent_config_loader<br/>加载 intents.json"]:::infra
    B["intent_index_builder<br/>构建 keyword / vector index"]:::infra
    C["model_provider<br/>提供 embedding / reranker provider"]:::infra
    D["sqlite_vec_store<br/>管理 sqlite-vec 检索"]:::infra

    E["keyword_recall"]:::core
    F["vector_recall"]:::core
    G["reranking_service"]:::core
    H["intent_decision_lite / assist"]:::core

    I["配置变更 / 导入新增意图"]:::note
    J["索引重建"]:::note

    I --> A
    A --> B
    B --> J
    J --> E
    J --> F
    A --> H
    C --> F
    C --> G
    D --> F
```

这张图的重点是：
- `intent_config_loader` 是配置源头
- `intent_index_builder` 把配置变成线上召回能直接使用的索引
- `model_provider` 和 `sqlite_vec_store` 给向量召回/精排提供基础能力

一句话：

> Runtime Infrastructure 决定 Runtime Core “拿什么数据、什么模型、什么索引去跑”。

---

## 3. Intent Ops & Governance 串联图

这层是“人和系统一起维护意图体系”的后台工作流。

```mermaid
flowchart TD
    classDef ops fill:#fff3cd,stroke:#a16b00,color:#6a4500,stroke-width:1px;
    classDef infra fill:#e7f0ff,stroke:#175cd3,color:#123266,stroke-width:1px;
    classDef note fill:#f2f4f7,stroke:#667085,color:#344054,stroke-width:1px;

    A["admin API / admin UI"]:::ops
    B["intent_authoring_assistant_service<br/>先生成草稿"]:::ops
    C["intent_editor_service<br/>人工补充和编辑"]:::ops
    D["intent_config_validator<br/>检查字段/结构合法性"]:::ops
    E["intent_quality_review_service<br/>检查质量、泛化、重叠风险"]:::ops
    F["intent_similarity_service"]:::ops
    G["intent_similarity_explorer_service"]:::ops
    H["slot_quality_review_service"]:::ops
    I["csv_exchange_service<br/>导入/导出"]:::ops
    J["release_gate_service<br/>决定是否可发布"]:::ops
    K["intent_index_builder<br/>重建线上索引"]:::infra
    L["进入 Runtime Core 使用"]:::note

    A --> B --> C
    A --> I --> C
    C --> D
    D --> E
    E --> F
    E --> G
    C --> H
    F --> J
    G --> J
    H --> J
    E --> J
    J --> K --> L
```

最直观的理解：
- 先“写意图”
- 再“审意图”
- 再“决定能不能上线”
- 最后“重建索引进入运行时”

也就是说，这一层并不是线上识别的一部分，而是线上识别能力背后的内容生产与发布流程。

---

## 4. Quality Feedback Loop 串联图

这层是把线上问题真正转成“后续改进动作”的闭环。

```mermaid
flowchart TD
    classDef loop fill:#fde2e2,stroke:#b42318,color:#7a271a,stroke-width:1px;
    classDef ops fill:#fff3cd,stroke:#a16b00,color:#6a4500,stroke-width:1px;
    classDef note fill:#f2f4f7,stroke:#667085,color:#344054,stroke-width:1px;

    A["线上识别结果 / 坐席看到的意图"]:::note
    B["feedback_store<br/>保存 wrong_intent / comment / correction"]:::loop
    C["confusion_matrix_service<br/>聚类哪些意图容易互相混淆"]:::loop
    D["intent_recommendation_service<br/>生成 merge / split / strengthen 建议"]:::loop
    E["intent_editor_service"]:::ops
    F["intent_authoring_assistant_service"]:::ops
    G["release_gate_service"]:::ops
    H["重新评审并发布"]:::note

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    C --> G
    E --> H
    F --> H
    G --> H
```

最关键的理解是：
- 这层不是在“识别”
- 这层是在“复盘识别结果为什么不好，然后推动改进”

一句话：

> Quality Feedback Loop 是连接“线上问题”与“意图优化动作”的桥。

---

## 5. 四层之间如何配合

如果用业务语言来讲，四层可以这样理解：

```mermaid
flowchart LR
    classDef core fill:#d9f7e8,stroke:#1f7a4c,color:#114d2c,stroke-width:1px;
    classDef infra fill:#e7f0ff,stroke:#175cd3,color:#123266,stroke-width:1px;
    classDef ops fill:#fff3cd,stroke:#a16b00,color:#6a4500,stroke-width:1px;
    classDef loop fill:#fde2e2,stroke:#b42318,color:#7a271a,stroke-width:1px;

    A["Intent Ops & Governance<br/>负责生产和审核意图内容"]:::ops
    B["Runtime Infrastructure<br/>负责把内容变成配置、索引、模型接入能力"]:::infra
    C["Runtime Core<br/>负责真正在线识别和辅助"]:::core
    D["Quality Feedback Loop<br/>负责把线上问题反哺回去"]:::loop

    A --> B --> C --> D --> A
```

这是最值得对外讲的一张闭环图：
- `Intent Ops & Governance` 负责准备内容
- `Runtime Infrastructure` 负责准备底座
- `Runtime Core` 负责线上运行
- `Quality Feedback Loop` 负责发现问题并把问题送回治理层

---

## 6. 最终建议的讲法

如果你要跟团队解释这套分类，我建议直接用下面这四句：

1. `Runtime Core` 是线上每次请求真正会跑的主链路。
2. `Runtime Infrastructure` 是主链路背后的配置、索引、模型和向量底座。
3. `Intent Ops & Governance` 是新增意图、审查意图、发布意图的后台治理流程。
4. `Quality Feedback Loop` 是把线上错误沉淀成后续优化动作的闭环机制。

---

## 7. Runtime Core 服务说明手册

这一层的判断标准是：

> 当生产环境收到一轮新的用户对话时，这些 service 会被直接或间接调用，用来完成一次完整的识别、决策、状态更新和辅助输出。

| Service | 责任 | 主要输入 | 主要输出 | 作用价值 | 技术依赖 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [app/api/sessions.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/sessions.py) | 运行时入口，组织 `/sessions`、`/state`、`/transcript`、`/turns`、`/feedback` API | HTTP 请求、`session_id`、`TurnIn` | JSON 响应，包含 `conversation_state`、`agent_assist`、`debug` | 把多个 service 编排成一条完整线上链路 | `FastAPI`、`Pydantic`、本地 runtime 单例 |
| [app/services/transcript_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/transcript_store.py) | 存储逐轮对话内容 | `session_id`、turn 字典 | recent/full transcript 列表 | 保留对话上下文，供后续 query 构造与审计使用 | Python 内存字典存储 |
| [app/services/state_manager.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/state_manager.py) | 创建会话、维护状态、递增版本号 | `session_id`、状态 patch | 最新 `conversation_state` | 让系统具备“多轮对话持续理解”能力 | Python 内存状态、深拷贝 |
| [app/services/context_builder.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/context_builder.py) | 把新消息、近期上下文、已确认事实拼成统一 `query_text` | `new_turns`、`recent_turns`、`conversation_state` | `query_text`、`query_parts` | 把结构化状态转成召回/排序可消费的查询表达 | 纯 Python 文本拼接 |
| [app/services/keyword_recall.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/keyword_recall.py) | 基于关键词、强触发词、排除词做初筛召回 | `query_text`、`keyword_index.json` | `keyword_candidates` | 低成本、可解释、稳定的第一层召回 | JSON 索引、字符串匹配 |
| [app/services/vector_recall.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/vector_recall.py) | 基于 query embedding 和向量库做语义召回 | `query_text`、embedding provider、向量库 | `vector_candidates`、`vector_status` | 补足关键词覆盖不到的语义相似召回 | embedding model、`sqlite-vec`、`model_provider` |
| [app/services/candidate_merger.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/candidate_merger.py) | 合并 keyword/vector 两路候选并计算统一 recall 分数 | keyword candidates、vector candidates、intent status | merged candidates | 把多源候选合并成统一可排序集合 | 纯 Python 规则融合 |
| [app/services/reranking_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/reranking_service.py) | 调用 reranker 对候选做精排 | merged candidates、`query_text`、intent config | `reranked_candidates`、`rerank_status` | 提升 Top-1 选择质量，缩小相近意图混淆 | reranker provider、OpenRouter `/rerank` 或 fallback provider |
| [app/services/intent_decision_lite.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_decision_lite.py) | 在当前主意图与新候选之间决定是否切换 | current state、reranked candidates、slots | `primary_intent`、`candidate_intents`、`switch_reason` | 让系统具备多轮稳定性，避免意图频繁抖动 | 纯 Python 阈值/规则决策 |
| [app/services/slot_extractor.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/slot_extractor.py) | 从当前文本中抽取业务槽位 | 当前客户文本、已有 slots | `slots_update`、`merged_slots` | 把意图识别延伸到业务事实抽取 | 规则匹配、正则表达式 |
| [app/services/agent_assist_generator.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/agent_assist_generator.py) | 生成坐席辅助结果 | `conversation_state`、intent config | `recommended_questions`、`related_knowledge_preview`、`compliance_notes` | 把识别结果转成可操作的坐席建议 | 配置驱动、无额外模型依赖 |
| [app/services/debug_trace_collector.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/debug_trace_collector.py) | 汇总 query、候选、分数、切换原因与解释 | query、keyword/vector/merged/reranked candidates、selected intent | `debug` 字典 | 让系统具备可解释性和问题定位能力 | 纯 Python 解释拼装 |

### Runtime Core 的关键技术依赖总结

- Web/API：`FastAPI`、`Pydantic`
- 会话存储：当前为进程内内存对象，尚未切到持久化存储
- 召回技术：`keyword match` + `embedding/vector recall`
- 排序技术：`reranker provider`
- 槽位抽取：当前为规则/正则方案
- 可解释性：通过 debug payload 显式回传，不依赖外部分析平台

---

## 8. Runtime Infrastructure 服务说明手册

这一层不是直接面向最终用户，而是为 Runtime Core 提供“配置、索引、模型和向量能力”。

| Service | 责任 | 主要输入 | 主要输出 | 作用价值 | 技术依赖 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [app/services/intent_config_loader.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_config_loader.py) | 加载 `intents.json` 配置 | 配置文件路径 | intent 列表 | 让识别、排序、assist、治理统一使用同一份意图配置源 | JSON 文件、文件系统 |
| [app/services/intent_index_builder.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_index_builder.py) | 从 intent 配置构建 keyword/vector/status/trigger 索引，并生成版本记录 | intent 配置、embedding provider | `keyword_index.json`、`vector_index.json`、`intent_status.json`、`strong_triggers.json`、`vector_index.sqlite`、版本记录 | 把“可编辑的配置”变成“线上高效可查的索引资产” | JSON、文件系统、embedding model、`sqlite-vec` |
| [app/services/model_provider.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/model_provider.py) | 屏蔽 embedding / reranking provider 差异 | provider 配置、API key、待编码文本或待排序文档 | embedding 向量或 rerank scores | 让系统保留 provider 可切换能力 | OpenRouter API、fallback 算法、未来 GCP provider 占位 |
| [app/services/sqlite_vec_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/sqlite_vec_store.py) | 管理本地向量表的初始化、重建和近邻检索 | 向量列表、query embedding | `search` 结果、load/rebuild 状态 | 提供本地语义检索能力，避免完全依赖远程数据库 | `SQLite`、`sqlite-vec` 扩展 |

### Runtime Infrastructure 的关键技术依赖总结

- 配置介质：`JSON` 文件
- 索引构建：本地 Python 脚本化构建
- embedding：`fallback embedding` 或 `OpenRouter embedding`
- reranking：`fallback reranker` 或 `OpenRouter reranker`
- 向量存储：`SQLite + sqlite-vec`
- provider 抽象：当前支持 fallback / OpenRouter，`GCP` 仍是 placeholder

---

## 9. Intent Ops & Governance 服务说明手册

这一层服务的核心问题不是“怎么识别”，而是“怎么把意图体系维护好，并安全地推到线上”。

| Service | 责任 | 主要输入 | 主要输出 | 作用价值 | 技术依赖 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [app/api/admin.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/api/admin.py) | 管理端统一入口，暴露 review、similarity、gate、editor、import/export、experiment 接口 | HTTP 管理请求 | 各类治理结果 JSON | 让治理和维护流程可 API 化、可前端化 | `FastAPI`、`Pydantic` |
| [app/services/intent_config_validator.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_config_validator.py) | 校验意图配置结构合法性 | intent 列表、`slot_rules.json` | `validation_passed`、`errors` | 防止明显错误配置进入系统 | JSON 配置、规则校验 |
| [app/services/intent_quality_review_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_quality_review_service.py) | 对新意图做质量评分、问题诊断和可发布判断 | `new_intent`、review options、existing intents | `quality_score`、issues、similar intents、suggestions | 把“意图评审”结构化，减少拍脑袋上线 | 本地评分规则、相似度服务 |
| [app/services/intent_authoring_assistant_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_authoring_assistant_service.py) | 根据业务描述生成一个初始意图草稿 | `business_description`、existing intents | `draft_intent` | 降低新增意图的起草成本 | 当前不依赖 LLM，依赖本地相似度比对 |
| [app/services/intent_editor_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_editor_service.py) | 保存编辑草稿并触发一次 review | intent 草稿 | `draft_intent`、`review` | 把“编辑”和“审核”串在一起，避免草稿裸奔 | `IntentQualityReviewService` |
| [app/services/csv_exchange_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/csv_exchange_service.py) | 支持 CSV 导入导出意图和 eval case | CSV 文件路径或 items 列表 | 标准化 intents / cases / items | 方便批量维护、外部协作、表格工作流 | `csv` 标准库、文件系统 |
| [app/services/intent_similarity_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_similarity_service.py) | 比较两个 intent 的重叠程度 | 两个 intent 字典 | `overlap_score`、维度细分 | 发现边界模糊、重复定义的意图 | Jaccard 相似度、token overlap |
| [app/services/intent_similarity_explorer_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_similarity_explorer_service.py) | 查某个意图与其他意图最相近的 Top-K | `intent_id`、`top_k` | `similar_intents` 列表 | 帮助人工快速发现易混意图族群 | `IntentConfigLoader`、`IntentSimilarityService` |
| [app/services/slot_quality_review_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/slot_quality_review_service.py) | 检查 required slots 是否过多、过少、未知、重复滥用 | intents、`slot_rules.json` | `issues`、`issue_count` | 防止槽位设计失控，保持可维护性 | JSON 配置、规则校验 |
| [app/services/release_gate_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/release_gate_service.py) | 综合配置校验、质量分、重叠风险、eval 指标，决定能否发布 | candidate intent、eval report、all intents、quality review | `release_gate`、`blocking_reasons` | 把发布前检查收口成明确 gate | `IntentConfigValidator`、`IntentQualityReviewService`、eval 指标 |
| [app/services/model_experiment_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/model_experiment_service.py) | 汇总不同实验方案的指标对比 | `experiment`、variants 指标字典 | 指标对比视图 | 帮助方案比较与试验评审 | 纯 Python 指标汇总 |

### Intent Ops & Governance 的关键技术依赖总结

- 治理主要依赖：规则、配置、相似度计算、评估指标
- 当前并不强依赖大语言模型
- `intent_authoring_assistant_service` 名字里虽然有 assistant，但目前是“模板化草稿 + 相似度比对”，不是 LLM 生成
- 这层以后如果增强成智能运营台，最可能新增的技术依赖才会是 LLM

---

## 10. Quality Feedback Loop 服务说明手册

这一层负责把线上问题沉淀下来，并转成可执行的优化建议。

| Service | 责任 | 主要输入 | 主要输出 | 作用价值 | 技术依赖 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [app/services/feedback_store.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/feedback_store.py) | 保存坐席反馈记录 | `session_id`、feedback payload | session 级反馈列表 | 让系统保留“线上真实纠错信号” | Python 内存字典存储 |
| [app/services/confusion_matrix_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/confusion_matrix_service.py) | 从 eval 失败或 wrong_intent 反馈中聚合混淆对 | eval records / feedback records / eval cases path | `confusion_pairs` | 找到系统最容易混淆的意图边界 | `Counter` 计数、可调用 `scripts/run_eval.py` |
| [app/services/intent_recommendation_service.py](/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/app/services/intent_recommendation_service.py) | 把混淆对和相似意图信号转成 merge/split/boundary review 建议 | `confusion_pairs`、`similar_intents` | `recommendations` | 把“发现问题”推进到“给出动作建议” | 规则推断、阈值判断 |

### Quality Feedback Loop 的关键技术依赖总结

- 反馈采集：当前为 API + 内存存储
- 质量分析：依赖 eval 输出和人工纠错反馈
- 推荐逻辑：当前为规则化决策，不依赖 LLM
- 这层未来很适合接入 BI、报表、长期存储和自动化运营任务

---

## 11. 当前技术依赖地图

为了更快看懂“每个 service 背后的技术栈”，可以把依赖归成下面几类：

| 技术类别 | 当前用途 | 相关服务 |
| :--- | :--- | :--- |
| `FastAPI / Pydantic` | 提供运行时与管理端 API | `sessions.py`、`admin.py` |
| `JSON 配置文件` | 保存 intents、slot rules、索引和版本元数据 | `intent_config_loader`、`intent_config_validator`、`intent_index_builder`、`slot_quality_review_service` |
| `内存存储` | 保存 session state、transcript、feedback | `state_manager`、`transcript_store`、`feedback_store` |
| `规则/字符串匹配` | query 构造、关键词召回、槽位抽取、意图决策、发布 gate | `context_builder`、`keyword_recall`、`slot_extractor`、`intent_decision_lite`、`release_gate_service` |
| `Embedding Model` | 构造 query / intent 语义向量 | `model_provider`、`intent_index_builder`、`vector_recall` |
| `Reranker Model` | 对候选做更精细排序 | `model_provider`、`reranking_service` |
| `SQLite + sqlite-vec` | 本地向量存储和近邻搜索 | `sqlite_vec_store`、`intent_index_builder`、`vector_recall` |
| `OpenRouter API` | 当前真实可接入的 embedding / rerank 远程 provider | `model_provider`、间接影响 `vector_recall` 和 `reranking_service` |
| `相似度规则算法` | 意图重叠分析、质量审查、相似意图探索 | `intent_similarity_service`、`intent_quality_review_service`、`intent_similarity_explorer_service` |
| `CSV / 离线脚本 / 测试` | 批量导入导出、构建索引、运行评估、验证行为 | `csv_exchange_service`、`scripts/*`、`tests/*` |

---

## 12. 一页式理解

如果要用最短的话概括这份服务说明，可以这样记：

- `Runtime Core`：真正跑线上识别和坐席辅助
- `Runtime Infrastructure`：给核心链路提供配置、索引、模型和向量能力
- `Intent Ops & Governance`：让人能安全地新增、审核、编辑、发布意图
- `Quality Feedback Loop`：把线上错误和评估结果转成后续优化动作

再进一步看技术形态：

- 最依赖模型能力的层：`Runtime Infrastructure` + `Runtime Core` 的向量召回/精排部分
- 最依赖规则与治理流程的层：`Intent Ops & Governance`
- 最适合后续做数据化、报表化、自动化的层：`Quality Feedback Loop`

这样别人一听就能马上区分：
- 哪些是线上必需
- 哪些是后台维护
- 哪些是优化闭环
