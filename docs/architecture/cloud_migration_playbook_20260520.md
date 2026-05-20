# Cloud Migration Playbook (LLM + Embedding + Vector DB) - 2026-05-20

## 1. Goal and Scope

This playbook defines how to replace the current lightweight local stack with cloud services for:

- LLM (generation/explanation)
- Embedding
- Vector database

It is aligned with the current four-layer architecture:

- `runtime_core`
- `runtime_infrastructure`
- `intent_ops_governance`
- `quality_feedback_loop`

And with current operational gates:

- Phase11 evidence validation
- Readiness evaluation (`local-ready` / `production-ready`)

## 2. Current Baseline

Current baseline in repo:

- Local vector retrieval uses SQLite + `sqlite-vec`
- Provider abstraction already exists (`fallback` / `openrouter`)
- Core services already support dependency injection for provider/store replacement

Existing docs to read with this playbook:

- `/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/README.md`
- `/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/architecture/customer_assist_target_architecture_20260520.md`
- `/Users/gavinzhang/ws-ai-recharge-2026/customer_assist/docs/operations/production_governance_runbook_20260520.md`

## 3. Target State (Cloud)

### 3.1 Recommended target pattern

1. Embedding provider: managed cloud embedding API.
2. Reranker provider: managed cloud reranker API (or LLM scoring fallback only if formally approved).
3. Vector store: managed vector DB (Pinecone/Qdrant/Weaviate/pgvector cluster).
4. Runtime uses provider/store interfaces from `runtime_core` contracts, implemented in `runtime_infrastructure`.

### 3.2 Non-goals

- No direct cloud SDK calls inside `runtime_core`.
- No bypass of release gates, readiness checks, or drill evidence.

## 4. Provider and Vector DB Selection Matrix

Use this matrix before implementation:

1. Latency target: p95 by region and workload.
2. Cost target: per 1k requests and monthly forecast.
3. Throughput: peak QPS + burst behavior.
4. Reliability: SLA/SLO, rate-limit behavior, timeout semantics.
5. Security: key management, audit logs, data residency.
6. Feature fit: dimension size, ANN options, filtering, metadata query.

Minimum acceptance:

- Meets target SLO (`turn_error_rate`, `p95_latency_ms`) in staging drill.
- Has rollback-ready local fallback path.

## 5. Architecture Changes

## 5.1 Keep stable contracts

Do not change business semantics in `runtime_core`. Only replace implementations in `runtime_infrastructure`:

- Embedding provider adapter
- Reranker provider adapter
- Vector store adapter

## 5.2 Add cloud adapters

Create/extend these implementation modules:

1. `app/runtime_infrastructure/providers/` for cloud embedding/reranking adapters.
2. `app/runtime_infrastructure/stores/` for cloud vector DB adapter.
3. `app/runtime_application.py` wiring for environment-based selection.

## 5.3 Feature flags and routing

Introduce explicit runtime switches:

- `EMBEDDING_PROVIDER`
- `RERANKER_PROVIDER`
- `VECTOR_STORE_BACKEND`
- `PROVIDER_TIMEOUT_SEC`

Allow values like:

- `fallback`, `openrouter`, `openai`, `gcp`
- `sqlite-vec`, `pinecone`, `qdrant`, `pgvector`

## 6. Data and Index Migration Plan

## 6.1 Index schema alignment

Before migration:

1. Freeze embedding model/version.
2. Confirm vector dimension and normalization policy.
3. Confirm metadata schema (`intent_id`, `status`, version tags).

## 6.2 Backfill steps

1. Rebuild embeddings from source intent catalog.
2. Bulk upsert to cloud vector DB namespace/collection.
3. Validate count parity with local index.
4. Run semantic sanity checks on top-K recall.

## 6.3 Cutover strategy (recommended)

Use phased cutover:

1. Shadow mode: query cloud vector DB while local remains source of truth.
2. Compare candidate overlap and score stability.
3. Canary traffic: 5% -> 25% -> 50% -> 100%.
4. Keep dual-read fallback until production-ready evidence is complete.

## 7. Security and Compliance

Minimum controls:

1. Secrets in managed secret store, never in repo.
2. Key rotation runbook with owner and cadence.
3. Least-privilege API keys and network ACLs.
4. PII policy for query/transcript fields sent to providers.
5. Audit logs retained for drill/readiness evidence.

## 8. Reliability, SLO, and Observability

Required metrics (minimum):

1. `turn_error_rate`
2. `p95_latency_ms`
3. provider timeout rate
4. vector query error rate
5. fallback activation rate

Required traces/logs:

1. provider request id / response status
2. timeout/retry/abort markers
3. selected backend (`local` vs `cloud`)
4. release version and index version tag

## 9. Validation Ladder (Cloud Migration)

Execute in order:

1. `pytest -q`
2. Rebuild index/backfill command for selected backend.
3. Evaluate quality regression using `scripts/run_eval.py`.
4. Generate local evidence:
   - `python scripts/generate_phase11_local_evidence.py --output-dir docs/assessments/evidence`
5. Add staging and prod evidence records with real SLO observations:
   - `python scripts/generate_phase11_env_evidence.py ...`
6. Validate evidence:
   - `python scripts/validate_phase11_evidence.py --evidence-dir docs/assessments/evidence --report-out docs/assessments/evidence/validation_report_latest.md`
7. Evaluate readiness:
   - `python scripts/evaluate_phase11_readiness.py --evidence-dir docs/assessments/evidence --target-level production-ready --report-out docs/assessments/evidence/readiness_production_ready_latest.md`

Release only if:

- regression is green
- evidence validation passes
- readiness meets `production-ready`

## 10. Rollback Plan

Rollback triggers:

1. SLO breach above approved threshold.
2. sustained provider/vector DB failures.
3. quality drop beyond agreed eval delta.

Rollback actions:

1. switch `VECTOR_STORE_BACKEND=sqlite-vec`
2. switch `EMBEDDING_PROVIDER/RERANKER_PROVIDER` to approved fallback
3. rebuild local index if needed
4. rerun readiness and document incident evidence

## 11. Implementation Checklist

1. Provider decision and owner sign-off complete.
2. Cloud adapters implemented in `runtime_infrastructure`.
3. Env-based wiring complete in `runtime_application`.
4. Index backfill and parity checks complete.
5. Shadow/canary analysis completed and documented.
6. Staging/prod drill evidence recorded with real links and SLO.
7. Readiness report shows `production-ready`.

## 12. Suggested Repo Conventions

Recommended additions:

1. Add `docs/operations/cloud_provider_matrix.md` (vendor comparison + final decision log).
2. Add `docs/operations/cloud_cutover_runbook.md` (day-of-release steps).
3. Add a CI job for readiness ladder on every release branch.

## 13. Execution Ownership Template

Use this owner map for each migration:

1. Runtime owner: adapter implementation + runtime health.
2. Governance owner: release gate + approval records.
3. Quality owner: eval baseline + regression decision.
4. Infra/oncall owner: secrets/network/rollback readiness.

## 14. Decision Log (Fill Per Migration)

Track these fields in every migration ticket:

1. Selected embedding provider + model id + version.
2. Selected reranker provider + model id + version.
3. Selected vector DB + region + namespace strategy.
4. Target SLO thresholds and acceptance window.
5. Rollback owner and max rollback time objective.

