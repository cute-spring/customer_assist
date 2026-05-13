# CodeS 分阶段实现任务文档：客服意图识别 MVP0+ 与 P1 治理能力

> 适用对象：CodeS / Codex / AI IDE / 开发团队  
> 文档目标：把当前客服意图识别 MVP0+ 设计拆成清晰的阶段性实现任务，明确每批任务边界、输入输出、测试方式、验收标准，并减少 CodeS 过度自由发挥的空间。  
> 推荐执行方式：先完成 P0，再进入 P1-A、P1-B、P1-C。每一批都必须可运行、可测试、可验收。  
> 当前范围：客服意图识别与坐席辅助小工具，不是完整客服机器人。

---

# 1. 总体目标

我们要实现一个 **客服意图识别 MVP0+ 系统**。

系统输入是客服与客户的逐句对话文本。

系统输出是：

1. 当前客户可能意图；
2. 候选意图 Top-N；
3. 已确认事实；
4. 已抽取槽位；
5. 缺失槽位；
6. 推荐下一问；
7. 基础合规提示；
8. Debug 解释信息。

系统核心链路：

```text
逐句对话输入
  ↓
保存 transcript
  ↓
维护 Conversation State
  ↓
构造 query_text
  ↓
Keyword Recall
  ↓
Embedding / Vector Recall
  ↓
Candidate Merge
  ↓
Reranking
  ↓
Intent Decision Lite
  ↓
Slot Extraction
  ↓
Agent Assist
  ↓
前端展示 + Debug
```

---

# 2. 总体范围边界

## 2.1 本项目要做

| 能力 | 说明 |
|---|---|
| 多意图配置 | 使用 JSON 管理意图 |
| 意图配置校验 | 检查字段完整性、父子关系、样例数量 |
| 索引构建 | 构建 keyword index 与 vector index |
| Keyword Recall | 基于关键词或 FTS 的候选召回 |
| Vector Recall | 基于 embedding/fallback 向量的候选召回 |
| Candidate Merge | 合并 keyword/vector 候选 |
| Reranking | 对候选进行精排 |
| Intent Decision Lite | 决定当前主意图 |
| Conversation State | 增量维护状态 |
| Slot Extraction | 抽取关键业务槽位 |
| Agent Assist | 推荐下一问、合规提示、相关知识预览 |
| Debug Trace | 展示每一步为什么这样判断 |
| Web UI | 提供简单可演示页面 |
| 测试用例 | 提供 eval_cases 和单元测试 |
| P1 治理能力 | 意图质量审核、回归评估、版本管理、反馈增强等 |

---

## 2.2 本项目不做

| 不做项 | 原因 |
|---|---|
| 不接真实电话 ASR | 先验证文本链路 |
| 不接真实客服系统 | 使用本地 Demo UI |
| 不接真实银行后台 | 后台状态作为 missing_slot 或 mock |
| 不做完整 FAQ/SOP 问答 | 只做 related_knowledge_preview |
| 不自动回复客户 | 只辅助客服 |
| 不自动修改线上配置 | P1 也只做建议和审核 |
| 不做多 Agent 平台 | 避免范围失控 |
| 不做模型微调 | 使用配置、召回、rerank 先验证 |
| 不做权限系统 | MVP 阶段不纳入 |

---

# 3. 推荐技术栈

```text
Python 3.11+
FastAPI
Pydantic
SQLite
SQLite FTS5 或简单关键词打分
sentence-transformers / FlagEmbedding 可选
fallback embedding / fallback reranking 必须支持
Vanilla HTML + JS 或极简 React
pytest
```

默认必须支持 fallback 模式，保证在没有下载大模型时项目也能运行。

```bash
EMBEDDING_MODE=fallback
RERANKING_MODE=fallback
```

---

# 4. 推荐项目结构

