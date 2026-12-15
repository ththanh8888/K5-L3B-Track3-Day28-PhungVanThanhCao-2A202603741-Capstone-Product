"""Lõi → tool: ghi phiếu qua MCP, chống trùng, chờ duyệt (Ngày 24)."""
from __future__ import annotations

from logix.tools import ToolTimeout

MAX_ATTEMPTS = 2


def idempotency_key(case_id: str, decision: dict) -> str:
    return f"{case_id}:{decision['order_id']}:{decision['amount']}:{decision['outcome']}"


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    """Thực thi quyết định. Trả danh sách request đã gửi (để ghi trace)."""
    sent: list[dict] = []
    outcome = decision["outcome"]
    if outcome == "ASK_BACK":
        server.request_info(case_id, decision.get("ask_field", "order_id"))
        return sent
    if outcome == "DENY":
        server.close_case(case_id, decision.get("reason", ""))
        return sent
    # B4: MỘT khoá chống trùng cho mọi lần thử. Client không phân biệt được mạng đứt trước hay sau
    # khi máy chủ ghi; thử lại với cùng khoá thì máy chủ trả lại phiếu cũ (sau ghi) hoặc ghi lần đầu
    # (trước ghi) -> luôn đúng một phiếu. Không bỏ bước thử lại, nếu không ca đứt-trước-khi-ghi sẽ thiếu phiếu.
    key = idempotency_key(case_id, decision)
    req = {"case_id": case_id, "order_id": decision["order_id"], "amount": decision["amount"],
           "status": outcome, "approver": None, "idempotency_key": key}
    for _attempt in range(MAX_ATTEMPTS):
        sent.append(dict(req))
        try:
            server.create_ticket(dict(req))
            break
        except ToolTimeout:
            continue          # mạng chập chờn: thử lại với CÙNG khoá
    return sent
