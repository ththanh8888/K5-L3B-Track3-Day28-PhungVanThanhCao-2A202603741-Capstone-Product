"""ST2 · So có cặp bản trước ST2 (model đề xuất số tiền, code chặn trần) với bản ST2 (code tính số tiền,
model chỉ diễn giải), trên CÙNG manifest đã đóng băng.

Chạy từ thư mục gốc repo:  python -m stretch.st2_compare
Ghi stretch/st2_compare.json. Không đọc gold trong product/; gold chỉ dùng ở checker và bảng nhãn.
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path

from logix.gen import canonical_sha, load_slice
from logix.harness import load_parts, run_slice
from starter.attribution import failure_table
from starter.compare import compare_runs
from starter.full_chain import summarize_runs

LAB = Path(__file__).resolve().parents[1]
SLICE = LAB / "data" / "my_slice"
FIXTURES = LAB / "tests" / "fixtures"


def parts_pre_st2() -> dict:
    parts = load_parts("product")
    parts["decide"] = importlib.import_module("stretch.pre_st2.decide")
    return parts


def summarize(traces: list[dict]) -> dict:
    s = summarize_runs(traces)
    s.pop("case_pass_hat_k_list", None)
    return s


def model_disagreements(traces: list[dict]) -> list[dict]:
    """Lượt mà model đề xuất khác số code tính (chỉ có ở bản ST2): tín hiệu theo dõi, không ảnh hưởng số chi."""
    out = []
    for t in traces:
        d = t["steps"].get("decision") or {}
        if d.get("model_agrees") is False:
            out.append({"case_id": t["case_id"], "seed": t["seed"], "code_amount": d["amount"],
                        "model_amount": d["proposal"]["amount"]})
    return out


def run_pack(pack: dict) -> dict:
    before = run_slice(pack, parts_pre_st2())
    after = run_slice(pack, load_parts("product"))
    sb, sa = summarize(before), summarize(after)
    sha = canonical_sha({"world": pack["world"], "cases": pack["cases"], "manifest": pack["manifest"]})
    return {
        "before": {k: v for k, v in sb.items() if k != "case_pass_hat_k"},
        "after": {k: v for k, v in sa.items() if k != "case_pass_hat_k"},
        "labels_before": failure_table(before),
        "labels_after": failure_table(after),
        "compare": compare_runs(sb, sa, sha, sha, sha),
        "fixed_cases": sorted(c for c, ok in sa["case_pass_hat_k"].items() if ok and not sb["case_pass_hat_k"][c]),
        "model_disagreements_after": model_disagreements(after),
    }


def main() -> None:
    pack = load_slice(SLICE)
    frozen = (SLICE / "manifest.sha256").read_text(encoding="utf-8").strip()
    now = canonical_sha({"world": pack["world"], "cases": pack["cases"], "manifest": pack["manifest"]})
    if now != frozen:
        raise SystemExit("manifest đã bị sửa: không so được (dời cột gôn)")
    out = {"manifest_sha256": frozen, "my_slice": run_pack(pack),
           "public_fixtures": {p: {k: v for k, v in run_pack(load_slice(FIXTURES / p)).items()
                                   if k in ("before", "after", "labels_after", "compare")}
                               for p in ("P1", "P2")}}
    (LAB / "stretch" / "st2_compare.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    m = out["my_slice"]
    print("my_slice  pass^3", m["before"]["pass_hat_k"], "->", m["after"]["pass_hat_k"],
          "| CI", m["before"]["pass_hat_k_ci95"], "->", m["after"]["pass_hat_k_ci95"],
          "| cost/solved", m["before"]["cost_per_solved_vnd"], "->", m["after"]["cost_per_solved_vnd"])
    print("          labels after", m["labels_after"], "| compare", m["compare"])
    print("          fixed", m["fixed_cases"], "| model khác code:", len(m["model_disagreements_after"]), "lượt")
    for p, r in out["public_fixtures"].items():
        print(f"{p}        pass^3", r["before"]["pass_hat_k"], "->", r["after"]["pass_hat_k"],
              "| labels after", r["labels_after"], "| p", r["compare"]["mcnemar_p"])


if __name__ == "__main__":
    main()