```text
customer-assist-mvp0-plus/
  README.md
  requirements.txt
  .env.example

  app/
    __init__.py
    main.py
    schemas.py
    settings.py

    api/
      __init__.py
      sessions.py
      feedback.py
      admin.py
      quality_review.py

    services/
      __init__.py
      transcript_store.py
      state_manager.py
      context_builder.py

      intent_config_loader.py
      intent_config_validator.py
      intent_index_builder.py

      keyword_recall.py
      vector_recall.py
      candidate_merger.py
      reranking_service.py
      intent_decision_lite.py

      slot_extractor.py
      agent_assist_generator.py
      debug_trace_collector.py
      feedback_recorder.py

      intent_quality_review.py
      intent_similarity_service.py
      evaluation_service.py
      intent_versioning.py
      release_gate.py

    storage/
      __init__.py
      sqlite_store.py
      vector_store.py

    config/
      intents.json
      slot_rules.json
      assist_templates.json

  frontend/
    index.html
    app.js
    style.css

  scripts/
    validate_intents.py
    build_intent_index.py
    run_eval.py
    seed_demo_data.py

  examples/
    new_device_transfer_limit_dialogue.json
    eval_cases.json
    intent_template.json

  tests/
    test_context_builder.py
    test_candidate_merger.py
    test_intent_decision.py
    test_slot_extractor.py
    test_api_sessions.py
    test_intent_quality_review.py
    test_run_eval.py
```

---

# 5. 分阶段实施路线

## 总览

| 阶段 | 目标 | 结果 |
|---|---|---|
| P0-0 | 项目骨架 | 可启动 FastAPI + 基础目录 |
| P0-1 | 配置与状态基础 | intents.json、state、transcript 可用 |
| P0-2 | 召回与排序链路 | keyword/vector/merge/rerank 可用 |
| P0-3 | 意图决策、槽位、辅助输出 | 完整逐句分析可用 |
| P0-4 | Web UI + Debug | 可演示、可解释 |
| P0-5 | 测试与 README | 可交付、可运行、可验收 |
| P1-A | 第一批治理能力 | 意图质量审核、评估、Debug 增强、反馈增强 |
| P1-B | 第二批治理能力 | 作者助手、相似意图浏览、混淆矩阵、Release Gate |
| P1-C | 第三批增强能力 | 业务友好编辑、导入导出、模型实验对比 |

---

# 6. P0 阶段任务

---

## P0-0：项目骨架与运行基础

### 目标

建立可运行的 FastAPI 项目骨架和最小前端页面。

### 必须实现

1. `app/main.py`
2. `app/settings.py`
3. `app/schemas.py`
4. `requirements.txt`
5. `.env.example`
6. `README.md` 初版
7. `frontend/index.html`
8. `GET /health`

### API

```http
GET /health
```

Response:

```json
{
  "status": "ok",
  "service": "customer-assist-mvp0-plus"
}
```

### 测试

```bash
uvicorn app.main:app --reload
curl http://localhost:8000/health
```

期望返回：

```json
{
  "status": "ok"
}
```

### 验收标准

| 项 | 标准 |
|---|---|
| 服务可启动 | `uvicorn app.main:app --reload` 成功 |
| 健康检查可用 | `/health` 返回 ok |
| 前端可打开 | `frontend/index.html` 可访问 |
| README 初版 | 有启动说明 |

---

## P0-1：配置、Transcript、State 基础

### 目标

实现意图配置加载、配置校验、对话保存、Conversation State 管理。

### 必须实现的服务

1. Intent Config Loader
2. Intent Config Validator
3. Transcript Store
4. Conversation State Manager

---

### P0-1.1 intents.json

必须提供 `app/config/intents.json`。

至少内置以下 10 个意图：

```text
transfer_failure_general
account_transfer_restriction
risk_control_account_limit
risk_control_new_device_transfer_limit
daily_transfer_limit
account_freeze_status
mobile_banking_login_issue
mobile_banking_password_reset
transfer_record_query
transfer_recipient_issue
```

每个意图至少包含：

```json
{
  "intent_id": "string",
  "name": "string",
  "level": 2,
  "parent_intent_id": null,
  "description": "string",
  "positive_examples": ["string"],
  "negative_examples": ["string"],
  "keywords": ["string"],
  "strong_triggers": ["string"],
  "exclusion_keywords": ["string"],
  "required_slots": ["string"],
  "optional_slots": ["string"],
  "clarification_questions": [
    {
      "slot": "string",
      "question": "string"
    }
  ],
  "related_knowledge": [
    {
      "asset_id": "string",
      "title": "string",
      "type": "FAQ|SOP|ComplianceDoc|KnowledgeDoc",
      "priority": 1
    }
  ],
  "compliance_notes": ["string"],
  "risk_level": "low|medium|high",
  "display_policy": {
    "show_to_agent_when_confidence_above": 0.65,
    "show_as_confirmed_when_confidence_above": 0.85
  },
  "status": "active",
  "priority": 100
}
```

