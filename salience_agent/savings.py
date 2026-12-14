"""Estimate what a 'fresh start with memory' policy would have sent and cost on a real session.

Both sides use the same simple cache model, so the comparison is like for like:
  each call re-reads the previous context from cache (0.1x input price) and writes the new part (1.25x);
  a fresh start writes its whole (small) context again at 1.25x.
The real session's calls give the context growth; when it shrinks (Claude Code compacted), we follow it.
This is an estimate of tokens and dollars only. It says nothing about answer quality: see the benchmarks.
"""
READ, WRITE = 0.1, 1.25


def simulate(calls: list, threshold: int = 120_000, handoff: int = 16_000, price: float = 5.0,
             out_price: float = 25.0) -> dict:
    if not calls:
        return {}
    overhead = min(c["context"] for c in calls[:5])  # system prompt + tools: the smallest early context
    out_cost = sum(c["out"] for c in calls) * out_price / 1e6

    def run(restart: bool):
        prev, ctx_sum, cost, restarts, peak = 0, 0, 0.0, 0, 0
        real_prev = 0
        for c in calls:
            delta = c["context"] - real_prev
            real_prev = c["context"]
            if not prev:
                ctx, write, read = c["context"], c["context"], 0
            elif delta < 0:                       # the real session compacted: follow it
                ctx = min(prev, c["context"])
                write, read = ctx, 0
            else:
                ctx, read, write = prev + delta, prev, delta
            if restart and ctx > threshold:
                ctx, read, write = overhead + handoff + max(delta, 0), 0, overhead + handoff + max(delta, 0)
                restarts += 1
            cost += (read * READ + write * WRITE) * price / 1e6
            ctx_sum += ctx
            peak = max(peak, ctx)
            prev = ctx
        return {"context_tokens": ctx_sum, "input_cost": cost, "restarts": restarts, "peak": peak}

    base, fresh = run(False), run(True)
    actual = sum((c["fresh"] + c["read"] * READ + c["write"] * WRITE) for c in calls) * price / 1e6
    return {"calls": len(calls), "overhead": overhead, "threshold": threshold, "handoff": handoff,
            "baseline": base, "fresh": fresh, "output_cost": out_cost, "actual_input_cost": actual,
            "token_saving": 1 - fresh["context_tokens"] / max(1, base["context_tokens"]),
            "cost_saving": 1 - (fresh["input_cost"] + out_cost) / max(1e-9, base["input_cost"] + out_cost)}
