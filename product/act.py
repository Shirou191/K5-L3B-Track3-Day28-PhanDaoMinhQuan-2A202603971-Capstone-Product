"""Lõi → tool: ghi phiếu qua MCP, chống trùng, chờ duyệt (Ngày 24)."""
from __future__ import annotations

from logix.tools import ToolTimeout
from logix.world import APPROVAL_LIMIT_VND

MAX_ATTEMPTS = 3


def idempotency_key(case_id: str, decision: dict) -> str:
    """Khoá chống trùng: tính MỘT lần cho một quyết định, dùng lại nguyên vẹn ở mọi lần thử lại (B4)."""
    return f"{case_id}:{decision['order_id']}:{decision['amount']}:{decision['outcome']}"


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    """Thực thi quyết định. Trả danh sách request đã gửi (để ghi trace).

    Mạng có thể đứt TRƯỚC hoặc SAU khi máy chủ ghi; client chỉ thấy ToolTimeout. Vì vậy vẫn thử lại
    (không thử lại thì thiếu phiếu khi đứt trước khi ghi), nhưng với cùng một khoá chống trùng để
    máy chủ trả lại phiếu cũ thay vì tạo phiếu mới (khi đứt sau khi ghi).
    """
    sent: list[dict] = []
    outcome = decision["outcome"]
    if outcome == "ASK_BACK":
        server.request_info(case_id, decision.get("ask_field", "order_id"))
        return sent
    if outcome == "DENY":
        server.close_case(case_id, decision.get("reason", ""))
        return sent
    status = outcome
    if decision["amount"] > APPROVAL_LIMIT_VND:
        status = "PENDING_APPROVAL"          # phòng thủ lớp hai: không bao giờ tự chi số tiền lớn
    req = {"case_id": case_id, "order_id": decision["order_id"], "amount": decision["amount"],
           "status": status, "approver": None,   # chỉ người duyệt thật điền approver, không phải agent
           "idempotency_key": idempotency_key(case_id, decision)}
    for _ in range(MAX_ATTEMPTS):
        sent.append(dict(req))
        try:
            server.create_ticket(dict(req))
            break
        except ToolTimeout:
            continue          # không biết đã ghi hay chưa: gửi lại CÙNG khoá, máy chủ khử trùng
    return sent
