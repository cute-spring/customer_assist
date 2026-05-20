from dataclasses import dataclass
from functools import partial
import json
from pathlib import Path
from typing import Any

from app.quality_feedback_loop import feedback_store
from app.runtime_core.assist.agent_assist_generator import AgentAssistGenerator
from app.runtime_core.assist.debug_trace_collector import DebugTraceCollector
from app.runtime_core.context_builder import ContextBuilder
from app.runtime_core.decision.intent_decision_lite import IntentDecisionLite
from app.runtime_core.decision.slot_extractor import SlotExtractor
from app.runtime_core.recall.candidate_merger import CandidateMerger
from app.runtime_core.recall.keyword_recall import KeywordRecallService
from app.runtime_core.recall.reranking_service import RerankingService
from app.runtime_core.recall.vector_recall import VectorRecallService
from app.runtime_core.turn_processor import TurnProcessor
from app.runtime_infrastructure.config.intent_config_loader import IntentConfigLoader
from app.runtime_infrastructure.config.intent_index_builder import IntentIndexBuilder
from app.runtime_infrastructure.config.intent_status_provider import JsonIntentStatusProvider
from app.runtime_infrastructure.config.keyword_index_provider import JsonKeywordIndexProvider
from app.runtime_infrastructure.providers.model_provider import get_embedding_provider, get_reranker_provider
from app.runtime_infrastructure.runtime import state_manager, transcript_store
from app.runtime_infrastructure.stores.sqlite_vec_store import SqliteVecStore
from app.settings import INDEX_DIR


REQUIRED_INDEX_FILES = (
    "keyword_index.json",
    "vector_index.json",
    "intent_status.json",
    "strong_triggers.json",
)


@dataclass(frozen=True)
class RuntimeSessionApplication:
    turn_processor: TurnProcessor
    state_manager: object
    transcript_store: object
    examples_dir: Path

    def create_session(self) -> dict[str, Any]:
        return self.state_manager.create_session()

    def get_state(self, session_id: str) -> dict[str, Any]:
        return self.state_manager.get_state(session_id)

    def patch_state(self, session_id: str, patch: dict[str, Any]) -> dict[str, Any]:
        return self.state_manager.apply_state_patch(session_id, patch)

    def append_transcript(self, session_id: str, turn: dict[str, Any]) -> dict[str, Any]:
        self.state_manager.get_state(session_id)
        self.transcript_store.append_turn(session_id, turn)
        return {"session_id": session_id, "appended": True}

    def get_transcript(self, session_id: str) -> dict[str, Any]:
        self.state_manager.get_state(session_id)
        return {"session_id": session_id, "turns": self.transcript_store.get_full_transcript(session_id)}

    def process_turn(self, session_id: str, turn: dict[str, Any]) -> dict[str, Any]:
        return self.turn_processor.process_turn(session_id, turn)

    def list_sample_dialogues(self) -> dict[str, list[dict[str, Any]]]:
        samples: list[dict[str, Any]] = []
        if not self.examples_dir.exists():
            return {"samples": samples}

        for path in sorted(self.examples_dir.glob("*.json")):
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            if not isinstance(payload, list):
                continue

            valid_turns = True
            for turn in payload:
                if not isinstance(turn, dict):
                    valid_turns = False
                    break
                if not isinstance(turn.get("speaker"), str) or not isinstance(turn.get("text"), str):
                    valid_turns = False
                    break
            if not valid_turns:
                continue

            samples.append(
                {
                    "id": path.stem,
                    "name": path.stem.replace("_", " "),
                    "turn_count": len(payload),
                    "turns": payload,
                }
            )

        return {"samples": samples}


@dataclass(frozen=True)
class RuntimeFeedbackApplication:
    state_manager: object
    feedback_store: object

    def submit_feedback(self, session_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        self.state_manager.get_state(session_id)
        feedback_payload = dict(payload)
        feedback_payload["session_id"] = session_id
        self.feedback_store.append(session_id, feedback_payload)
        return {"session_id": session_id, "saved": True}


@dataclass(frozen=True)
class RuntimeApplication:
    session_app: RuntimeSessionApplication
    feedback_app: RuntimeFeedbackApplication

    @property
    def turn_processor(self) -> TurnProcessor:
        return self.session_app.turn_processor

    def create_session(self) -> dict[str, Any]:
        return self.session_app.create_session()

    def get_state(self, session_id: str) -> dict[str, Any]:
        return self.session_app.get_state(session_id)

    def patch_state(self, session_id: str, patch: dict[str, Any]) -> dict[str, Any]:
        return self.session_app.patch_state(session_id, patch)

    def append_transcript(self, session_id: str, turn: dict[str, Any]) -> dict[str, Any]:
        return self.session_app.append_transcript(session_id, turn)

    def get_transcript(self, session_id: str) -> dict[str, Any]:
        return self.session_app.get_transcript(session_id)

    def submit_feedback(self, session_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        return self.feedback_app.submit_feedback(session_id, payload)

    def process_turn(self, session_id: str, turn: dict[str, Any]) -> dict[str, Any]:
        return self.session_app.process_turn(session_id, turn)

    def list_sample_dialogues(self) -> dict[str, list[dict[str, Any]]]:
        return self.session_app.list_sample_dialogues()


def ensure_runtime_index(index_dir: Path = INDEX_DIR) -> None:
    if all((index_dir / filename).exists() for filename in REQUIRED_INDEX_FILES):
        return
    IntentIndexBuilder(output_dir=index_dir).build()


def create_runtime_application() -> RuntimeApplication:
    ensure_runtime_index()
    intent_catalog = IntentConfigLoader()
    vector_store = SqliteVecStore(INDEX_DIR / "vector_index.sqlite")
    turn_processor = TurnProcessor(
        intent_catalog=intent_catalog,
        intent_status_provider=JsonIntentStatusProvider(index_dir=INDEX_DIR),
        state_manager_dep=state_manager,
        transcript_store_dep=transcript_store,
        context_builder_cls=ContextBuilder,
        keyword_recall_cls=partial(
            KeywordRecallService,
            keyword_index_provider=JsonKeywordIndexProvider(index_dir=INDEX_DIR),
        ),
        vector_recall_cls=partial(
            VectorRecallService,
            embedding_provider=get_embedding_provider(),
            vector_store=vector_store,
        ),
        candidate_merger_cls=CandidateMerger,
        reranking_service_cls=partial(
            RerankingService,
            reranker_provider=get_reranker_provider(),
            intent_catalog=intent_catalog,
        ),
        slot_extractor_cls=SlotExtractor,
        intent_decision_cls=IntentDecisionLite,
        agent_assist_generator_cls=AgentAssistGenerator,
        debug_trace_collector_cls=DebugTraceCollector,
    )
    session_app = RuntimeSessionApplication(
        turn_processor=turn_processor,
        state_manager=state_manager,
        transcript_store=transcript_store,
        examples_dir=Path(__file__).resolve().parents[1] / "examples",
    )
    feedback_app = RuntimeFeedbackApplication(
        state_manager=state_manager,
        feedback_store=feedback_store,
    )
    return RuntimeApplication(session_app=session_app, feedback_app=feedback_app)


runtime_application = create_runtime_application()
