# Four-Layer Directory Migration Plan (2026-05-19)

## 1. 迁移目标

本计划目标是把当前平铺在 `app/services/` 下的服务，逐步迁移到更符合团队认知和长期维护的四层结构：

1. `runtime_core`
   生产请求每轮必经的核心识别链路。
2. `runtime_infrastructure`
   配置、索引、provider、store 等支撑核心链路的基础能力。
3. `intent_ops_governance`
   意图新增、编辑、审核、导入导出、质量治理。
4. `quality_feedback_loop`
   反馈沉淀、混淆分析、优化建议、发布质量判断、实验对比。

迁移原则：
- 优先让 `runtime_core` 真正独立，因为这是后续最需要加速完善的核心。
- 先抽业务编排，再搬文件目录，避免只是“移动文件但架构没变”。
- 每一步都保持测试可运行，避免一次性大迁移造成定位困难。
- 保留短期兼容导入层，给脚本和测试平滑迁移时间。

执行边界：
- 本计划只做目录结构、导入路径、业务编排边界的调整。
- 不改变 API response contract。
- 不改变 intent 配置内容。
- 不优化识别算法、不调整评估阈值、不顺手修 eval 混淆问题。
- 不删除用户未确认的历史文档。
- 不使用 `git reset --hard`、`git checkout --` 等破坏性命令。

当前基线快照（2026-05-19 审计）：
- `pytest -q` -> `47 passed, 2 warnings`
- `python scripts/build_intent_index.py` -> `intent_count=15`, `vector_backend=sqlite-vec`, `sqlite_vec_status=success`
- `python scripts/run_eval.py --cases examples/eval_cases.json` -> `top1_accuracy=0.9`, `top3_hit_rate=0.9`, `slot_accuracy=1.0`
- 迁移完成后应至少维持上述功能基线，不要求本次迁移提升 eval 指标。

---

## 2. 目标目录结构

建议最终结构如下：

```text
app/
  api/
    runtime/
      __init__.py
      sessions.py
    ops/
      __init__.py
      admin.py
    __init__.py

  runtime_core/
    __init__.py
    turn_processor.py
    context_builder.py
    recall/
      __init__.py
      keyword_recall.py
      vector_recall.py
      candidate_merger.py
      reranking_service.py
    decision/
      __init__.py
      intent_decision_lite.py
      slot_extractor.py
    assist/
      __init__.py
      agent_assist_generator.py
      debug_trace_collector.py

  runtime_infrastructure/
    __init__.py
    runtime.py
    config/
      __init__.py
      intent_config_loader.py
      intent_index_builder.py
    providers/
      __init__.py
      model_provider.py
    stores/
      __init__.py
      state_manager.py
      transcript_store.py
      sqlite_vec_store.py

  intent_ops_governance/
    __init__.py
    authoring/
      __init__.py
      intent_authoring_assistant_service.py
      intent_editor_service.py
      csv_exchange_service.py
    review/
      __init__.py
      intent_config_validator.py
      intent_quality_review_service.py
      intent_similarity_service.py
      intent_similarity_explorer_service.py
      slot_quality_review_service.py

  quality_feedback_loop/
    __init__.py
    feedback_store.py
    confusion_matrix_service.py
    intent_recommendation_service.py
    release_gate_service.py
    model_experiment_service.py

  services/
    __init__.py
    # temporary compatibility shims during migration

  config/
    intents.json
    slot_rules.json

  main.py
  schemas.py
  settings.py
```

说明：
- `api/runtime` 与 `api/ops` 只表达入口差异，不承载业务逻辑。
- `runtime_core/turn_processor.py` 是迁移里最重要的新模块，它承接当前 `/turns` 的业务编排。
- `runtime_infrastructure/runtime.py` 负责统一创建运行时 stores，例如 state、transcript、feedback。
- `app/services/` 在迁移期间作为兼容层保留，最终可删除。

---

## 3. 文件归属映射

