import re


class SlotExtractor:
    def extract(self, text: str, current_slots: dict) -> dict:
        slots_update = {}

        if "手机银行" in text:
            slots_update["channel"] = {"value": "mobile_banking", "source_text": "手机银行"}
        if any(keyword in text for keyword in ["新手机", "换手机", "新设备"]):
            slots_update["new_device_login"] = {"value": True, "source_text": text}
        if any(keyword in text for keyword in ["安全风险", "限制交易"]):
            slots_update["error_message"] = {"value": "security_risk_limit", "source_text": text}
        if any(keyword in text for keyword in ["两个人都不行", "都不行", "所有转账"]):
            slots_update["all_transfer_failed"] = {"value": True, "source_text": text}

        amount_match = re.search(r"(\d{3,6})", text)
        if amount_match:
            slots_update["amount"] = {"value": int(amount_match.group(1)), "source_text": amount_match.group(1)}
        elif "两千" in text:
            slots_update["amount"] = {"value": 2000, "source_text": "两千"}

        if "人脸验证" in text:
            slots_update["face_verification_done"] = {"value": True, "source_text": "人脸验证"}
        if any(keyword in text for keyword in ["没有改手机号", "没改手机号"]):
            slots_update["mobile_changed"] = {"value": False, "source_text": text}
        if any(keyword in text for keyword in ["马上解除", "能不能马上解除", "急着转账"]):
            slots_update["customer_goal"] = {"value": "release_limit", "source_text": text}

        merged_slots = dict(current_slots)
        merged_slots.update(slots_update)

        return {
            "slots_update": slots_update,
            "merged_slots": merged_slots,
            "missing_slots": [],
            "next_best_questions": [],
        }
