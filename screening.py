"""Paper-only sensitivity test for a pre-race exclusion hypothesis."""
import argparse
import itertools
import json
import math
from pathlib import Path


def screen(odds, excluded, q):
    """Compare the same top-three model before and after changing P(no excluded horse)."""
    horses = sorted(odds)
    excluded = set(excluded)
    if len(horses) < 4 or not excluded or not excluded <= set(horses) or len(horses) - len(excluded) < 3:
        raise ValueError("Need known excluded horses and at least three non-excluded runners")
    if any(not math.isfinite(v) or v < 1 for v in odds.values()):
        raise ValueError("Use finite decimal win odds >= 1")
    if not math.isfinite(q) or not 0 <= q <= 1:
        raise ValueError("q must be between 0 and 1")
    w = {h: 1 / odds[h] for h in horses}
    total = math.fsum(w.values())
    def rows():
        for a, b, c in itertools.permutations(horses, 3):
            probability = (w[a] / total * w[b] / (total - w[a])
                           * w[c] / (total - w[a] - w[b]))
            yield a, b, c, probability, excluded.isdisjoint((a, b, c))

    scenarios = list(rows())
    base_q = math.fsum(p for _, _, _, p, clean in scenarios if clean)
    complement = math.fsum(p for _, _, _, p, clean in scenarios if not clean)
    before = {h: {"win": 0., "top3": 0.} for h in horses}
    after = {h: {"win": 0., "top3": 0.} for h in horses}
    for a, b, c, p, clean in scenarios:
        adjusted = p * (q / base_q if clean else (1 - q) / complement)
        before[a]["win"] += p
        after[a]["win"] += adjusted
        for horse in (a, b, c):
            before[horse]["top3"] += p
            after[horse]["top3"] += adjusted
    return {
        "market_model_q": base_q, "assumed_q": q,
        "runners": {
            h: {
                "market": before[h], "adjusted": after[h],
                "win_break_even_at_snapshot": 1 / odds[h],
            }
            for h in horses
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    payload = json.loads(args.snapshot.read_text(encoding="utf-8"))
    results = screen(payload["win_odds"], payload["excluded"], payload["q"])
    print(json.dumps({"race_id": payload["race_id"], **results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
