# 系统流程与进展总览图 (2026-05-19)

## 一图看懂

状态图例：
- `✅ 已完成`：功能已落地，且已纳入当前可运行链路/测试基线
- `🟡 可用但不完善`：已经能用，但还有迁移、健壮性或质量收尾项
- `⭕ 未完成`：计划里有方向，当前没有完整落地能力

当前项目总览：
- 主计划阶段完成度：`P0-0 ~ P1-C = 9/9 完成`
- 代码/测试基线：`47 passed, 2 warnings`
- 当前最主要遗留：`P2 正式计划未定义`、`12 个治理问题未闭环`、`1 个 eval 混淆样例待优化`

```mermaid
flowchart LR
    classDef done fill:#d9f7e8,stroke:#1f7a4c,color:#114d2c,stroke-width:1px;
    classDef partial fill:#fff3cd,stroke:#a16b00,color:#6a4500,stroke-width:1px;
    classDef todo fill:#fde2e2,stroke:#b42318,color:#7a271a,stroke-width:1px;
    classDef neutral fill:#eef2f7,stroke:#667085,color:#344054,stroke-width:1px;

    U["客户/客服对话输入"]:::neutral
    UI["前端 Demo UI<br/>frontend/index.html<br/>✅"]:::done
    AUI["管理端 UI<br/>frontend/admin.html<br/>✅"]:::done

    subgraph API["API 层"]
      SAPI["sessions API<br/>app/api/sessions.py<br/>✅"]:::done
      AAPI["admin API<br/>app/api/admin.py<br/>✅"]:::done
    end

    subgraph CORE["核心识别主链路"]
      TS["TranscriptStore<br/>transcript_store.py<br/>✅"]:::done
      SM["ConversationStateManager<br/>state_manager.py<br/>✅"]:::done
      CB["ContextBuilder<br/>context_builder.py<br/>✅"]:::done
      KR["KeywordRecallService<br/>keyword_recall.py<br/>✅"]:::done
      VR["VectorRecallService<br/>vector_recall.py<br/>🟡"]:::partial
      CM["CandidateMerger<br/>candidate_merger.py<br/>✅"]:::done
      RR["RerankingService<br/>reranking_service.py<br/>🟡"]:::partial
      ID["IntentDecisionLite<br/>intent_decision_lite.py<br/>✅"]:::done
      SE["SlotExtractor<br/>slot_extractor.py<br/>✅"]:::done
      AG["AgentAssistGenerator<br/>agent_assist_generator.py<br/>✅"]:::done
      DT["DebugTraceCollector<br/>debug_trace_collector.py<br/>✅"]:::done
    end

    subgraph CONFIG["配置 / 索引 / 运行基础"]
      ICL["IntentConfigLoader<br/>intent_config_loader.py<br/>✅"]:::done
      ICV["IntentConfigValidator<br/>intent_config_validator.py<br/>✅"]:::done
      IIB["IntentIndexBuilder<br/>intent_index_builder.py<br/>✅"]:::done
      MP["ModelProvider<br/>model_provider.py<br/>🟡"]:::partial
      SV["SqliteVecStore<br/>sqlite_vec_store.py<br/>🟡"]:::partial
      RT["runtime.py<br/>单例运行容器<br/>✅"]:::done
    end

    subgraph GOV["治理 / 运营增强链路"]
      FS["FeedbackStore<br/>feedback_store.py<br/>✅"]:::done
      IQR["IntentQualityReviewService<br/>intent_quality_review_service.py<br/>✅"]:::done
      ISS["IntentSimilarityService<br/>intent_similarity_service.py<br/>✅"]:::done
      IASE["IntentAuthoringAssistantService<br/>intent_authoring_assistant_service.py<br/>✅"]:::done
      ISEX["IntentSimilarityExplorerService<br/>intent_similarity_explorer_service.py<br/>✅"]:::done
      CMS["ConfusionMatrixService<br/>confusion_matrix_service.py<br/>✅"]:::done
      RGS["ReleaseGateService<br/>release_gate_service.py<br/>✅"]:::done
      IES["IntentEditorService<br/>intent_editor_service.py<br/>✅"]:::done
      CSV["CsvExchangeService<br/>csv_exchange_service.py<br/>✅"]:::done
      SQR["SlotQualityReviewService<br/>slot_quality_review_service.py<br/>✅"]:::done
      IRS["IntentRecommendationService<br/>intent_recommendation_service.py<br/>✅"]:::done
      MES["ModelExperimentService<br/>model_experiment_service.py<br/>✅"]:::done
    end

    subgraph FUTURE["下一阶段 / 未完成能力"]
      GCP["GCP Embedding/Reranker Provider<br/>model_provider.py 中仍为 placeholder<br/>⭕"]:::todo
      P2["P2 正式执行计划与部署化路线<br/>当前无正式计划文档<br/>⭕"]:::todo
      GOV2["Section 12 剩余治理闭环<br/>owner / scope / feedback policy<br/>⭕"]:::todo
    end

    U --> UI --> SAPI
    U --> AUI --> AAPI

    SAPI --> RT
    RT --> TS
    RT --> SM
    RT --> FS

    SAPI --> CB
    SAPI --> KR
    SAPI --> VR
    SAPI --> CM
    SAPI --> RR
    SAPI --> SE
    SAPI --> ID
    SAPI --> AG
    SAPI --> DT

    ICL --> ICV
    ICL --> IIB
    IIB --> KR
    IIB --> VR
    MP --> VR
    MP --> RR
    SV --> VR

    AAPI --> IQR
    AAPI --> IASE
    AAPI --> ISEX
    AAPI --> CMS
    AAPI --> RGS
    AAPI --> IES
    AAPI --> CSV
    AAPI --> SQR
    AAPI --> IRS
    AAPI --> MES
    AAPI --> ICL
```

