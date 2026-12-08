import json
from pathlib import Path


def summarize(rows):
    totals = {}
    seen = set()
    for row in sorted(rows, key=lambda row: row["race_id"]):
        mode = row["mode"]
        status = row["status"]
        if mode not in {"actual", "paper"} or status not in {"unverified", "settled", "pass"}:
            raise ValueError("invalid mode/status")
        strategy = row.get("strategy", "candidate") if mode == "paper" else None
        group = mode if strategy is None else f"paper:{strategy}"
        key = (group, row["race_id"])
        if key in seen:
            raise ValueError(f"duplicate race: {key}")
        seen.add(key)
        t = totals.setdefault(group, dict(settled=0, unverified=0, passed=0, hits=0, stake_yen=0, returned_yen=0, max_drawdown_yen=0, max_payout_yen=0, _peak_yen=0))
        if status == "pass":
            t["passed"] += 1
            continue
        if status == "unverified":
            t["unverified"] += 1
            continue
        stake, payout, refund = (row[k] for k in ("stake_yen", "payout_yen", "refund_yen"))
        if any(type(x) is not int or x < 0 for x in (stake, payout, refund)) or not stake or refund > stake:
            raise ValueError(f"invalid settled amounts: {key}")
        t["settled"] += 1
        t["stake_yen"] += stake
        t["returned_yen"] += payout + refund
        t["hits"] += payout > 0
        t["max_payout_yen"] = max(t["max_payout_yen"], payout)
        net = t["returned_yen"] - t["stake_yen"]
        t["_peak_yen"] = max(t["_peak_yen"], net)
        t["max_drawdown_yen"] = max(t["max_drawdown_yen"], t["_peak_yen"] - net)
    for t in totals.values():
        stake = t["stake_yen"]
        t.pop("_peak_yen")
        t["net_excluding_single_largest_payout_yen"] = t["returned_yen"] - stake - t["max_payout_yen"] if stake else None
        t["net_yen"] = t["returned_yen"] - stake if stake else None
        t["return_pct"] = round(t["returned_yen"] * 100 / stake, 2) if stake else None
    return totals


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description="Summarize race ledger JSONL.")
    parser.add_argument("ledger", type=Path)
    path = parser.parse_args().ledger
    print(json.dumps(summarize(json.loads(line) for line in path.read_text().splitlines() if line.strip()), indent=2))
