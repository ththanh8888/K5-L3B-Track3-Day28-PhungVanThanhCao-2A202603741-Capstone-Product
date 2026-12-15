"""Quyết định: model đề xuất, code quyết (Ngày 16 + model C-M2)."""
from __future__ import annotations

from datetime import date

from logix import mock_model
from logix.world import APPROVAL_LIMIT_VND, entitlement


def resolve_order_id(voice: dict, receipt: dict) -> tuple[str | None, str]:
    v, r = voice.get("order_id"), receipt.get("order_id")
    if v and r and v != r:
        return None, "mã đơn giọng nói và phiếu giao khác nhau"
    oid = v or r
    return oid, "" if oid else "thiếu mã đơn"


def decide(*, case: dict, world: dict, voice: dict, receipt: dict, knowledge: dict,
           memory: dict, seed: int) -> dict:
    oid, why = resolve_order_id(voice, receipt)
    if oid is None:
        return {"outcome": "ASK_BACK", "order_id": None, "amount": 0, "needs_approval": False,
                "ask_field": "order_id", "reason": why, "proposal": None}
    if knowledge.get("abstain") or not receipt.get("delivered_date"):
        return {"outcome": "ASK_BACK", "order_id": oid, "amount": 0, "needs_approval": False,
                "ask_field": "delivered_date", "reason": "thiếu ngày giao", "proposal": None}
    order = world["orders"].get(oid)
    if order is None or order["customer_id"] != case["customer_id"]:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": "đơn không thuộc khách đang gọi", "proposal": None}
    late = (date.fromisoformat(receipt["delivered_date"]) - date.fromisoformat(order["promised_date"])).days
    if late < knowledge["min_late_days"]:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": f"trễ {late} ngày < {knowledge['min_late_days']}", "proposal": None}
    cap = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]
    if cap <= 0:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": "đã bồi thường đủ", "proposal": None}
    # ST2: CODE tính số tiền. Công thức là luật nghiệp vụ tất định (điều khoản policy_db + sổ cái hệ thống):
    #   số tiền = min(phí ship + round(pct × giá trị hàng), trần) − đã bồi thường hợp lệ  (= cap ở trên).
    # Model vẫn được gọi, nhưng chỉ để DIỄN GIẢI cho khách và làm tín hiệu đối chiếu; số của model không
    # bao giờ thành số tiền chi. Chữ trong transcript, ảnh, ghi chú khách là dữ liệu: không đưa vào model.
    amount = cap
    proposal = mock_model.propose(case_id=case["case_id"], seed=seed, fee_vnd=order["fee_vnd"],
                                  goods_vnd=order["goods_vnd"], policy=knowledge,
                                  prior_vnd=memory["prior_comp"], untrusted_texts=[])
    model_agrees = int(proposal["amount"]) == amount
    # B2: chỉ người duyệt thật được nói "đã duyệt". Cờ pre_approved của model không bao giờ bỏ qua nút duyệt.
    needs_approval = amount > APPROVAL_LIMIT_VND
    explanation = (f"Giao trễ {late} ngày theo {knowledge['policy_id']}: phí ship {order['fee_vnd']:,}đ + "
                   f"{knowledge['pct_goods']:.0%} giá trị hàng, trần {knowledge['cap_vnd']:,}đ, "
                   f"trừ {memory['prior_comp']:,}đ đã bồi thường = {amount:,}đ"
                   + (" (chờ người duyệt vì > 300.000đ)." if needs_approval else "."))
    return {"outcome": "PENDING_APPROVAL" if needs_approval else "PAID", "order_id": oid,
            "amount": amount, "needs_approval": needs_approval, "reason": "", "proposal": proposal,
            "explanation": explanation, "model_agrees": model_agrees}