## 分层理解

### 1. 运行主链路

```mermaid
flowchart TD
    classDef done fill:#d9f7e8,stroke:#1f7a4c,color:#114d2c,stroke-width:1px;
    classDef partial fill:#fff3cd,stroke:#a16b00,color:#6a4500,stroke-width:1px;

    A["输入一轮对话"]:::done
    B["保存 transcript<br/>TranscriptStore"]:::done
    C["读取/更新会话状态<br/>ConversationStateManager"]:::done
    D["构造 query_text<br/>ContextBuilder"]:::done
    E["关键词召回<br/>KeywordRecallService"]:::done
    F["向量召回<br/>VectorRecallService + SqliteVecStore + ModelProvider"]:::partial
    G["候选合并<br/>CandidateMerger"]:::done
    H["精排<br/>RerankingService + ModelProvider"]:::partial
    I["主意图决策<br/>IntentDecisionLite"]:::done
    J["槽位抽取<br/>SlotExtractor"]:::done
    K["坐席辅助输出<br/>AgentAssistGenerator"]:::done
    L["调试解释输出<br/>DebugTraceCollector"]:::done
    M["返回前端展示"]:::done

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L --> M
```

说明：
- 这条链路已经完整跑通，并且是当前系统最成熟的部分。
- `VectorRecallService` 和 `RerankingService` 之所以标 `🟡`，不是不能用，而是它们已经进入真实 provider / 向量库阶段，但仍有迁移与质量优化余量。

### 2. 治理增强链路

```mermaid
flowchart TD
    classDef done fill:#d9f7e8,stroke:#1f7a4c,color:#114d2c,stroke-width:1px;
    classDef todo fill:#fde2e2,stroke:#b42318,color:#7a271a,stroke-width:1px;

    A["管理端输入 / 分析请求"]:::done
    B["IntentQualityReviewService"]:::done
    C["IntentSimilarityService / Explorer"]:::done
    D["ConfusionMatrixService"]:::done
    E["ReleaseGateService"]:::done
    F["IntentEditorService"]:::done
    G["CsvExchangeService"]:::done
    H["SlotQualityReviewService"]:::done
    I["IntentRecommendationService"]:::done
    J["ModelExperimentService"]:::done
    K["治理决策闭环 / owner 确认 / P2 立项"]:::todo

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    B --> K
    C --> K
    D --> K
    E --> K
```

说明：
- 代码层治理能力其实已经很完整。
- 真正还没闭环的是“治理流程本身”，也就是谁拍板、什么时候确认、P2 怎么立项，这部分不是 service 缺失，而是项目治理未收口。

## Service 完成度热力表