### 3.1 Runtime Core

| 当前文件 | 目标位置 |
| :--- | :--- |
| `app/services/context_builder.py` | `app/runtime_core/context_builder.py` |
| `app/services/keyword_recall.py` | `app/runtime_core/recall/keyword_recall.py` |
| `app/services/vector_recall.py` | `app/runtime_core/recall/vector_recall.py` |
| `app/services/candidate_merger.py` | `app/runtime_core/recall/candidate_merger.py` |
| `app/services/reranking_service.py` | `app/runtime_core/recall/reranking_service.py` |
| `app/services/intent_decision_lite.py` | `app/runtime_core/decision/intent_decision_lite.py` |
| `app/services/slot_extractor.py` | `app/runtime_core/decision/slot_extractor.py` |
| `app/services/agent_assist_generator.py` | `app/runtime_core/assist/agent_assist_generator.py` |
| `app/services/debug_trace_collector.py` | `app/runtime_core/assist/debug_trace_collector.py` |
| new | `app/runtime_core/turn_processor.py` |

### 3.2 Runtime Infrastructure

| 当前文件 | 目标位置 |
| :--- | :--- |
| `app/services/runtime.py` | `app/runtime_infrastructure/runtime.py` |
| `app/services/intent_config_loader.py` | `app/runtime_infrastructure/config/intent_config_loader.py` |
| `app/services/intent_index_builder.py` | `app/runtime_infrastructure/config/intent_index_builder.py` |
| `app/services/model_provider.py` | `app/runtime_infrastructure/providers/model_provider.py` |
| `app/services/state_manager.py` | `app/runtime_infrastructure/stores/state_manager.py` |
| `app/services/transcript_store.py` | `app/runtime_infrastructure/stores/transcript_store.py` |
| `app/services/sqlite_vec_store.py` | `app/runtime_infrastructure/stores/sqlite_vec_store.py` |

### 3.3 Intent Ops & Governance

| 当前文件 | 目标位置 |
| :--- | :--- |
| `app/services/intent_authoring_assistant_service.py` | `app/intent_ops_governance/authoring/intent_authoring_assistant_service.py` |
| `app/services/intent_editor_service.py` | `app/intent_ops_governance/authoring/intent_editor_service.py` |
| `app/services/csv_exchange_service.py` | `app/intent_ops_governance/authoring/csv_exchange_service.py` |
| `app/services/intent_config_validator.py` | `app/intent_ops_governance/review/intent_config_validator.py` |
| `app/services/intent_quality_review_service.py` | `app/intent_ops_governance/review/intent_quality_review_service.py` |
| `app/services/intent_similarity_service.py` | `app/intent_ops_governance/review/intent_similarity_service.py` |
| `app/services/intent_similarity_explorer_service.py` | `app/intent_ops_governance/review/intent_similarity_explorer_service.py` |
| `app/services/slot_quality_review_service.py` | `app/intent_ops_governance/review/slot_quality_review_service.py` |

### 3.4 Quality Feedback Loop

| 当前文件 | 目标位置 |
| :--- | :--- |
| `app/services/feedback_store.py` | `app/quality_feedback_loop/feedback_store.py` |
| `app/services/confusion_matrix_service.py` | `app/quality_feedback_loop/confusion_matrix_service.py` |
| `app/services/intent_recommendation_service.py` | `app/quality_feedback_loop/intent_recommendation_service.py` |
| `app/services/release_gate_service.py` | `app/quality_feedback_loop/release_gate_service.py` |
| `app/services/model_experiment_service.py` | `app/quality_feedback_loop/model_experiment_service.py` |

### 3.5 API

| 当前文件 | 目标位置 |
| :--- | :--- |
| `app/api/sessions.py` | `app/api/runtime/sessions.py` |
| `app/api/admin.py` | `app/api/ops/admin.py` |

---

## 3.6 当前导入热点

迁移执行前应先关注这些导入热点：

