"""Conservative QWK ceiling given two prediction vectors and two published aggregate metrics."""
import argparse
from statistics import mean
from fractions import Fraction

from src.paths import RESULTS_DIR
from src.quickcheck import read, require
from src.verify_submissions import check_bundle, files_1140, BASE_1140, BASE_1201, files_1201


def ceiling(before, after, displayed_qwk, displayed_mae, maximum=10):
    """Same, equally weighted IDs. Assume rounding to nearest 0.0001, support [0, maximum]."""
    n = len(before)
    require(n > 0 and len(after) == n and maximum > 0, "Different lengths or invalid range")
    require(all(0 <= x <= maximum for scores in (before,after) for x in scores), "Invalid score")
    require(0 < displayed_qwk <= 1 and 0 <= displayed_mae <= maximum, "Invalid public metrics")
    q_hi = min(1., displayed_qwk + .00005)
    a = min(maximum,displayed_mae + .00005) * n
    mu = mean(before)
    spread = sum((p-mu)**2 for p in before)
    changes = [q-p for p,q in zip(before,after)]
    if not any(changes):
        return q_hi
    # D = old squared error minus new squared error, bounded solely by the scale endpoints.
    d_max = sum(max((p-y)**2 - (q-y)**2 for y in (0,maximum))
                for p,q in zip(before,after))
    # The change in the QWK denominator is affine in the unknown mean reference score.
    delta = [sum((q-y)**2-(p-y)**2 for p,q in zip(before,after))
             for y in (max(0,mu-a/n), min(maximum,mu+a/n))]
    slope = min((p if c>0 else maximum-p)/abs(c) for p,c in zip(before,changes) if c)
    # See docs/CAN_QWK.md. New denominator >= f + b*D, numerator gain <= D + m.
    base = 2*spread - (maximum + abs(maximum-2*mu))*a + slope*sum(c*c for c in changes)
    f = base/q_hi + min(delta)
    b = slope/q_hi
    m = (1-displayed_qwk+.00005)*max(0,max(delta))
    if f <= b*m:
        return 1.0
    gain = (d_max+m)/(f+b*d_max)
    # The same endpoint maximizes D minus h*L/q_hi when the nonzero edits
    # dominate the slopes of that absolute-value penalty on both half-lines.
    penalty = sum(2*p*(maximum-p) for p,c in zip(before,changes) if c)
    base2 = 2*spread - (maximum + abs(maximum-2*mu))*a
    denom = (base2 + penalty)/q_hi + min(delta)
    if denom > 0:
        h = (d_max+m)/denom
        if h*maximum <= min(abs(c) for c in changes if c)*q_hi:
            gain = min(gain,h)
    return min(1., q_hi + gain)


def target_margin(before, after, qwk_hi, mae_hi, target, penalty, maximum=10):
    """Upper bound for E(after)*(QWK(after)-target) using only aggregate limits.

    For predictions z and reference y, F(z,t) = 2*cov_sum(z,y) - t*E(z).
    F(before,qwk_hi) <= 0. Subtracting target/qwk_hi times it eliminates
    y squared. Penalize absolute error at a nonnegative rate and maximize
    each piecewise linear term at an endpoint. See docs/TASK1_V14.md.
    """
    require(len(before) == len(after) > 0, "Different lengths")
    require(all(type(v) is int and 0 <= v <= maximum for row in (before, after) for v in row), "Invalid score")
    q, mae, t, b = (Fraction(str(x)) for x in (qwk_hi, mae_hi, target, penalty))
    require(0 < q <= t <= 1 and 0 <= mae <= maximum and b >= 0, "Invalid metrics")
    n = len(before)
    m, u = Fraction(sum(before), n), Fraction(sum(after), n)
    value = b * n * mae
    for p, z in zip(before, after):
        slope = 2 * (z - (1 - t) * u - (t / q) * (p - (1 - q) * m))
        value += t * (p*p - z*z) + max(slope*y - b*abs(y-p) for y in (0, p, maximum))
    return value


def compare(version):
    check_bundle()
    trial = RESULTS_DIR/"NOP_BAI/02_THU_NGHIEM"/version/"predictions.json"
    baseline, qwk, mae = ((files_1201()[0], BASE_1201[0][1], .8567) if version in {"Task1_V12", "Task1_V13", "Task1_V14"}
                          else (files_1140()[0], BASE_1140[0][1], .9055))
    rows = [{r["sample_id"]:r["output"]["total_score"] for r in read(p)}
            for p in (baseline,trial)]
    require(rows[0].keys()==rows[1].keys() and len(rows[0])==len(read(trial))==328, "Different IDs")
    scores = [[row[k] for k in rows[0]] for row in rows]
    upper = ceiling(*scores,float(qwk),mae)
    if version == "Task1_V14" and target_margin(*scores, .91465, .85675, .9284, .156) < 0:
        upper = min(upper, .9284)
    return upper


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("version",choices=["Task1_V9","Task1_V10","Task1_V11","Task1_V12","Task1_V13","Task1_V14"])
    print(compare(parser.parse_args().version))