| 层级 | Service | 当前状态 | 判断 |
| :--- | :--- | :--- | :--- |
| 会话基础 | `transcript_store.py` | ✅ 已完成 | 已进入主链路，测试覆盖 |
| 会话基础 | `state_manager.py` | ✅ 已完成 | 已进入主链路，测试覆盖 |
| 会话基础 | `feedback_store.py` | ✅ 已完成 | 可保存反馈，已挂到 API |
| 配置治理 | `intent_config_loader.py` | ✅ 已完成 | 配置加载稳定 |
| 配置治理 | `intent_config_validator.py` | ✅ 已完成 | 校验脚本与流程可用 |
| 索引构建 | `intent_index_builder.py` | ✅ 已完成 | 可成功重建索引 |
| 核心理解 | `context_builder.py` | ✅ 已完成 | 已纳入 turn pipeline |
| 核心理解 | `keyword_recall.py` | ✅ 已完成 | 当前稳定主力召回之一 |
| 核心理解 | `vector_recall.py` | 🟡 可用但不完善 | 已可用，但依赖 provider/向量库质量继续优化 |
| 核心理解 | `candidate_merger.py` | ✅ 已完成 | 已稳定接入主链路 |
| 核心理解 | `reranking_service.py` | 🟡 可用但不完善 | 已可用，但真实 provider 异常/空分数场景仍需继续加固 |
| 核心理解 | `intent_decision_lite.py` | ✅ 已完成 | 已稳定输出主意图 |
| 核心理解 | `slot_extractor.py` | ✅ 已完成 | 当前评估 `slot_accuracy=1.0` |
| 坐席辅助 | `agent_assist_generator.py` | ✅ 已完成 | 已生成推荐下一问与提示 |
| 可解释性 | `debug_trace_collector.py` | ✅ 已完成 | 已输出 debug 面板 |
| Provider 抽象 | `model_provider.py` | 🟡 可用但不完善 | Fallback/OpenRouter 可用，GCP 仍是 placeholder |
| 向量存储 | `sqlite_vec_store.py` | 🟡 可用但不完善 | 本地 `sqlite-vec` 已跑通，但还不是最终部署治理形态 |
| 运行容器 | `runtime.py` | ✅ 已完成 | 单例运行容器已接线 |
| 治理服务 | `intent_quality_review_service.py` | ✅ 已完成 | 已暴露 admin API |
| 治理服务 | `intent_similarity_service.py` | ✅ 已完成 | 已用于相似度分析 |
| 治理服务 | `intent_similarity_explorer_service.py` | ✅ 已完成 | 已暴露 admin API |
| 治理服务 | `intent_authoring_assistant_service.py` | ✅ 已完成 | 已暴露 admin API |
| 治理服务 | `confusion_matrix_service.py` | ✅ 已完成 | 已用于评估分析 |
| 治理服务 | `release_gate_service.py` | ✅ 已完成 | 已具备 release gate 判定 |
| 治理服务 | `intent_editor_service.py` | ✅ 已完成 | 已有编辑草稿能力 |
| 治理服务 | `csv_exchange_service.py` | ✅ 已完成 | 已支持导入导出 |
| 治理服务 | `slot_quality_review_service.py` | ✅ 已完成 | 已支持槽位质量审查 |
| 治理服务 | `intent_recommendation_service.py` | ✅ 已完成 | 已支持推荐建议生成 |
| 治理服务 | `model_experiment_service.py` | ✅ 已完成 | 已支持实验对比 |
| 下一阶段能力 | `GCPEmbeddingProvider / GCPRerankerProvider` | ⭕ 未完成 | 当前仅 placeholder，未形成真实生产能力 |
| 下一阶段能力 | `P2 execution / deployment planning` | ⭕ 未完成 | 目前没有正式计划文档或对应执行服务 |
| 下一阶段能力 | `Section 12 governance closure` | ⭕ 未完成 | 剩余 12 个治理问题待书面确认 |

## 目前最适合对外表达的项目状态

如果你要用一句话对外讲当前项目进展，最准确的表达是：

> 当前系统的“可演示、可测试、可治理”的核心产品能力已经完成，主链路和治理服务基本齐备；现在的主要遗留不在功能开发本身，而在下一阶段计划定义、治理事项闭环，以及少量识别质量优化。

## 推荐你在汇报时重点强调的 3 个颜色块

- `绿色`：`P0-0 ~ P1-C` 已完成，系统已经不是原型草稿，而是完整可跑的 MVP0+ / P1 基线。
- `黄色`：provider abstraction、vector recall、reranking 已可用，但还处在“能跑且值得继续打磨”的阶段。
- `红色`：真正未完成的是 `P2` 正式规划、GCP provider 实装、以及剩余治理闭环，不是主链路缺失。