| 文件 | 风险说明 |
| :--- | :--- |
| `app/api/sessions.py` | 当前包含 `/turns` 的完整业务编排，是 Phase 1 的主要改动点 |
| `app/api/admin.py` | 当前集中引用治理、反馈、实验类 service，是 Phase 4/5/6 的主要改动点 |
| `scripts/build_intent_index.py` | 引用 `IntentIndexBuilder`，Phase 3 后需更新 |
| `scripts/validate_intents.py` | 引用 config loader / validator，Phase 3/4 后需更新 |
| `tests/test_turns_pipeline.py` | monkeypatch `app.api.sessions` 和 `app.services.reranking_service`，Phase 1/2/3 后需更新 |
| `tests/test_p2_provider_abstraction.py` | 多处 monkeypatch `app.services.vector_recall` / `app.services.reranking_service`，Phase 2/3 后需更新 |
| `tests/test_p1_*` | 多处直接导入治理 service，Phase 4/5 后需更新 |

建议每个阶段都运行：

```bash
rg -n "from app\\.services|import app\\.services|app\\.services" app scripts tests
rg -n "from app\\.api|import app\\.api|app\\.api" app scripts tests
```

这两个命令用于判断旧路径依赖是否还在扩散。

---

## 4. 分阶段落地计划

## Phase 0: 建立保护网

目标：
- 在迁移前确认当前行为基线。

操作：
1. 运行全量测试：`pytest -q`
2. 运行索引构建：`python scripts/build_intent_index.py`
3. 运行评估：`python scripts/run_eval.py --cases examples/eval_cases.json`
4. 记录当前结果到迁移 PR 描述或审计文档。

验收：
- 测试绿灯。
- eval 指标不低于当前基线。
- 没有未解释的运行错误。

---

## Phase 1: 抽出 `runtime_core/turn_processor.py`

目标：
- 先改变真正的架构边界，而不是先搬文件。
- 让 API 层变薄，让 runtime 主链路变成可独立测试的模块。

操作：
1. 新建 `app/runtime_core/__init__.py`。
2. 新建 `app/runtime_core/turn_processor.py`。
3. 将 `app/api/sessions.py` 中 `/sessions/{session_id}/turns` 的业务编排迁入 `TurnProcessor.process_turn(...)`。
4. `sessions.py` 只保留 HTTP 入参、异常处理和调用 `TurnProcessor`。
5. 新增或调整测试，让主链路可以直接测 `TurnProcessor`。

建议接口：

```python
class TurnProcessor:
    def process_turn(self, session_id: str, turn: TurnIn | dict) -> dict:
        ...
```

更稳的接口：

```python
class TurnProcessor:
    def process_turn(self, session_id: str, speaker: str, text: str) -> dict:
        ...
```

建议 `turn_processor.py` 初始保留与当前 `sessions.py` 相同的 service 引用路径，先不在 Phase 1 同时搬 service 文件。这样 Phase 1 的唯一目标是“抽编排”，不会和大规模 import 改动混在一起。

Phase 1 推荐实现轮廓：

```python
class TurnProcessor:
    def process_turn(self, session_id: str, speaker: str, text: str) -> dict:
        turn = {"speaker": speaker, "text": text}
        ...
        return {
            "session_id": session_id,
            "state_version": updated_state["state_version"],
            "conversation_state": updated_state,
            "agent_assist": assist,
            "debug": debug,
        }
```

`sessions.py` 中的 endpoint 推荐变成：

```python
@router.post('/sessions/{session_id}/turns')
def process_turn(session_id: str, turn: TurnIn) -> dict:
    try:
        return TurnProcessor().process_turn(session_id, turn.speaker, turn.text)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='session not found') from exc
```

注意：
- `TurnProcessor` 内部可以继续抛 `KeyError`，由 API 层转成 `404`。
- endpoint response shape 必须保持完全不变。
- `list_sample_dialogues`、`state`、`transcript`、`feedback` endpoint 暂时不需要迁入 `TurnProcessor`。