---

### P0-1.2 Intent Config Validator

必须检查：

```text
intent_id 是否唯一
parent_intent_id 是否存在
description 是否为空
positive_examples 是否至少 2 条
keywords 是否为空
required_slots 是否存在于 slot_rules.json
status 是否合法
risk_level 是否合法
```

命令：

```bash
python scripts/validate_intents.py
```

输出示例：

```json
{
  "validation_passed": true,
  "errors": [],
  "warnings": []
}
```

---

### P0-1.3 Transcript Store

必须实现：

```python
append_turn(session_id, turn)
get_recent_turns(session_id, n=4)
get_full_transcript(session_id)
```

最小可用存储：SQLite 或内存 + JSON 文件。

---

### P0-1.4 Conversation State Manager

必须实现：

```python
create_session()
get_state(session_id)
apply_state_patch(session_id, patch)
```

状态对象：

```json
{
  "session_id": "cs_001",
  "state_version": 1,
  "current_primary_intent": null,
  "candidate_intents": [],
  "confirmed_facts": [],
  "slots": {},
  "missing_slots": [],
  "customer_goal": null,
  "conversation_summary": ""
}
```

### API

```http
POST /sessions
GET /sessions/{session_id}/state
GET /sessions/{session_id}/transcript
```

### 测试

1. 创建 session；
2. 添加 turn；
3. 查询 transcript；
4. 查询 state；
5. apply patch 后 state_version +1。

---

## P0-2：Context Builder + Recall + Merge + Reranking

### 目标

实现多意图检索链路。

### 必须实现的服务

1. Context Builder
2. Intent Index Builder
3. Keyword Recall
4. Vector Recall fallback
5. Candidate Merger
6. Reranking fallback

---

### P0-2.1 Context Builder

输入：

```json
{
  "new_turns": [
    {
      "speaker": "customer",
      "text": "手机银行。我今天早上换了新手机登录，然后就转不出去了。"
    }
  ],
  "recent_turns": [],
  "conversation_state": {}
}
```

输出：

```json
{
  "query_text": "客户当前问题：转账失败。已确认事实：页面提示账户存在安全风险；客户通过手机银行转账；客户今天换新手机登录。",
  "query_text_version": "v0.1",
  "query_parts": {
    "latest_customer_turn": "",
    "conversation_summary": "",
    "confirmed_facts": [],
    "slots": {}
  }
}
```

约束：

```text
不能使用 full_transcript
必须返回 query_text_version
必须返回 query_parts
```

---

### P0-2.2 Intent Index Builder

命令：

```bash
python scripts/build_intent_index.py
```

必须输出：

```json
{
  "build_id": "intent_index_001",
  "intent_count": 10,
  "keyword_index_status": "success",
  "vector_index_status": "success",
  "embedding_mode": "fallback"
}
```

---

### P0-2.3 Keyword Recall

输入：

```json
{
  "query_text": "客户手机银行转账失败，页面提示账户存在安全风险，今天换新手机登录后出现问题。",
  "top_k": 20
}
```

输出：

```json
{
  "keyword_candidates": [
    {
      "intent_id": "risk_control_new_device_transfer_limit",
      "keyword_score": 0.88,
      "matched_keywords": ["手机银行", "新手机", "安全风险"],
      "source": "keyword"
    }
  ]
}
```

---

### P0-2.4 Vector Recall fallback

必须在无真实 embedding 模型时可用。

Fallback 可选：

```text
TF-IDF
HashingVectorizer
Bag-of-words cosine
```

输出：

```json
{
  "vector_candidates": [
    {
      "intent_id": "risk_control_new_device_transfer_limit",
      "vector_score": 0.86,
      "source": "vector"
    }
  ]
}
```

---

### P0-2.5 Candidate Merger

合并规则：

```text
同一个 intent_id 出现在 keyword 和 vector → 合并
只出现在一边 → 保留
inactive intent → 过滤
recall_score = keyword_score/vector_score 加权
必须保留 why_recalled
```

输出：

