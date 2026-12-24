"""Share evidence weights across the ten labels, keep the target exercise family out."""

from argparse import ArgumentParser
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier

from src.experiments.jury25 import CACHE, MODELS, PRIVATE
from src.experiments.precision25 import REPORT, report_score, compare_model
from src.experiments.task2_v16 import evidence
from src.experiments.task1_v6 import GCC11
from src.experiments.evaluate_v5 import as_sets
from src.grading.task2_v5 import matrix, Model, targets, rules_matrix
from src.grading.refined import write
from src.paths import RUNS
from src.quickcheck import read, require

VARIANTS = {
    "base": (0,),
    "rules": (0, 1),
    "stack": (0, 1, 2, 3),
    "stack_qwen": (0, 1, 2, 3, 4, 5),
    "qwen_rules": (0, 1, 4, 5),
}


def data(version, root, refresh):
    path = CACHE / f"gcc{version}.json"
    if refresh or not path.exists():
        values = evidence(root)
        for r in values:
            r["rule"] = sorted(r["rule"])
            if r["y"] is not None:
                r["y"] = sorted(r["y"])
        write(path, values)
    return read(path)


def selected(values):
    # The original two families are absent even from the first-stage classifiers.
    sample = [r for r in values if r["split"] == "sample"]
    families = {r["kind"] for r in sample}
    train = [r for r in values if r["split"] == "synthetic" and r["kind"] not in families]
    require(families == {"arm", "list"} and len(sample) == 32 and len(train) == 258, "Unexpected data")
    require(all(r["y"] is not None for r in sample + train), "Missing labels")
    return sample, train


def vote_matrix(sample, model):
    records = read(CACHE / (model + "-named.json"))["rows"]
    return np.array([[i in records[row["key"]]["votes"] for i in range(1, 11)] for row in sample], float)


def features(sample, train):
    labels = targets(train)
    _, x = matrix(train + sample)
    n = len(train)
    lr = Model().fit(x[:n], labels).proba(x[n:])
    forest = ExtraTreesClassifier(n_estimators=160, min_samples_leaf=2, random_state=25, n_jobs=1)
    forest.fit(x[:n], labels)
    tree = np.zeros_like(lr)
    for j, probs in enumerate(forest.predict_proba(x[n:])):
        if 1 in forest.classes_[j]:
            tree[:, j] = probs[:, -1]
    rule = rules_matrix(sample)
    count = np.broadcast_to(rule.sum(1, keepdims=True), rule.shape)
    return np.stack(
        [rule, rule * (count - 1), lr, tree, *[vote_matrix(sample, m) for m in MODELS]], axis=2
    )


def crossfit(records, x):
    y = targets(records)
    pred = {name: np.zeros_like(y) for name in VARIANTS}
    pred["base"] = x[:, :, 0].astype(int)
    weights = {}
    for kind in ("arm", "list"):
        test = np.array([r["kind"] == kind for r in records])
        weights[kind] = {}
        for name, cols in VARIANTS.items():
            if name == "base":
                continue
            # One decision per (program,label). All ten decisions from a program stay together.
            z = x[:, :, list(cols)]
            model = LogisticRegression(C=1, random_state=25, max_iter=1500).fit(
                z[~test].reshape(-1, len(cols)), y[~test].ravel()
            )
            p = model.predict_proba(z[test].reshape(-1, len(cols)))[:, 1].reshape(-1, 10)
            pred[name][test] = p >= 0.5
            weights[kind][name] = dict(intercept=model.intercept_.tolist(), coef=model.coef_[0].tolist())
    return pred, weights


def run(refresh=False):
    require(not PRIVATE, "Sample study only")
    report = {}
    for version, root in ((15, RUNS), (11, GCC11)):
        sample, train = selected(data(version, root, refresh))
        require(
            compare_model({r["key"]: dict(gold=set(r["y"]), V13=set(r["rule"])) for r in sample})
            is not None,
            "Run the local Qwen evaluations first",
        )
        x = features(sample, train)
        pred, weights = crossfit(sample, x)
        scores = {}
        for name, results in pred.items():
            scores[name] = dict(
                report_score([r["y"] for r in sample], as_sets(results)),
                changed=int(np.any(results != pred["base"], axis=1).sum()),
            )
        report[str(version)] = dict(
            synthetic=len(train), real=len(sample), scores=scores, weights=weights
        )
        print(version, scores)
    write(REPORT.with_name("stack.json"), report)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    run(parser.parse_args().refresh)