验收：
- `pytest -q tests/test_turns_pipeline.py tests/test_api_sessions.py`
- `/sessions/{id}/turns` 响应结构不变。
- `debug`、`agent_assist`、`conversation_state` 字段不变。

风险：
- 当前测试中有 monkeypatch `app.api.sessions.VectorRecallService` 的用法。迁移后需要改到 `app.runtime_core.turn_processor.VectorRecallService` 或更合适的新路径。

---

## Phase 2: 迁移 Runtime Core 服务

目标：
- 把最核心运行链路集中到 `app/runtime_core/`。

操作：
1. 建立子目录：
   - `app/runtime_core/recall/`
   - `app/runtime_core/decision/`
   - `app/runtime_core/assist/`
2. 迁移 recall 相关服务：
   - `keyword_recall.py`
   - `vector_recall.py`
   - `candidate_merger.py`
   - `reranking_service.py`
3. 迁移 decision 相关服务：
   - `intent_decision_lite.py`
   - `slot_extractor.py`
4. 迁移 assist/debug：
   - `agent_assist_generator.py`
   - `debug_trace_collector.py`
5. 更新 `turn_processor.py` 的 imports。
6. 保留 `app/services/*.py` 兼容 shim，例如：

```python
from app.runtime_core.recall.keyword_recall import KeywordRecallService
```

Phase 2 需要创建的 `__init__.py`：
- `app/runtime_core/recall/__init__.py`
- `app/runtime_core/decision/__init__.py`
- `app/runtime_core/assist/__init__.py`

Phase 2 兼容 shim 建议：

```text
app/services/context_builder.py
app/services/keyword_recall.py
app/services/vector_recall.py
app/services/candidate_merger.py
app/services/reranking_service.py
app/services/intent_decision_lite.py
app/services/slot_extractor.py
app/services/agent_assist_generator.py
app/services/debug_trace_collector.py
```

每个 shim 只允许 re-export，不允许保留业务逻辑。示例：

```python
from app.runtime_core.context_builder import ContextBuilder
```

如果测试需要 monkeypatch，优先更新测试到新真实路径，而不是继续 patch shim。

验收：
- `pytest -q tests/test_context_builder.py tests/test_candidate_merger.py tests/test_intent_decision.py tests/test_slot_extractor.py tests/test_turns_pipeline.py`
- 运行 `rg "from app.services.(context_builder|keyword_recall|vector_recall|candidate_merger|reranking_service|intent_decision_lite|slot_extractor|agent_assist_generator|debug_trace_collector)" app scripts tests`，确认业务代码已迁移到新路径，兼容 shim 只服务外部或测试过渡。

---

## Phase 3: 迁移 Runtime Infrastructure

目标：
- 将配置、索引、provider、store 从业务服务中分离出来。

操作：
1. 建立目录：
   - `app/runtime_infrastructure/config/`
   - `app/runtime_infrastructure/providers/`
   - `app/runtime_infrastructure/stores/`
2. 迁移：
   - `intent_config_loader.py`
   - `intent_index_builder.py`
   - `model_provider.py`
   - `runtime.py`
   - `state_manager.py`
   - `transcript_store.py`
   - `sqlite_vec_store.py`
3. 更新 Runtime Core 内部依赖：
   - `vector_recall` 引用 `model_provider` 和 `sqlite_vec_store`
   - `reranking_service` 引用 `model_provider` 和 `intent_config_loader`
   - `turn_processor` 引用 `runtime` 和 `intent_index_builder`
4. 更新脚本：
   - `scripts/build_intent_index.py`
   - `scripts/validate_intents.py`
5. 保留兼容 shim。

Phase 3 需要创建的 `__init__.py`：
- `app/runtime_infrastructure/__init__.py`
- `app/runtime_infrastructure/config/__init__.py`
- `app/runtime_infrastructure/providers/__init__.py`
- `app/runtime_infrastructure/stores/__init__.py`