```json
{
  "merged_candidates": [
    {
      "intent_id": "risk_control_new_device_transfer_limit",
      "recall_score": 0.91,
      "keyword_score": 0.88,
      "vector_score": 0.86,
      "sources": ["keyword", "vector"],
      "why_recalled": [
        "keyword_match: 新手机",
        "vector_similarity: 0.86"
      ]
    }
  ]
}
```

---

### P0-2.6 Reranking fallback

Fallback 规则：

```text
rerank_score = 0.5 * recall_score + 0.3 * keyword_overlap + 0.2 * strong_trigger_match
```

输出：

```json
{
  "reranked_candidates": [
    {
      "intent_id": "risk_control_new_device_transfer_limit",
      "rerank_score": 0.94,
      "rank": 1,
      "reason": "命中新手机、手机银行、安全风险等关键信息。"
    }
  ]
}
```

### 测试

输入 query：

```text
手机银行，今天换了新手机登录，然后转账提示账户存在安全风险
```

Top 3 必须包含：

```text
risk_control_new_device_transfer_limit
risk_control_account_limit
account_transfer_restriction
```

---

## P0-3：Intent Decision + Slot Extraction + Agent Assist

### 目标

实现完整逐句分析输出。

### 必须实现的服务

1. Intent Decision Lite
2. Slot Extraction Service
3. Agent Assist Generator
4. Debug Trace Collector
5. POST /sessions/{session_id}/turns

---

### P0-3.1 Intent Decision Lite

输入：

```json
{
  "current_state": {},
  "reranked_candidates": [],
  "slots": {}
}
```

输出：

```json
{
  "primary_intent": {
    "intent_id": "risk_control_new_device_transfer_limit",
    "name": "新设备登录后的转账安全限制",
    "confidence": 0.89,
    "intent_status": "medium_high_confidence"
  },
  "candidate_intents": [],
  "switch_reason": "命中新设备登录强触发槽位。",
  "intent_changed": true
}
```

必须实现意图切换策略：

```text
如果已有 current_primary_intent，
新意图只有在 final_score 比当前意图高出 0.12 以上，
或者命中了 strong_triggers，
才允许切换主意图。
```

---

### P0-3.2 Slot Extraction

必须支持槽位：

```text
channel
error_message
new_device_login
all_transfer_failed
amount
face_verification_done
mobile_changed
customer_goal
```

示例规则：

```text
包含“手机银行” → channel = mobile_banking
包含“新手机/换手机/新设备” → new_device_login = true
包含“安全风险/限制交易” → error_message = security_risk_limit
包含“两个人都不行/都不行/所有转账” → all_transfer_failed = true
包含“两千/2000” → amount = 2000
包含“人脸验证” → face_verification_done = true
包含“没有改手机号/没改手机号” → mobile_changed = false
包含“马上解除/能不能解除/急着转账” → customer_goal = release_limit
```

输出：

```json
{
  "slots_update": {
    "new_device_login": {
      "value": true,
      "source_text": "我今天换了新手机登录"
    }
  },
  "missing_slots": [],
  "next_best_questions": []
}
```

---

### P0-3.3 Agent Assist

输入：

```json
{
  "conversation_state": {},
  "intent_config": {}
}
```

输出：

```json
{
  "agent_assist": {
    "primary_intent": {},
    "recommended_questions": [],
    "related_knowledge_preview": [],
    "compliance_notes": []
  }
}
```

规则：

```text
根据 missing_slots 匹配 clarification_questions
根据 intent_config 输出 compliance_notes
根据 intent_config 输出 related_knowledge_preview
```

---

### P0-3.4 POST /sessions/{session_id}/turns

必须串起全链路，返回：

```json
{
  "session_id": "cs_001",
  "state_version": 4,
  "conversation_state": {},
  "agent_assist": {},
  "debug": {
    "query_text": "",
    "keyword_candidates": [],
    "vector_candidates": [],
    "merged_candidates": [],
    "reranked_candidates": [],
    "selected_primary_intent": "",
    "switch_reason": "",
    "full_transcript_sent_to_model": false
  }
}
```

### 测试

使用 `examples/new_device_transfer_limit_dialogue.json` 逐句输入。

期望路径：

```text
我转账转不出去
→ transfer_failure_general 或 account_transfer_restriction

提示账户存在安全风险
→ risk_control_account_limit

我今天换了新手机登录
→ risk_control_new_device_transfer_limit

能不能马上解除
→ primary_intent 不变，customer_goal = release_limit
```

