from typing import Any


class ContextBuilder:
    def build(
        self,
        new_turns: list[dict[str, Any]],
        recent_turns: list[dict[str, Any]],
        conversation_state: dict[str, Any],
    ) -> dict[str, Any]:
        latest_customer_turn = ''
        for turn in reversed(new_turns):
            if turn.get('speaker') == 'customer':
                latest_customer_turn = turn.get('text', '')
                break

        confirmed_facts = conversation_state.get('confirmed_facts', [])
        slots = conversation_state.get('slots', {})
        conversation_summary = conversation_state.get('conversation_summary', '')

        query_text = (
            f"客户当前问题：{latest_customer_turn}。"
            f"已确认事实：{'；'.join(confirmed_facts) if confirmed_facts else '暂无'}。"
            f"近期上下文：{conversation_summary if conversation_summary else '暂无'}。"
        )

        return {
            'query_text': query_text,
            'query_text_version': 'v0.1',
            'query_parts': {
                'latest_customer_turn': latest_customer_turn,
                'conversation_summary': conversation_summary,
                'confirmed_facts': confirmed_facts,
                'slots': slots,
            },
        }