Phase 3 兼容 shim 建议：

```text
app/services/runtime.py
app/services/intent_config_loader.py
app/services/intent_index_builder.py
app/services/model_provider.py
app/services/state_manager.py
app/services/transcript_store.py
app/services/sqlite_vec_store.py
```

路径计算注意：
- `IntentConfigLoader` 移动后，默认配置路径应仍然指向 `app/config/intents.json`。
- `IntentIndexBuilder` 移动后，默认输出路径应仍然指向项目根下的 `data/index` 和 `data/versions`。
- 原代码使用 `Path(__file__).resolve().parents[...]`，文件层级改变后必须重新确认 `parents` 索引。
- 建议改成更稳定的 project root 推导，或使用 `settings` / 显式路径注入。

验收：
- `python scripts/validate_intents.py`
- `python scripts/build_intent_index.py`
- `pytest -q tests/test_p0_2_pipeline.py tests/test_p2_provider_abstraction.py`

风险：
- `test_p2_provider_abstraction.py` 多处 monkeypatch `app.services.reranking_service` 和 `app.services.vector_recall`。需要同步迁移 monkeypatch 路径。
- `IntentIndexBuilder` 写入 `data/index` 和 `data/versions`，移动文件后要确认相对路径仍指向项目根下的正确目录。

---

## Phase 4: 迁移 Intent Ops & Governance

目标：
- 将意图新增、编辑、审核、相似度、导入导出等后台治理能力集中。

操作：
1. 建立目录：
   - `app/intent_ops_governance/authoring/`
   - `app/intent_ops_governance/review/`
2. 迁移 authoring：
   - `intent_authoring_assistant_service.py`
   - `intent_editor_service.py`
   - `csv_exchange_service.py`
3. 迁移 review：
   - `intent_config_validator.py`
   - `intent_quality_review_service.py`
   - `intent_similarity_service.py`
   - `intent_similarity_explorer_service.py`
   - `slot_quality_review_service.py`
4. 更新 `admin.py` imports。
5. 更新内部依赖：
   - quality review 引用 similarity service 和 config loader
   - editor 引用 quality review
   - similarity explorer 引用 config loader 和 similarity service
6. 保留兼容 shim。

Phase 4 需要创建的 `__init__.py`：
- `app/intent_ops_governance/__init__.py`
- `app/intent_ops_governance/authoring/__init__.py`
- `app/intent_ops_governance/review/__init__.py`

Phase 4 兼容 shim 建议：

```text
app/services/intent_authoring_assistant_service.py
app/services/intent_editor_service.py
app/services/csv_exchange_service.py
app/services/intent_config_validator.py
app/services/intent_quality_review_service.py
app/services/intent_similarity_service.py
app/services/intent_similarity_explorer_service.py
app/services/slot_quality_review_service.py
```

归属说明：
- `intent_similarity_service` 和 `intent_similarity_explorer_service` 放在 `review/`，因为它们主要服务重叠风险和边界审查。
- `csv_exchange_service` 放在 `authoring/`，因为它主要服务批量维护和内容导入导出。

验收：
- `pytest -q tests/test_p1_a_governance.py tests/test_p1_b_authoring_similarity.py tests/test_p1_c_enhancements.py`
- `pytest -q tests/test_frontend_demo.py`
- 管理端 `/admin-ui` 仍能加载。

---

## Phase 5: 迁移 Quality Feedback Loop

目标：
- 将反馈、混淆矩阵、推荐、发布门禁、实验对比统一成质量闭环模块。

操作：
1. 建立 `app/quality_feedback_loop/`。
2. 迁移：
   - `feedback_store.py`
   - `confusion_matrix_service.py`
   - `intent_recommendation_service.py`
   - `release_gate_service.py`
   - `model_experiment_service.py`
3. 更新 `runtime_infrastructure/runtime.py` 对 `FeedbackStore` 的引用。
4. 更新 `admin.py` 中 release gate、confusion matrix、recommendation、experiment imports。
5. 更新相关测试 imports。
6. 保留兼容 shim。

