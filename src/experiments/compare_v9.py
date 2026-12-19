"""Compare prompt, fine-tune and rule variants on the same real Task 2 samples."""
import argparse
from hashlib import sha256

from src.paths import RUNS
from src.experiments.evaluate_v5 import metrics, llm_inputs
from src.grading.evidence import features
from src.models.llm_multilabel import build_prompt, nearest, run
from src.quickcheck import read, request, require
from src.grading.refined import PUBLIC, SAMPLE, infer, write, refine
from src.submission_archive import digest
from src.experiments.task2_protocol import partition, records, merge_near
from src.grading.task2_v2 import classify
from src.grading.task2_v5 import real_rows
from src.grading.task2_v7 import variants

MISTRAL = "f974a74358d62a017b37c6f424fcdf2744ca02926c4f952513ddf474b2fa5091"
OUT = RUNS / "v9"


def prompt_results(real, statements, codes, fresh, port):
    raw,_ = records(SAMPLE, True)
    merge_near(raw)
    require(list(raw) == [r["id"] for r in real], "Fold order")
    folds = partition(list(raw.values()),list(range(len(real))))
    pools = [None]*len(real)
    for fold in folds:
        for i in fold:
            pools[i] = [r for j,r in enumerate(real) if j not in fold]
    if fresh:
        require(any(m["name"]=="mistral:latest" and m["digest"]==MISTRAL and not m.get("remote_host")
                    for m in request(port,"tags")["models"]), "Wrong local Mistral weights")
    results = {}
    for v in ("zero","rag"):
        if fresh:
            run(real,statements,codes,"mistral:latest",v,port,pools)
        preds = []
        for i,r in enumerate(real):
            k = r["id"]
            examples = nearest(r,pools[i]) if v=="rag" else ()
            require(all(e["id"]!=k for e in examples), "Self retrieval")
            prompt = build_prompt(statements[k],codes[k],r,examples)
            item = read(RUNS / "v5/llm/mistral_latest" / v / (k+".json"))
            require(item["key"]==sha256(prompt.encode()).hexdigest()[:16], "Stale prompt")
            preds.append(set(item["labels"]))
        results[v] = preds
    return results


def ablate(root, codes):
    rows, _ = infer(root)
    without, with_llm = [], []
    for k,r in rows.items():
        x,d,w = r["x"],r["detail"],r["warnings"]
        with_llm.append(variants(x,d,r["v3"])["v7"])
        off = features(codes[k],x["raw"],[0]*7)
        v3 = refine(codes[k],off,w,d,classify(codes[k],off,w))
        without.append(variants(off,d,v3)["v7"])
    return dict(no_prompt=without,v7=with_llm)


def main(fresh=False,port=11434):
    real = real_rows(SAMPLE,True)
    statements,codes = llm_inputs()
    gold = [r["y"] for r in real]
    pred = prompt_results(real,statements,codes,fresh,port)
    pred.update(ablate(SAMPLE,codes))
    public = ablate(PUBLIC,codes)
    changed = sum(a!=b for a,b in zip(public["v7"],public["no_prompt"]))
    folder = OUT / "controlled"
    if (folder/"inference.json").exists():
        record = read(folder/"inference.json")
        require(record["weights"]==digest(folder/"adapter_head.safetensors"), "Stale weights")
        pred["lora"] = [{i+1 for i,p in enumerate(record["probabilities"][r["id"]]) if p>=0.5} for r in real]
        pred["v7_union_lora"] = [a|b for a,b in zip(pred["v7"],pred["lora"])]
        pred["v7_intersection_lora"] = [a&b for a,b in zip(pred["v7"],pred["lora"])]
    scores = {k:metrics(gold,v) for k,v in pred.items()}
    write(OUT/"comparison.json",dict(scores=scores,public_changed_without_llm=changed))
    print("Changed on public",changed)
    for k,s in scores.items():
        print(k, s["macro"],s["micro"],s["exact"],s["fp"],s["fn"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt",action="store_true",help="Generate missing Mistral predictions")
    parser.add_argument("--port",type=int,default=11434)
    args = parser.parse_args()
    main(args.prompt,args.port)
