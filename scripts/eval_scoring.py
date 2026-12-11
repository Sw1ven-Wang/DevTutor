"""Ranked source span and citation detection scoring."""

from statistics import mean

from .retrieval_benchmark import metrics, percentile


def overlaps(unit, gold):
    return any(
        span["repo"] == gold["repo"]
        and span["commit"] == gold["commit"]
        and span["path"] == gold["path"]
        and span["first_line"] <= gold["last_line"]
        and gold["first_line"] <= span["last_line"]
        for span in unit
    )


def ranked_scores(units, gold):
    # One DCG gain per rank. Keep misses and redundant hits in their original slots.
    matched = set()
    hits_at_rank = []
    recalls = {}
    for rank, unit in enumerate(units, start=1):
        new = {index for index, span in enumerate(gold) if overlaps(unit, span)} - matched
        hits_at_rank.append(str(rank) if new else f"miss:{rank}")
        matched.update(new)
        if rank in {5, 10}:
            recalls[rank] = len(matched) / len(gold)
    positives = [identity for identity in hits_at_rank if not identity.startswith("miss:")]
    # Pad absent ideal hits with identities that cannot be retrieved.
    ideal = positives + [f"absent:{i}" for i in range(len(gold) - len(positives))]
    scored = metrics(hits_at_rank, ideal, [], [], [], [], 10)
    return {
        "recall_at_5": recalls.get(5, len(matched) / len(gold)),
        "recall_at_10": recalls.get(10, len(matched) / len(gold)),
        "mrr": 1 / int(positives[0]) if positives else 0.0,
        "ndcg_at_10": scored["ndcg_at_k"],
    }


def retrieval_summary(rows):
    score_keys = ("recall_at_5", "recall_at_10", "mrr", "ndcg_at_10")
    latencies = [row["latency_ms"] for row in rows]
    return {
        "n": len(rows),
        **{key: mean(row["scores"][key] for row in rows) for key in score_keys},
        "p50_ms": percentile(latencies, 50),
        "p95_ms": percentile(latencies, 95),
    }


def detection_summary(rows):
    tp = sum(row["corrupt"] and row["detected"] for row in rows)
    fp = sum(not row["corrupt"] and row["detected"] for row in rows)
    positives = sum(row["corrupt"] for row in rows)
    negatives = len(rows) - positives
    return {
        "tp": tp,
        "fp": fp,
        "fn": positives - tp,
        "tn": negatives - fp,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / positives if positives else None,
        "false_rejection_rate": fp / negatives if negatives else None,
    }
