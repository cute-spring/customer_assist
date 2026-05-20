from __future__ import annotations

from app.intent_ops_governance.authoring.csv_exchange_service import CsvExchangeService
from app.intent_ops_governance.authoring.intent_authoring_assistant_service import IntentAuthoringAssistantService
from app.intent_ops_governance.authoring.intent_editor_service import IntentEditorService
from app.intent_ops_governance.contracts import IntentCatalog
from app.intent_ops_governance.review.intent_config_validator import IntentConfigValidator
from app.intent_ops_governance.review.intent_quality_review_service import IntentQualityReviewService
from app.intent_ops_governance.review.intent_similarity_explorer_service import IntentSimilarityExplorerService
from app.intent_ops_governance.review.slot_quality_review_service import SlotQualityReviewService
from app.quality_feedback_loop.confusion_matrix_service import ConfusionMatrixService
from app.quality_feedback_loop.intent_recommendation_service import IntentRecommendationService
from app.quality_feedback_loop.model_experiment_service import ModelExperimentService
from app.quality_feedback_loop.release_gate_service import ReleaseGateService
from app.runtime_infrastructure.config.intent_config_loader import IntentConfigLoader


class OpsGovernanceApplication:
    def __init__(
        self,
        *,
        intent_catalog: IntentCatalog,
        intent_validator: IntentConfigValidator,
        intent_quality_review: IntentQualityReviewService,
        intent_editor: IntentEditorService,
        intent_authoring_assistant: IntentAuthoringAssistantService,
        intent_similarity_explorer: IntentSimilarityExplorerService,
        csv_exchange: CsvExchangeService,
        slot_quality_review: SlotQualityReviewService,
        release_gate: ReleaseGateService,
    ) -> None:
        self.intent_catalog = intent_catalog
        self.intent_validator = intent_validator
        self.intent_quality_review = intent_quality_review
        self.intent_editor = intent_editor
        self.intent_authoring_assistant = intent_authoring_assistant
        self.intent_similarity_explorer = intent_similarity_explorer
        self.csv_exchange = csv_exchange
        self.slot_quality_review = slot_quality_review
        self.release_gate = release_gate

    def review_intent(self, new_intent: dict, review_options: dict | None = None) -> dict:
        return self.intent_quality_review.review(new_intent, review_options)

    def list_intents(self) -> dict:
        return self.intent_editor.list_intents()

    def generate_intent_draft(self, business_description: str) -> dict:
        return self.intent_authoring_assistant.generate_draft(business_description)

    def find_similar_intents(self, intent_id: str, top_k: int = 10) -> dict:
        return self.intent_similarity_explorer.find_similar(intent_id=intent_id, top_k=top_k)

    def save_intent_editor_draft(self, intent: dict) -> dict:
        return self.intent_editor.save_draft(intent)

    def import_intents_csv(self, csv_path: str) -> dict:
        return self.csv_exchange.import_intents(csv_path)

    def import_eval_cases_csv(self, csv_path: str) -> dict:
        return self.csv_exchange.import_eval_cases(csv_path)

    def export_json(self, items: list[dict]) -> dict:
        return self.csv_exchange.export_json(items)

    def review_slot_quality(self, intents: list[dict]) -> dict:
        return self.slot_quality_review.review(intents)

    def evaluate_release_gate(self, new_intent: dict, eval_result: dict, overlap_resolved: bool) -> dict:
        intents = self.intent_catalog.load()
        validation = self.intent_validator.validate(intents)
        quality_review = self.intent_quality_review.review(new_intent)
        return self.release_gate.evaluate(
            candidate_intent=new_intent,
            validation=validation,
            quality_review=quality_review,
            eval_report=eval_result,
            overlap_resolved=overlap_resolved,
        )


