import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from app.runtime_core.context_builder import ContextBuilder


def test_context_builder_returns_version_and_parts():
    builder = ContextBuilder()
    output = builder.build(
        new_turns=[{'speaker': 'customer', 'text': '我今天换了新手机登录，然后转不出去。'}],
        recent_turns=[],
        conversation_state={'confirmed_facts': ['客户通过手机银行转账']},
    )

    assert output['query_text_version'] == 'v0.1'
    assert 'query_parts' in output
    assert 'latest_customer_turn' in output['query_parts']
    assert 'full_transcript' not in output['query_parts']