Phase 5 需要创建的 `__init__.py`：
- `app/quality_feedback_loop/__init__.py`

Phase 5 兼容 shim 建议：

```text
app/services/feedback_store.py
app/services/confusion_matrix_service.py
app/services/intent_recommendation_service.py
app/services/release_gate_service.py
app/services/model_experiment_service.py
```

归属说明：
- `release_gate_service` 放在 `quality_feedback_loop`，因为它本质是发布质量门禁，不是编辑器功能。
- `model_experiment_service` 放在 `quality_feedback_loop`，因为它服务指标对比和方案评估。

验收：
- `pytest -q tests/test_p1_b_governance.py tests/test_p1_c_enhancements.py tests/test_p1_a_governance.py`
- 反馈 API `/sessions/{session_id}/feedback` 仍返回 `saved=true`。

---

## Phase 6: 迁移 API 目录

目标：
- 让入口层也表达 runtime 与 ops 的差异。

操作：
1. 新建：
   - `app/api/runtime/sessions.py`
   - `app/api/ops/admin.py`
2. 将旧 `app/api/sessions.py`、`app/api/admin.py` 迁入新目录。
3. 保留旧模块兼容 shim：

```python
from app.api.runtime.sessions import router
```

```python
from app.api.ops.admin import router
```

4. 更新 `app/main.py`：

```python
from app.api.ops.admin import router as admin_router
from app.api.runtime.sessions import router as sessions_router
```

5. 更新测试中直接 import `app.api.sessions` 的位置。

Phase 6 兼容 shim 建议：

```text
app/api/sessions.py
app/api/admin.py
```

内容示例：

```python
from app.api.runtime.sessions import router
```

```python
from app.api.ops.admin import router
```

注意：
- `app/main.py` 应引用新路径。
- 测试中如需 monkeypatch endpoint 模块，优先改到新路径。
- 旧 `app.api.sessions` 和 `app.api.admin` 只作为短期兼容入口。

验收：
- `pytest -q tests/test_api_sessions.py tests/test_turns_pipeline.py tests/test_frontend_demo.py`
- `GET /health`、`GET /`、`GET /admin-ui` 正常。

---

## Phase 7: 测试目录镜像整理

目标：
- 让测试结构跟新的四层代码结构保持一致。

建议目标：

```text
tests/
  runtime_core/
    test_turns_pipeline.py
    test_context_builder.py
    test_candidate_merger.py
    test_intent_decision.py
    test_slot_extractor.py

  runtime_infrastructure/
    test_p2_provider_abstraction.py
    test_p0_2_pipeline.py

  intent_ops_governance/
    test_p1_a_governance.py
    test_p1_b_authoring_similarity.py
    test_p1_c_enhancements.py

  quality_feedback_loop/
    test_p1_b_governance.py

  api/
    test_api_sessions.py
    test_frontend_demo.py
```

操作：
1. 先建目录并移动测试。
2. 只调整 imports，不改测试语义。
3. 最后再考虑把历史阶段型命名改成能力型命名。

验收：
- `pytest -q`

---

## Phase 8: 移除兼容 shim

目标：
- 清理过渡层，让新结构成为唯一真实结构。

前置条件：
- app、scripts、tests 均不再依赖 `app.services.*`。
- 文档已经更新为新路径。
- 至少连续一次全量测试通过。

操作：
1. 运行：

```bash
rg "app\\.services|from app\\.services|import app\\.services" app scripts tests docs
```

2. 若只剩旧文档引用，评估是否保留历史引用或更新为新路径。
3. 删除 `app/services/*.py` shim。
4. 删除空的 `app/services/`，或保留 `README.md` 指向新结构。

验收：
- `pytest -q`
- `python scripts/validate_intents.py`
- `python scripts/build_intent_index.py`
- `python scripts/run_eval.py --cases examples/eval_cases.json`