---

## P0-4：Web UI + Debug 可视化

### 目标

实现简单可演示页面。

### 页面布局

```text
左侧：对话输入区
中间：Conversation State
右侧：Agent Assist + Debug
```

### 左侧功能

```text
创建新会话
选择 speaker: customer / agent
输入一句话
发送
显示完整对话流
一键加载示例对话
```

### 中间展示

```text
state_version
current_primary_intent
confidence
candidate_intents Top 5
confirmed_facts
slots
missing_slots
conversation_summary
```

### 右侧展示

```text
recommended_questions
related_knowledge_preview
compliance_notes
query_text
keyword_candidates
vector_candidates
merged_candidates
reranked_candidates
switch_reason
full_transcript_sent_to_model
```

### 测试

手工点击“一键加载示例对话”，系统逐句执行，页面状态逐步变化。

---

## P0-5：测试、评估、README

### 目标

让项目可交付、可运行、可测试。

### 必须提供

```text
README.md
requirements.txt
.env.example
examples/new_device_transfer_limit_dialogue.json
examples/eval_cases.json
tests/
scripts/run_eval.py
```

### run_eval.py

输入：`examples/eval_cases.json`

输出：

```json
{
  "total_cases": 10,
  "top1_accuracy": 0.7,
  "top3_hit_rate": 0.85,
  "slot_accuracy": 0.7,
  "failed_cases": []
}
```

### README 必须包含

```text
项目介绍
MVP0+ 范围
安装步骤
如何启动后端
如何打开前端
如何校验 intents
如何构建 index
如何运行示例对话
如何运行评估
如何运行测试
如何切换 fallback / real model
API 说明
目录结构说明
```

---

# 7. P1-A：第一批优先治理能力

P1-A 的定位：

> 把 MVP0+ 从“能跑通”升级成“可维护、可评估、可解释”。

---

## P1-A-1：Intent Quality Review Service

### 目标

新增或修改意图时，自动检查该意图质量。

### 检查内容

```text
字段完整性
描述是否清晰
正例是否足够
反例是否足够
关键词是否足够
strong_triggers 是否合理
required_slots 是否合理
clarification_questions 是否缺失
compliance_notes 是否缺失
是否与已有意图高度重叠
```

### API

```http
POST /admin/review-intent
```

Request:

```json
{
  "new_intent": {},
  "review_options": {
    "compare_with_existing_intents": true,
    "top_k_similar": 5,
    "generate_improvement_suggestions": true
  }
}
```

Response:

```json
{
  "quality_score": 68,
  "quality_level": "needs_improvement",
  "can_publish": false,
  "summary": "该意图方向合理，但描述过短，正例不足，并与已有风控交易限制意图存在较高重叠。",
  "issues": [
    {
      "severity": "warning",
      "type": "positive_examples_insufficient",
      "message": "positive_examples 只有 1 条，建议至少 3 条。"
    }
  ],
  "similar_existing_intents": [
    {
      "intent_id": "risk_control_account_limit",
      "name": "风控导致账户交易限制",
      "similarity_score": 0.89,
      "overlap_reason": "两个意图都涉及安全风险、转账失败和交易受限。"
    }
  ],
  "improvement_suggestions": {}
}
```

### 测试

给一个低质量意图：

```json
{
  "intent_id": "new_transfer_problem",
  "name": "转账问题",
  "description": "客户转账有问题",
  "positive_examples": ["转账不行"],
  "keywords": ["转账"]
}
```

期望：

```text
quality_score < 75
can_publish = false
issues 包含 description_too_generic / examples_insufficient
similar_existing_intents 非空
```

---

## P1-A-2：Intent Similarity / Overlap Detection

### 目标

检测新增意图与已有意图是否高度重叠。

### 计算维度

```text
name_similarity
description_similarity
positive_example_similarity
keyword_overlap
```

综合输出：

```json
{
  "overlap_score": 0.87,
  "overlap_level": "high",
  "overlap_dimensions": {
    "name_similarity": 0.74,
    "description_similarity": 0.91,
    "positive_example_similarity": 0.88,
    "keyword_overlap": 0.67
  }
}
```

阈值：

| score | level |
|---:|---|
| >= 0.85 | high |
| 0.70-0.85 | medium |
| < 0.70 | low |

### 测试

