"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

import math
from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    out = {"both_pass": 0, "both_fail": 0, "fixed": 0, "broken": 0}
    for cid in before.keys() & after.keys():
        b, a = bool(before[cid]), bool(after[cid])
        if b and a:
            out["both_pass"] += 1
        elif not b and not a:
            out["both_fail"] += 1
        elif a:
            out["fixed"] += 1
        else:
            out["broken"] += 1
    return out


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    if n == 0:
        return 1.0
    k = min(fixed, broken)
    tail = sum(comb(n, i) for i in range(k + 1)) / 2 ** n     # chỉ dùng hai ô lệch
    return min(1.0, 2 * tail)                                  # hai phía: nhân đôi đuôi nhỏ, chặn ở 1


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    b, a, f = (str(s or "").strip() for s in (sha_before, sha_after, frozen_sha))
    return bool(f) and b == f and a == f


def _delta(after_v, before_v) -> float:
    d = after_v - before_v
    return d if math.isinf(d) or math.isnan(d) else round(d, 4)


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    b_cases, a_cases = before["case_pass_hat_k"], after["case_pass_hat_k"]
    paired = paired_table(b_cases, a_cases)
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": round(mcnemar_exact_p(paired["fixed"], paired["broken"]), 6),
        "delta_pass_hat_k": _delta(after["pass_hat_k"], before["pass_hat_k"]),
        "delta_cost_per_solved_vnd": _delta(after["cost_per_solved_vnd"], before["cost_per_solved_vnd"]),
        "regressed_cases": sorted(c for c in b_cases.keys() & a_cases.keys() if b_cases[c] and not a_cases[c]),
    }