---

## 5. 推荐执行顺序与批次

如果按 PR 或 commit 拆分，建议这样切：

| 批次 | 内容 | 风险 | 价值 |
| :--- | :--- | :--- | :--- |
| Batch 1 | Phase 1: 抽 `TurnProcessor` | 中 | 最高 |
| Batch 2 | Phase 2: 迁移 Runtime Core | 中 | 最高 |
| Batch 3 | Phase 3: 迁移 Runtime Infrastructure | 中 | 高 |
| Batch 4 | Phase 4 + Phase 5: 迁移治理与反馈层 | 中 | 高 |
| Batch 5 | Phase 6: 迁移 API 目录 | 低 | 中 |
| Batch 6 | Phase 7 + Phase 8: 测试镜像与 shim 清理 | 中 | 中 |

最推荐先做：

```text
Batch 1 + Batch 2
```

原因：
- 它们直接服务“加速完善 runtime_core”的目标。
- 它们会让最核心链路的边界立刻变清楚。
- 后续治理层迁移可以稍后进行，不会阻塞 runtime_core 的集中优化。

---

## 6. 每阶段通用检查清单

每个阶段完成后都建议做：

1. 跑与本阶段相关的最小测试集。
2. 跑一次 `rg "from app.services"`，确认新代码没有继续扩大旧路径依赖。
3. 确认 API 响应结构没有变化。
4. 确认 `README` 或架构文档中的关键路径没有明显失真。
5. 如果阶段涉及索引、provider、eval，则额外跑构建和评估脚本。

---

## 7. 迁移期间的兼容策略

为了降低一次性迁移风险，建议短期保留 `app/services/` 下的兼容 shim。

示例：

```python
# app/services/keyword_recall.py
from app.runtime_core.recall.keyword_recall import KeywordRecallService
```

好处：
- 外部 import 不会立即断。
- 可以逐步更新 tests/scripts。
- 每个迁移阶段更容易独立验收。

限制：
- shim 只能作为过渡层。
- 最终要用 `rg` 清理所有 `app.services.*` 依赖。
- 不要在 shim 中写新逻辑。

---

## 8. 最重要的设计约束

迁移后应保持依赖方向清晰：

```text
api
  -> runtime_core / intent_ops_governance / quality_feedback_loop

runtime_core
  -> runtime_infrastructure

intent_ops_governance
  -> runtime_infrastructure
  -> quality_feedback_loop only when needed

quality_feedback_loop
  -> intent_ops_governance only for recommendation follow-up, avoid tight runtime dependency

runtime_infrastructure
  -> should not depend on runtime_core
```

尤其要避免：
- `runtime_infrastructure` 反向依赖 `runtime_core`
- `runtime_core` 依赖 `admin` 或治理后台
- `api` 里重新堆积大段业务编排
- shim 层长期存在并承载新逻辑

---

## 8.1 推荐的依赖方向细则

迁移完成后的理想依赖方向：

```text
app.api.runtime.sessions
  -> app.runtime_core.turn_processor

app.runtime_core
  -> app.runtime_infrastructure

app.api.ops.admin
  -> app.intent_ops_governance
  -> app.quality_feedback_loop

app.intent_ops_governance
  -> app.runtime_infrastructure.config

app.quality_feedback_loop
  -> app.intent_ops_governance.review only when release gate needs review/validation
  -> scripts.run_eval only for explicit offline confusion-matrix generation
```

依赖约束：
- `runtime_core` 不应 import `app.api`。
- `runtime_core` 不应 import `intent_ops_governance`。
- `runtime_infrastructure` 不应 import `runtime_core`、`intent_ops_governance`、`quality_feedback_loop`。
- `intent_ops_governance` 可以依赖 config loader，但不应依赖 runtime turn pipeline。
- `quality_feedback_loop` 可以依赖 review/gate 所需能力，但不应成为 runtime 请求的必经依赖。

---

