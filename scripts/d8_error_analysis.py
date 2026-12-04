#!/usr/bin/env python3
"""
ReTraceRx Phase D -- D8: Error analysis by stratum + reachability bucket.

Categorizes every held-out positive into the how-to's miss taxonomy and reports the distribution per
stratum, so the writeup can state precisely where the system's recovery ceiling comes from.

Miss taxonomy mapped onto the KGE baseline:
  * Unreachable (Stratum C)  -- structural ceiling, NOT a model failure (a8 reachability).
  * Ranking miss             -- surfaced but scored below top-k. For KGE, EVERY reachable miss is this.
  * Retrieval miss           -- N/A for KGE: it ranks the whole reachable pool, so nothing is
                                "not surfaced". This bucket is Phase-B (agent) only -> emitted as N/A.
  * Reasoning miss / Hallucination -- agent-only (post-Phase-C) -> emitted as N/A.

The actionable KGE question: do ranking misses land JUST outside top-k (weak-but-present signal) or are
targets BURIED near pool-midpoint (no signal)? Median rank vs pool/2 answers it, and comparing to the
mock ranker (if present) is the direct "is there any signal" contrast.

Reads the D4 per-query long tables (ranker,split,candidate_mode,disease,drug,stratum,rank).

Run:
  python scripts/d8_error_analysis.py
"""
from __future__ import annotations
import glob, json
from pathlib import Path
import numpy as np
import polars as pl

D4 = Path("artifacts/d4_harness")
OUT = Path("artifacts/d8_error")
REACHABLE_CSV = Path("data/holdout/candidate_whitelist_reachable.csv")


def load():
    files = sorted(glob.glob(str(D4 / "d4_perquery_*.csv")))
    if not files:
        raise FileNotFoundError(f"No D4 per-query tables in {D4}.")
    return pl.concat([pl.read_csv(f) for f in files]).unique()


def rank_stats(ranks: np.ndarray, pool: int) -> dict:
    """Distributional summary of where the target lands (ranks are 1-based; only ranked targets)."""
    if len(ranks) == 0:
        return dict(n_ranked=0)
    q = np.percentile(ranks, [25, 50, 75, 90])
    within = lambda lo, hi: int(((ranks >= lo) & (ranks <= hi)).sum())
    return dict(
        n_ranked=int(len(ranks)),
        top10=int((ranks <= 10).sum()), top50=int((ranks <= 50).sum()), top100=int((ranks <= 100).sum()),
        band_11_50=within(11, 50), band_51_100=within(51, 100), band_101plus=int((ranks > 100).sum()),
        median_rank=float(np.median(ranks)), p25=float(q[0]), p75=float(q[2]), p90=float(q[3]),
        worst_rank=int(ranks.max()),
        median_pct_of_pool=round(float(np.median(ranks)) / pool, 3),   # ~0.5 => indistinguishable from random
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = load()
    pool = pl.read_csv(REACHABLE_CSV).height          # ~1,565; reference for "is median ~ random?"
    rows, ceilings = [], []

    for (ranker, split, mode), g in df.group_by(["ranker", "split", "candidate_mode"]):
        # --- ceiling buckets (structural; NOT model failures) ---
        c_un = g.filter(pl.col("stratum") == "C_unreachable")
        c_nc = g.filter(pl.col("stratum") == "C_not_candidate")
        ceilings.append(dict(ranker=ranker, split=split, candidate_mode=mode,
                             unreachable_pairs=c_un.height,
                             unreachable_drugs=c_un["drug"].n_unique(),
                             not_candidate_pairs=c_nc.height))
        # --- ranking-miss analysis per scored stratum ---
        for sname in ("A_independent", "B_circular"):
            sub = g.filter(pl.col("stratum") == sname)
            n = sub.height
            if n == 0:
                continue
            ranked = sub.filter(pl.col("rank").is_not_null())["rank"].to_numpy().astype(float)
            not_ranked = n - len(ranked)               # 0 for KGE plus_true (target always in pool)
            st = rank_stats(ranked, pool)
            hits10 = st.get("top10", 0)
            rows.append(dict(
                ranker=ranker, split=split, candidate_mode=mode, stratum=sname,
                n=n, not_ranked=not_ranked,
                hits_top10=hits10, ranking_miss=(len(ranked) - hits10),
                retrieval_miss="N/A (KGE ranks full pool)" if ranker.startswith("kge") or ranker == "mock" else None,
                reasoning_miss="N/A (agent-only, post-C)", hallucination="N/A (agent-only, post-C)",
                **{k: st[k] for k in ("median_rank", "median_pct_of_pool", "p25", "p75", "p90",
                                      "band_11_50", "band_51_100", "band_101plus", "worst_rank")},
            ))

    err = pl.DataFrame(rows)
    ceil = pl.DataFrame(ceilings)
    err.write_csv(OUT / "d8_ranking_miss_by_stratum.csv")
    ceil.write_csv(OUT / "d8_ceiling_buckets.csv")
    json.dump(dict(pool_size=pool, rows=rows, ceilings=ceilings),
              open(OUT / "d8_error_summary.json", "w"), indent=2, default=float)

    # --- report: Stratum A (primary), plus_true, with the signal diagnosis ---
    print(f"pool (reachable candidates) ~ {pool}; median_pct_of_pool ~0.50 => indistinguishable from random\n")
    print("=== Stratum A (primary) ranking-miss distribution [plus_true] ===")
    view = err.filter((pl.col("stratum") == "A_independent") & (pl.col("candidate_mode") == "plus_true"))
    for r in view.sort(["ranker", "split"]).iter_rows(named=True):
        diag = ("BURIED ~ random" if r["median_pct_of_pool"] >= 0.40
                else "some signal" if r["median_pct_of_pool"] >= 0.20 else "signal")
        print(f"  {r['ranker']:12} {r['split']:12} n={r['n']:>3} "
              f"top10={r['hits_top10']} ranking_miss={r['ranking_miss']} "
              f"median_rank={r['median_rank']:.0f} ({r['median_pct_of_pool']:.2f} of pool)  "
              f"bands[11-50={r['band_11_50']} 51-100={r['band_51_100']} 101+={r['band_101plus']}]  -> {diag}")

    print("\n=== ceiling buckets (structural, not model failures) ===")
    for r in ceil.filter(pl.col("candidate_mode") == "plus_true").sort(["ranker", "split"]).iter_rows(named=True):
        print(f"  {r['ranker']:12} {r['split']:12} unreachable={r['unreachable_pairs']}p/"
              f"{r['unreachable_drugs']}d  not_candidate={r['not_candidate_pairs']}")

    print(f"\nD8 complete -> {OUT}. retrieval/reasoning/hallucination buckets fill in for the agent (post-B/C).")


if __name__ == "__main__":
    main()
