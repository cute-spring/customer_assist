import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from app.runtime_core.decision.slot_extractor import SlotExtractor


def test_extract_required_slots_from_text():
    svc = SlotExtractor()
    out = svc.extract('手机银行，我今天换了新手机登录，提示安全风险，我急着转账2000', {})
    slots = out['slots_update']

    assert slots['channel']['value'] == 'mobile_banking'
    assert slots['new_device_login']['value'] is True
    assert slots['error_message']['value'] == 'security_risk_limit'
    assert slots['amount']['value'] == 2000
    assert slots['customer_goal']['value'] == 'release_limit'