新增一个与 `risk_control_account_limit` 很像的意图，期望返回 high overlap。

---

## P1-A-3：Regression Evaluation 增强

### 目标

完善 `run_eval.py`，支持：

```text
Top-1 Accuracy
Top-3 Hit Rate
Slot Accuracy
Failed Cases
Confusion Pairs
每个 case 的 debug 保存
```

输出：

```json
{
  "total_cases": 50,
  "top1_accuracy": 0.76,
  "top3_hit_rate": 0.9,
  "slot_accuracy": 0.72,
  "failed_cases": [],
  "confusion_pairs": []
}
```

### 测试

构造至少 10 条 eval cases，运行：

```bash
python scripts/run_eval.py
```

必须输出 JSON 报告。

---

## P1-A-4：Debug Explanation Panel

### 目标

让业务和开发能看懂系统为什么选这个意图。

### 后端 debug 增强

必须增加：

```json
{
  "explanation": {
    "why_selected": [
      "命中关键词：新手机、手机银行、安全风险",
      "Embedding 相似度 0.91",
      "Reranker 排名第 1",
      "命中新设备登录 strong_trigger"
    ],
    "why_not_others": [
      {
        "intent_id": "daily_transfer_limit",
        "reason": "客户没有提到超过限额，且金额较小"
      }
    ]
  }
}
```

### 前端展示

右侧 Debug 区展示：

```text
为什么选中当前意图
为什么没有选其他意图
候选意图分数
switch_reason
missing_slots
```

---

## P1-A-5：Feedback Capture 增强

### 目标

结构化记录坐席反馈。

### 反馈类型

```text
positive
wrong_intent
candidate_has_correct
bad_question
good_question
bad_compliance_note
missing_intent
irrelevant_knowledge
```

API:

```http
POST /sessions/{session_id}/feedback
```

Request:

```json
{
  "state_version": 4,
  "displayed_intent": "account_transfer_restriction",
  "feedback": {
    "type": "wrong_intent",
    "correct_intent": "risk_control_new_device_transfer_limit",
    "comment": "客户明确说换新手机后不能转账"
  }
}
```

---

## P1-A-6：Intent Versioning 简化版

### 目标

记录意图配置版本。

每次修改 intents.json 或重建 index，生成版本信息：

```json
{
  "intent_version": "2026-05-13-001",
  "changed_by": "local_admin",
  "change_summary": "新增新设备登录后的转账限制意图",
  "changed_intents": [
    "risk_control_new_device_transfer_limit"
  ],
  "created_at": "2026-05-13T10:00:00"
}
```

### 测试

运行 `build_intent_index.py` 后，必须生成版本记录文件：

```text
data/versions/intent_version_xxx.json
```

---

# 8. P1-B：第二批治理能力

P1-B 的定位：

> 让业务更容易维护意图，让系统更容易发现混淆和上线风险。

---

## P1-B-1：Intent Authoring Assistant

### 目标

根据业务输入辅助生成意图草稿。

API:

```http
POST /admin/generate-intent-draft
```

Request:

```json
{
  "business_description": "客户换手机后无法转账，页面提示账户存在安全风险"
}
```

Response:

```json
{
  "draft_intent": {
    "intent_id": "risk_control_new_device_transfer_limit",
    "name": "新设备登录后的转账安全限制",
    "description": "",
    "positive_examples": [],
    "negative_examples": [],
    "keywords": [],
    "required_slots": [],
    "clarification_questions": [],
    "compliance_notes": [],
    "status": "draft"
  }
}
```

约束：

```text
只能生成 draft
不能自动 active
必须经过 Quality Review
```

---

## P1-B-2：Intent Similarity Explorer

### 目标

查看某个意图最相似的 Top 10 意图。

API:

```http
GET /admin/intents/{intent_id}/similar
```

Response:

```json
{
  "intent_id": "risk_control_new_device_transfer_limit",
  "similar_intents": [
    {
      "intent_id": "risk_control_account_limit",
      "similarity": 0.89,
      "overlap_reason": "都涉及安全风险和交易限制"
    }
  ]
}
```

---

## P1-B-3：Confusion Matrix

### 目标

基于 eval 或 feedback 生成意图混淆统计。

输出：

```json
{
  "confusion_pairs": [
    {
      "expected": "risk_control_new_device_transfer_limit",
      "predicted": "risk_control_account_limit",
      "count": 12
    }
  ]
}
```