class OpsFeedbackApplication:
    def __init__(
        self,
        *,
        confusion_matrix: ConfusionMatrixService,
        intent_recommendation: IntentRecommendationService,
        model_experiment: ModelExperimentService,
    ) -> None:
        self.confusion_matrix = confusion_matrix
        self.intent_recommendation = intent_recommendation
        self.model_experiment = model_experiment

    def build_confusion_matrix(self, cases_path: str) -> dict:
        return self.confusion_matrix.from_eval_cases(cases_path)

    def build_feedback_confusion_matrix(self, feedback_records: list[dict]) -> dict:
        return self.confusion_matrix.build(feedback_records)

    def recommend_intent_changes(self, confusion_pairs: list[dict], similar_intents: list[dict]) -> dict:
        return self.intent_recommendation.recommend(confusion_pairs, similar_intents)

    def recommend_from_feedback_records(self, feedback_records: list[dict], similar_intents: list[dict]) -> dict:
        confusion_pairs = self.build_feedback_confusion_matrix(feedback_records).get("confusion_pairs", [])
        return self.recommend_intent_changes(confusion_pairs, similar_intents)

    def compare_experiments(self, experiment: str, variants: dict) -> dict:
        return self.model_experiment.compare(experiment, variants)


class OpsApplication:
    def __init__(
        self,
        *,
        governance_app: OpsGovernanceApplication,
        feedback_app: OpsFeedbackApplication,
    ) -> None:
        self.governance_app = governance_app
        self.feedback_app = feedback_app

    def review_intent(self, new_intent: dict, review_options: dict | None = None) -> dict:
        return self.governance_app.review_intent(new_intent, review_options)

    def list_intents(self) -> dict:
        return self.governance_app.list_intents()

    def generate_intent_draft(self, business_description: str) -> dict:
        return self.governance_app.generate_intent_draft(business_description)

    def find_similar_intents(self, intent_id: str, top_k: int = 10) -> dict:
        return self.governance_app.find_similar_intents(intent_id, top_k=top_k)

    def save_intent_editor_draft(self, intent: dict) -> dict:
        return self.governance_app.save_intent_editor_draft(intent)

    def import_intents_csv(self, csv_path: str) -> dict:
        return self.governance_app.import_intents_csv(csv_path)

    def import_eval_cases_csv(self, csv_path: str) -> dict:
        return self.governance_app.import_eval_cases_csv(csv_path)

    def export_json(self, items: list[dict]) -> dict:
        return self.governance_app.export_json(items)

    def review_slot_quality(self, intents: list[dict]) -> dict:
        return self.governance_app.review_slot_quality(intents)

    def evaluate_release_gate(self, new_intent: dict, eval_result: dict, overlap_resolved: bool) -> dict:
        return self.governance_app.evaluate_release_gate(new_intent, eval_result, overlap_resolved)

    def build_confusion_matrix(self, cases_path: str) -> dict:
        return self.feedback_app.build_confusion_matrix(cases_path)

    def build_feedback_confusion_matrix(self, feedback_records: list[dict]) -> dict:
        return self.feedback_app.build_feedback_confusion_matrix(feedback_records)

    def recommend_intent_changes(self, confusion_pairs: list[dict], similar_intents: list[dict]) -> dict:
        return self.feedback_app.recommend_intent_changes(confusion_pairs, similar_intents)

    def recommend_from_feedback_records(self, feedback_records: list[dict], similar_intents: list[dict]) -> dict:
        return self.feedback_app.recommend_from_feedback_records(feedback_records, similar_intents)

    def compare_experiments(self, experiment: str, variants: dict) -> dict:
        return self.feedback_app.compare_experiments(experiment, variants)


intent_catalog = IntentConfigLoader()
intent_quality_review = IntentQualityReviewService(intent_catalog=intent_catalog)
governance_app = OpsGovernanceApplication(
    intent_catalog=intent_catalog,
    intent_validator=IntentConfigValidator(),
    intent_quality_review=intent_quality_review,
    intent_editor=IntentEditorService(
        intent_catalog=intent_catalog,
        intent_quality_review=intent_quality_review,
    ),
    intent_authoring_assistant=IntentAuthoringAssistantService(intent_catalog=intent_catalog),
    intent_similarity_explorer=IntentSimilarityExplorerService(intent_catalog=intent_catalog),
    csv_exchange=CsvExchangeService(),
    slot_quality_review=SlotQualityReviewService(),
    release_gate=ReleaseGateService(),
)
feedback_app = OpsFeedbackApplication(
    confusion_matrix=ConfusionMatrixService(),
    intent_recommendation=IntentRecommendationService(),
    model_experiment=ModelExperimentService(),
)
ops_application = OpsApplication(governance_app=governance_app, feedback_app=feedback_app)