## 8.2 执行工具建议

推荐操作方式：
- 使用 `mkdir -p` 创建目录。
- 使用 `mv` 移动文件，移动后用 `apply_patch` 修改 imports。
- 手动编辑文件时使用 `apply_patch`。
- 不要使用批量正则替换直接改全仓，除非每个替换都能被测试覆盖。

建议每次移动文件后立刻执行：

```bash
python -m py_compile <moved-file>
```

阶段完成后再跑对应 pytest。

---

## 9. 完成后的判断标准

迁移完成后，应该能做到：

- 新人打开 `app/runtime_core/`，就能理解线上主链路。
- 团队要优先优化 runtime，只需要主要关注 `runtime_core` 和少量 `runtime_infrastructure`。
- 意图新增、审核、导入导出都在 `intent_ops_governance`。
- 线上反馈、混淆分析、优化建议都在 `quality_feedback_loop`。
- `app/api/` 是薄入口，不再承载核心业务编排。
- `app/services/` 不再是主要开发入口，最终可删除。

---

## 10. 给新线程 AI 的执行提示

如果要在新线程中继续执行，可以直接使用下面这段提示作为开场：

```text
请继续在 /Users/gavinzhang/ws-ai-recharge-2026/customer_assist 中执行四层目录迁移。

必须先阅读：
- docs/plans/four_layer_directory_migration_plan_20260519.md
- docs/assessments/Four_Layer_Service_Flow_Map_20260519.md
- docs/assessments/Core_vs_Supporting_Service_Reclassification_20260519.md

执行目标：
- 按计划逐步把当前 app/services 平铺结构迁移为四层结构：
  1. runtime_core
  2. runtime_infrastructure
  3. intent_ops_governance
  4. quality_feedback_loop

优先执行范围：
- 先执行 Batch 1 + Batch 2。
- Batch 1: 新增 app/runtime_core/turn_processor.py，把 app/api/sessions.py 中 /sessions/{session_id}/turns 的业务编排抽入 TurnProcessor。
- Batch 2: 迁移 Runtime Core 相关 service 到 app/runtime_core/ 下，并保留 app/services 下的兼容 shim。

执行约束：
- 不改变 API response contract。
- 不调整 intent 配置。
- 不优化识别算法。
- 不删除 app/services 兼容层，除非计划明确进入 Phase 8。
- 每阶段完成后运行文档中指定的测试命令。
- 遇到 monkeypatch 旧路径时，优先改测试到新真实路径。

当前基线：
- pytest -q: 47 passed, 2 warnings
- build_intent_index: vector_backend=sqlite-vec, sqlite_vec_status=success
- run_eval: top1_accuracy=0.9, top3_hit_rate=0.9, slot_accuracy=1.0

完成汇报需要包含：
- 已完成 phase
- 移动/新增的文件
- 更新的 import 路径
- 运行过的测试命令和结果
- 尚未执行的下一 phase
```

---

## 11. 交接充分性检查

这份文档作为执行交接手册时，应满足以下检查项：

| 检查项 | 状态 |
| :--- | :--- |
| 是否说明为什么迁移 | 已覆盖 |
| 是否给出目标目录结构 | 已覆盖 |
| 是否列出当前文件到目标文件的映射 | 已覆盖 |
| 是否说明分阶段执行顺序 | 已覆盖 |
| 是否说明每阶段验收命令 | 已覆盖 |
| 是否说明兼容 shim 策略 | 已覆盖 |
| 是否列出关键 monkeypatch/import 风险 | 已覆盖 |
| 是否说明不要做哪些事 | 已覆盖 |
| 是否给出新线程启动提示 | 已覆盖 |
| 是否说明完成判定 | 已覆盖 |

剩余需要执行者现场确认的内容：
- 当前工作树是否有其他用户改动。
- 最新测试结果是否仍与本文基线一致。
- 是否只执行 `Batch 1 + Batch 2`，还是继续推进完整迁移。