---

## P1-B-4：Release Gate 简化版

### 目标

新增或修改意图后，必须通过质量门禁。

规则：

```text
Config validation passed
Quality score >= 75
No high overlap unresolved
Golden eval Top-1 不下降超过 3%
Top-3 Hit Rate >= 85%
High risk intent 必须有 compliance_notes
```

输出：

```json
{
  "release_gate": "blocked",
  "blocking_reasons": [
    "新增意图与 risk_control_account_limit overlap_score=0.89，未提供边界说明"
  ]
}
```

---

## P1-B-5：Golden Dataset 管理

### 目标

将 eval cases 分层：

```text
golden_cases
exploration_cases
edge_cases
negative_cases
```

eval case 增强结构：

```json
{
  "case_id": "case_001",
  "case_type": "golden",
  "turns": [],
  "expected": {
    "final_intent": "risk_control_new_device_transfer_limit",
    "acceptable_intents": [
      "risk_control_new_device_transfer_limit",
      "risk_control_account_limit"
    ],
    "expected_slots": {}
  }
}
```

---

# 9. P1-C：第三批增强能力

P1-C 的定位：

> 让系统更适合业务人员长期维护，但不是 P1 第一优先级。

---

## P1-C-1：Business-Friendly Intent Editor

简单页面，支持编辑：

```text
基础信息
客户说法
正例/反例
关键词
strong triggers
required slots
下一问
合规提示
related knowledge
状态
```

约束：

```text
保存为 draft
必须经过 validate + quality review
不能直接 active
```

---

## P1-C-2：CSV / Excel Import Export

支持：

```text
CSV 导入意图
CSV 导入 eval cases
JSON 导出
```

P1-C 可以先支持 CSV，不强制 Excel。

---

## P1-C-3：Intent Merge / Split Recommendation

基于 similarity、feedback、confusion matrix 给出建议：

```json
{
  "recommendation_type": "split",
  "target_intent": "risk_control_account_limit",
  "reason": "该意图下新设备登录相关案例较多，建议拆分子意图。"
}
```

---

## P1-C-4：Slot Quality Review

检查：

```text
required_slots 是否过多
required_slots 是否过少
slot 是否不存在
slot 是否依赖外部后台
不同意图是否重复定义相同含义 slot
```

---

## P1-C-5：Model / Index Experiment Compare

比较：

```text
不同 embedding 模型
不同 reranking 模型
不同 query_text 模板
不同 merge 权重
```

输出：

```json
{
  "experiment": "bge_m3_vs_fallback",
  "top1_accuracy": {
    "fallback": 0.68,
    "bge_m3": 0.76
  }
}
```

---

# 10. 测试策略

## 10.1 单元测试

必须覆盖：

```text
Context Builder
Intent Config Validator
Candidate Merger
Intent Decision Lite
Slot Extractor
Agent Assist Generator
Intent Quality Review
Run Eval
```

---

## 10.2 集成测试

必须覆盖完整流程：

```text
创建 session
逐句输入示例对话
检查 state 逐步变化
检查最终 intent
检查 slots
检查 recommended_questions
检查 compliance_notes
检查 debug
```

---

## 10.3 回归测试

使用：

```bash
python scripts/run_eval.py
```

必须输出：

```text
Top-1 Accuracy
Top-3 Hit Rate
Slot Accuracy
Failed Cases
Confusion Pairs
```

---

## 10.4 人工验收测试

使用 Web UI 加载示例对话，检查：

```text
每句话后系统状态是否合理
候选意图是否可解释
主意图是否逐步收敛
下一问是否合理
合规提示是否出现
debug 是否能解释判断依据
```

---

# 11. 当前任务边界是否足够清晰？

整体上已经比较清晰，但仍有几个容易让 CodeS 过度发挥的点，必须明确约束。

---

## 11.1 容易过度发挥点：真实模型接入

### 风险

CodeS 可能直接接复杂模型、下载大依赖、导致本地跑不起来。

### 约束

```text
P0 必须优先 fallback 模式。
真实 embedding / reranker 只作为可选 P1 增强。
项目不能因为模型不可用而无法运行。
```

---

## 11.2 容易过度发挥点：完整客服机器人

### 风险

CodeS 可能实现自动回复客户、复杂对话生成。

