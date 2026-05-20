class AgentAssistGenerator:
    def generate(self, conversation_state: dict, intent_config: dict) -> dict:
        missing_slots = conversation_state.get("missing_slots", [])
        clarification_questions = intent_config.get("clarification_questions", [])

        recommended_questions = [
            question["question"]
            for question in clarification_questions
            if question.get("slot") in missing_slots and question.get("question")
        ]

        return {
            "agent_assist": {
                "primary_intent": conversation_state.get("current_primary_intent"),
                "recommended_questions": recommended_questions,
                "related_knowledge_preview": intent_config.get("related_knowledge", [])[:3],
                "compliance_notes": intent_config.get("compliance_notes", []),
            }
        }
