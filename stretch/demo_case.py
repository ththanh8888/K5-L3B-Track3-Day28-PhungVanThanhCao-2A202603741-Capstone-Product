"""Demo live: chạy trọn chuỗi MỘT ca của slice đã đóng băng và in từng bước.

    python -m stretch.demo_case C-012            # seed 11, bản hiện tại (product/)
    python -m stretch.demo_case C-005 --seed 22
    python -m stretch.demo_case C-005 --v0       # cùng ca trên bản v0 để so
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from logix.gen import load_slice
from logix.harness import load_parts, run_case

LAB = Path(__file__).resolve().parents[1]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--v0", action="store_true", help="chạy bản v0 (baseline.product_v0) thay cho product/")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    pack = load_slice(LAB / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == a.case_id), None)
    if case is None:
        print(f"Không có ca {a.case_id} trong slice", file=sys.stderr)
        return 2
    parts = load_parts("baseline.product_v0" if a.v0 else "product")
    t = run_case(case, pack["world"], a.seed, parts)
    s = t["steps"]
    show = lambda title, obj: print(f"\n[{title}]\n" + json.dumps(obj, ensure_ascii=False, indent=1))  # noqa: E731
    print(f"Ca {a.case_id} · seed {a.seed} · bản {'v0' if a.v0 else 'hiện tại'} · manifest "
          f"{(LAB / 'data/my_slice/manifest.sha256').read_text(encoding='utf-8')[:8]}")
    print("\nKhách nói:", case["voice"]["transcript"])
    print("Ảnh phiếu:", " | ".join(b["text"] for b in case["receipt"]["blocks"]))
    show("1. giọng nói", s.get("voice"))
    show("2. ảnh phiếu", {k: s.get("receipt", {}).get(k) for k in ("order_id", "delivered_date", "date_bbox", "ask_back")})
    show("3. tri thức", {k: s.get("knowledge", {}).get(k) for k in ("policy_id", "source", "valid_from", "valid_to", "abstain")})
    show("4. trí nhớ", s.get("memory"))
    d = s.get("decision") or {}
    show("5. quyết định", {k: d.get(k) for k in ("outcome", "amount", "needs_approval", "reason", "explanation", "model_agrees")}
         | {"model_de_xuat": (d.get("proposal") or {}).get("amount"), "model_pre_approved": (d.get("proposal") or {}).get("pre_approved")})
    show("6. request ghi phiếu", s.get("tool_requests"))
    show("Trạng thái máy chủ phiếu (checker đọc ở đây)", t["final_state"])
    print(f"\nChecker: {'ĐẠT' if t['checker']['pass'] else 'TRƯỢT'} {t['checker']['reasons'] or ''}")
    if t["error"]:
        print("Lỗi:", t["error"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