### 约束

```text
不要自动替客服回复客户。
只生成给客服看的 recommended_questions、compliance_notes、related_knowledge_preview。
```

---

## 11.3 容易过度发挥点：知识库问答

### 风险

CodeS 可能实现 RAG 问答系统。

### 约束

```text
MVP0+ 不做 FAQ/SOP 全文问答。
只展示 related_knowledge_preview。
```

---

## 11.4 容易过度发挥点：复杂 Agent 平台

### 风险

CodeS 可能设计 tool calling、多 Agent、planner。

### 约束

```text
不使用复杂 Agent 架构。
使用明确服务模块和函数调用。
```

---

## 11.5 容易过度发挥点：数据库和部署

### 风险

CodeS 可能引入 PostgreSQL、Redis、Docker Compose、复杂部署。

### 约束

```text
P0 使用 SQLite / 本地文件 / 内存向量库。
Docker 可选，不是必须。
```

---

## 11.6 容易过度发挥点：业务字段过多

### 风险

CodeS 可能扩展大量银行业务槽位。

### 约束

P0 只支持这些槽位：

```text
channel
error_message
new_device_login
all_transfer_failed
amount
face_verification_done
mobile_changed
customer_goal
```

---

## 11.7 容易过度发挥点：自动发布意图

### 风险

CodeS 可能让 AI 审核后自动 active。

### 约束

```text
P1 的 Intent Quality Review 只能给建议。
不能自动发布。
发布必须人工确认。
```

---

## 11.8 容易过度发挥点：过度前端复杂化

### 风险

CodeS 可能实现复杂管理后台。

### 约束

```text
P0 前端只需要三栏 Demo 页面。
P1-C 才考虑业务友好编辑器。
```

---

# 12. 还需要用户进一步确认的问题

以下问题不会阻塞 P0 开发，但建议在进入 P1 或准备真实试点前确认。

## 12.1 业务范围

1. MVP0+ 首批业务域是否确定为“零售银行客服”？
2. 首批是否只围绕“转账/账户/手机银行/风控”？
3. 首批目标意图数量是 30、50 还是 100？

## 12.2 意图配置

4. 业务方是否能提供真实脱敏客户表达？
5. 每个意图至少能否提供 3 条正例和 2 条反例？
6. 是否已有现成 FAQ/SOP 编号可放入 `related_knowledge`？

## 12.3 模型与运行环境

7. P0 是否必须完全离线？
8. 是否允许下载开源 embedding/reranker 模型？
9. 是否优先支持 Mac 本地运行？
10. 是否后续会部署到 GCP / 内网服务器？

## 12.4 验收标准

11. Top-1 Accuracy 目标是否接受 P0 先定 70%？
12. Top-3 Hit Rate 目标是否接受 P0 先定 85%？
13. 下一问合理率是否由业务专家人工评估？

## 12.5 前端体验

14. P0 前端是否只用于 Demo？
15. 是否需要业务人员直接编辑 intents？
16. 业务友好编辑器是否放到 P1-C？

## 12.6 反馈闭环

17. 坐席反馈是否只记录，不自动优化？
18. 是否需要反馈导出报表？
19. 是否需要按意图统计反馈问题？

---

# 13. 给 CodeS 的最终执行要求

CodeS 必须按阶段实现，不要跳阶段。

推荐顺序：

```text
P0-0
P0-1
P0-2
P0-3
P0-4
P0-5
P1-A
P1-B
P1-C
```

每完成一个阶段，都必须：

```text
代码可运行
README 更新
测试通过
示例可演示
不得扩大范围
```

P0 结束时，必须能运行：

```bash
pip install -r requirements.txt
python scripts/validate_intents.py
python scripts/build_intent_index.py
uvicorn app.main:app --reload
python scripts/run_eval.py
pytest
```

前端必须能演示：

```text
逐句输入新设备转账限制案例
state 逐步更新
intent 逐步收敛
slots 逐步补齐
assist 输出下一问和合规提示
debug 显示召回/排序/决策过程
```

---

# 14. 最终一句话

P0 解决：

> 系统能否在多意图场景下，通过增量状态 + 语义召回 + 精排，识别客户意图并推荐下一问。

P1 解决：

> 当意图越来越多时，系统如何保证意图质量、避免重叠混乱、持续评估效果、收集反馈并稳定演进。
