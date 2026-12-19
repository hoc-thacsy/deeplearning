"""Check aggregate QWK bounds on Task 1 using only frozen submissions.

Work with histograms of score transitions. No reference grades are available.
All comparisons are exact on the integer rubric. The weights in CERTIFICATES
were selected by minimizing an upper bound over nonnegative multipliers of
QWK constraints and unrestricted multipliers of the MAE equalities.
"""

from collections import Counter
from fractions import Fraction as F
from src.quickcheck import require, read, validate
from src.submission_archive import digest
from src.verify_submissions import (
    BASE_1105,
    BASE_1140,
    BASE_1201,
    files_1105,
    files_1140,
    files_1201,
)
from src.paths import RESULTS_DIR

FILE = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task1_V15/predictions.json"
V15_SHA = "1a077c1536b8f5f3478c2e7f7cad7465c1741b642d907ff861742074f86f5759"
LIMITS = dict(compilable=1, io_format=1, logic=4, edge_case=2, complexity=1, code_quality=1)
HISTORY = (
    (files_1201()[0], BASE_1201[0], "0.8567"),
    (files_1140()[0], BASE_1140[0], "0.9055"),
    (files_1105()[0], BASE_1105[0], "0.9512"),
)
# (lower-QWK multiplier, upper-QWK multiplier, MAE multiplier), units 1e-5.
CERTIFICATES = {
    "lower": ("0.89255", ((119771, 0, -1642), (3190, 0, -4832), (0, 22140, 26151))),
    "upper": ("0.93065", ((0, 97224, 10373), (6478, 0, -4627), (0, 11106, 12957))),
}
ROUNDING = F(1, 20000)


def abs_sum(n, mae):
    matches = [i for i in range(10 * n + 1) if abs(F(i, n) - mae) <= ROUNDING]
    require(len(matches) == 1, "MAE does not determine an integer error sum")
    return matches[0]


def check_margin(vectors, metrics, sign, target, weights, *, direction_cap=None):
    """Negative result certifies sign * (QWK(new) - target) < 0.

    For prediction p, F(p,t) = E(p) * (QWK(p)-t). Add nonnegative
    multiples of F(p,q_lo) and -F(p,q_hi) and any multiple of
    MAE*n - sum(abs(p-y)). Then bound each term by its maximum on 0..10.
    """
    n = len(vectors[0])
    require(n and sign in (-1, 1) and len(metrics) == len(weights) == len(vectors) - 1, "Bad inputs")
    require(
        all(len(v) == n and all(type(p) is int and 0 <= p <= 10 for p in v) for v in vectors), "Bad scores"
    )
    require(len(set(vectors[-1])) > 1, "Constant predictions")
    means = [F(sum(v), n) for v in vectors]

    def term(p, m, y, t):
        return 2 * (p - m) * y - t * (p * p - 2 * m * y + y * y)

    constants = F(0)
    constraints = []
    for (qwk, mae), w in zip(metrics, weights, strict=True):
        a, b, c = [F(i, 100000) for i in w]
        require(a >= 0 and b >= 0, "Negative QWK coefficient")
        constants += c * abs_sum(n, mae)
        constraints.append((a - b, a * (qwk - ROUNDING) - b * (qwk + ROUNDING), c))

    def value(group, y):
        v = sign * term(group[-1], means[-1], y, target)
        for i, (ab, q, c) in enumerate(constraints):
            p = group[i]
            v += ab * 2 * (p - means[i]) * y - q * (p * p - 2 * means[i] * y + y * y) - c * abs(p - y)
        if direction_cap is not None:
            # Conditional bound when sum((z-p)*(y-p)) does not exceed the cap.
            cap, multiplier = direction_cap
            require(multiplier >= 0, "Negative cap multiplier")
            v += multiplier * (F(cap, n) - (group[-1] - group[0]) * (y - group[0]))
        return v

    hist = Counter(zip(*vectors, strict=True))
    return constants + sum(count * max(value(g, y) for y in range(11)) for g, count in hist.items())


def verify(target=FILE):
    require(digest(target) == V15_SHA, "Wrong V15 SHA-256")
    history = []
    metrics = []
    for path, spec, mae in HISTORY:
        require(digest(path) == spec[-1], "Wrong historical submission")
        rows = read(path)
        ids = {r["sample_id"] for r in rows} if not history else set(history[0])
        require(len(ids) == 328, "Expected 328 scores")
        history.append(validate(rows, ids, 1, LIMITS, {}))
        metrics.append((F(spec[1]), F(mae)))
    trial = validate(read(target), set(history[0]), 1, LIMITS, {})
    scores = [[r[k]["total_score"] for k in history[0]] for r in [*history, trial]]
    require(all(set(v) == set(range(11)) for v in scores), "Incomplete score scale")
    result = {}
    for side, (threshold, weights) in CERTIFICATES.items():
        margin = check_margin(scores, metrics, 1 if side == "upper" else -1, F(threshold), weights)
        require(margin < 0, f"Uncertified {side} at {threshold} (margin {float(margin)})")
        result[side] = dict(threshold=threshold, margin=str(margin), value=float(margin))
    changes = [z - p for z, p in zip(scores[-1], scores[0], strict=True)]
    require(Counter(changes) == {0: 308, 1: 15, -1: 5}, "Wrong trial")
    w = ((0, 100000, 11443), (8019, 0, -6415), (0, 9623, 11226))
    margin = check_margin(scores, metrics, 1, F("0.92865"), w, direction_cap=(78, F("1.77114")))
    require(margin < 0, "Target certificate failed")
    result["target"] = dict(
        threshold="0.92865",
        margin=str(margin),
        value=float(margin),
        min_directional_sum=79,
        max_directional_sum=sum(max(d * (y - p) for y in (0, 10)) for d, p in zip(changes, scores[0])),
        min_sse_reduction=2 * 79 - sum(d * d for d in changes),
    )
    return result


if __name__ == "__main__":
    print(verify())
    print(FILE, V15_SHA)
