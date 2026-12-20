"""Local -83 batch 3 item 4: pause exposure and order tables under a prebound external trigger (MODEL).

Deterministic and CPU only. The trigger is the prototype's ``b4f_checkpoint.ProspectiveTrigger`` resource form
(pause at the first eligible decision boundary at or after a held-card-seconds ceiling, counted per segment),
fixed before the start and fed only resource fields. Arm orders are the real roster's (``b4f_roster
.build_roster``, CYCLE24). Decision durations are a declared model, NOT measurements:
``d(arm, i) = base[arm] * (1 + growth * i / W)`` (longer histories, longer prompts), W = 20 decisions per arm.
Eligible boundaries: before decisions 2..W of every arm (never before the first decision of a start, never
after the last decision of an arm, never inside a decision); at most ``max_pauses`` per start.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Mapping

from r1.c3 import b4f_checkpoint as CK
from r1.c3 import b4f_roster as R

W = 20


def run_start(order, *, base: Mapping[str, float], growth: float, ceiling: float, max_pauses: int):
    trigger = CK.ProspectiveTrigger(held_card_seconds_ceiling=float(ceiling))
    held, pauses, rows = 0.0, 0, []
    for position, arm in enumerate(order):
        for i in range(1, W + 1):
            if i >= 2:      # boundary before decision i of this arm
                eligible = pauses < max_pauses
                fire = eligible and trigger.should_pause({"next_index": i, "held_card_seconds": held})
                rows.append({"arm": arm, "position": position, "index": i, "eligible": eligible, "paused": fire})
                if fire:
                    pauses += 1
                    held = 0.0      # the segment clock restarts after a confirmed release
            held += base[arm] * (1.0 + growth * i / W)
    return rows


def exposure(roster: Mapping[str, Any], *, base: Mapping[str, float], growth: float = 0.5,
             ceiling: float = 300.0, max_pauses: int = 3, reverse_orders: bool = False) -> dict[str, Any]:
    by_arm = defaultdict(lambda: [0, 0])
    by_position = defaultdict(lambda: [0, 0])
    by_task_arm = defaultdict(lambda: [0, 0])
    by_index_quartile = defaultdict(lambda: [0, 0])
    by_kp_precedence = defaultdict(lambda: [0, 0])
    x_position = defaultdict(int)
    starts = sorted(roster["starts"], key=lambda r: r["order"])
    for row in starts:
        order = list(row["arm_order"])[::-1] if reverse_orders else list(row["arm_order"])
        x_position[order.index("X")] += 1
        k_first = order.index("K") < order.index("P")
        for r in run_start(order, base=base, growth=growth, ceiling=ceiling, max_pauses=max_pauses):
            if not r["eligible"]:
                continue
            for table, key in ((by_arm, r["arm"]), (by_position, r["position"]),
                               (by_task_arm, f"{row['task']}|{r['arm']}"),
                               (by_index_quartile, (r["index"] - 1) * 4 // W)):
                table[key][0] += 1
                table[key][1] += int(r["paused"])
            if r["arm"] in ("K", "P"):
                key = f"{r['arm']}|{'K_first' if k_first else 'P_first'}"
                by_kp_precedence[key][0] += 1
                by_kp_precedence[key][1] += int(r["paused"])

    def fmt(table):
        return {str(k): {"opportunities": v[0], "pauses": v[1], "rate": round(v[1] / v[0], 4) if v[0] else None}
                for k, v in sorted(table.items(), key=lambda kv: str(kv[0]))}

    return {"model": "declared durations, not measured", "base": dict(base), "growth": growth,
            "ceiling_card_s": ceiling, "max_pauses_per_start": max_pauses, "reverse_orders": reverse_orders,
            "starts": len(starts), "by_arm": fmt(by_arm), "by_position": fmt(by_position),
            "by_task_arm": fmt(by_task_arm), "by_index_quartile": fmt(by_index_quartile),
            "by_kp_precedence": fmt(by_kp_precedence), "x_position_counts": dict(sorted(x_position.items())),
            "k_first_starts": sum(1 for r in starts if list(r["arm_order"]).index("K") < list(r["arm_order"]).index("P"))}


def roster(n: int = 14):
    return R.build_roster(n=n)
