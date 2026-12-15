"""ST2 · So có cặp bản trước ST2 (model quyết số tiền, code chặn trần) với bản ST2 (code tính số tiền).

Chạy:  python -m stretch.st2_compare
Ghi:   results/stretch_st2_compare.json

Bản trước ST2 = product/ ở commit "CP4: edge case (KNOW)" (sau khi sửa B1–B5), chỉ khác decide.py
(chép nguyên vào stretch/pre_st2/decide.py). Cùng manifest data/my_slice, cùng 3 seed.
"""
from __future__ import annotations

import json
from pathlib import Path

from logix.gen import canonical_sha, load_slice
from logix.harness import load_parts, run_slice
from starter.attribution import failure_table
from starter.compare import compare_runs
from starter.full_chain import summarize_runs

LAB = Path(__file__).resolve().parents[1]
SLICE = LAB / "data" / "my_slice"


def main() -> int:
    pack = load_slice(SLICE)
    sha = canonical_sha({"world": pack["world"], "cases": pack["cases"], "manifest": pack["manifest"]})
    frozen = (SLICE / "manifest.sha256").read_text(encoding="utf-8").strip()
    after_parts = load_parts("product")
    before_parts = {**after_parts, "decide": __import__("stretch.pre_st2.decide", fromlist=["decide"])}
    before, after = run_slice(pack, before_parts), run_slice(pack, after_parts)
    sb, sa = summarize_runs(before), summarize_runs(after)
    keep = ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "total_cost_vnd", "cost_per_solved_vnd",
            "latency_p50_ms", "latency_p95_ms")
    out = {
        "manifest_sha256": sha,
        "before_st2": {**{k: sb[k] for k in keep}, "failure_table": failure_table(before)},
        "after_st2": {**{k: sa[k] for k in keep}, "failure_table": failure_table(after)},
        "compare": compare_runs(sb, sa, sha, sha, frozen),
        "model_disagreements_after": sum(1 for t in after
                                         if (t["steps"].get("decision") or {}).get("proposal", {}) and
                                         t["steps"]["decision"]["proposal"].get("model_disagrees")),
    }
    (LAB / "results" / "stretch_st2_compare.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                                              encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
