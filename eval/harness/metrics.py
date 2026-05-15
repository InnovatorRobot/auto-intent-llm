"""
Metrics for intent + slot prediction.

All metrics expect a list of (pred_dict, gold_dict) pairs, where the dicts
follow the schema in docs/schema.md.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any


def intent_accuracy(preds: list[dict], golds: list[dict]) -> float:
    if not preds:
        return 0.0
    correct = sum(p.get("intent") == g.get("intent") for p, g in zip(preds, golds))
    return correct / len(preds)


def slot_f1(preds: list[dict], golds: list[dict]) -> dict[str, float]:
    """Micro-averaged F1 over (key, value) pairs across all examples."""
    tp = fp = fn = 0
    for p, g in zip(preds, golds):
        p_pairs = set((k, _norm(v)) for k, v in (p.get("slots") or {}).items())
        g_pairs = set((k, _norm(v)) for k, v in (g.get("slots") or {}).items())
        tp += len(p_pairs & g_pairs)
        fp += len(p_pairs - g_pairs)
        fn += len(g_pairs - p_pairs)
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def exact_match(preds: list[dict], golds: list[dict]) -> float:
    if not preds:
        return 0.0
    return sum(p == g for p, g in zip(preds, golds)) / len(preds)


def per_intent_breakdown(preds: list[dict], golds: list[dict]) -> dict[str, dict]:
    buckets: dict[str, list[tuple[dict, dict]]] = defaultdict(list)
    for p, g in zip(preds, golds):
        buckets[g.get("intent", "?")].append((p, g))
    out = {}
    for intent, pairs in buckets.items():
        ps = [p for p, _ in pairs]
        gs = [g for _, g in pairs]
        out[intent] = {
            "n": len(pairs),
            "intent_accuracy": intent_accuracy(ps, gs),
            "slot_f1": slot_f1(ps, gs)["f1"],
        }
    return out


def _norm(v: Any) -> Any:
    """Normalize slot values for set comparison (lowercase strings, etc.)."""
    if isinstance(v, str):
        return v.strip().lower()
    return v
