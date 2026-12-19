"""Independently rescore ALL outer predictions with scikit-learn."""
from hashlib import sha256
from statistics import mean
from sklearn.metrics import f1_score

from src.quickcheck import read, require, validate
from src.experiments.task2_protocol import DEST, check_folds, normalize
from src.grading.refined import write


def verify():
    report=read(DEST/"report.json")
    sample,public,audit,manifest,eligible=normalize()
    require(report["audit"]==audit and manifest==read(DEST/"normalized.json"),"Data changed")
    y=[row["y"] for row in manifest]
    count=0
    for split in ("grouped","exam"):
        bins=report[split+"_folds"]
        check_folds(list(sample.values()),list(range(len(y))),bins)
        if split=="exam":
            for val in bins:
                test={manifest[i]["exam"] for i in val}
                train={r["exam"] for i,r in enumerate(manifest) if i not in val}
                require(train.isdisjoint(test),"Exam contamination")
        runs=[read(DEST/f"{split}_{seed}.json") for seed in report["seed"]]
        for method,summary in report[split].items():
            macro=[]
            for run in runs:
                pred=run["oof"][method]
                for average in ("macro","micro"):
                    check=float(f1_score(y,pred,average=average,zero_division=0))
                    require(abs(check-run["metrics"][method][average])<=.00000501,"F1 mismatch")
                    if average=="macro":
                        macro.append(round(check,5))
                count+=1
            require(abs(mean(macro)-summary["macro"])<.000001,"Incorrect aggregation")
    exported=DEST/"experimental"/"adapter.safetensors"
    require(sha256(exported.read_bytes()).hexdigest()==report["export"]["sha256"],"Adapter mismatch")
    require(report["export"]["rows"]==len(eligible) and report["export"]["reload_error"]<1e-4,
            "Invalid adapter")
    path=DEST/"experimental"/"rules"/"task2"/"predictions.json"
    predictions=validate(read(path),set(public),2,{},audit["labels"])
    original=validate(read(DEST.parent/"refined/task2/predictions.json"),set(public),2,{},audit["labels"])
    changed=sum(set(out["taxonomy_error"])!=set(original[k]["taxonomy_error"]) for k,out in predictions.items())
    require(changed==read(DEST/"candidate.json")["public"]["combined"]["changed"],"Candidate mismatch")
    require(len(read(DEST/"synthetic.json"))==6,"Missing synthetic checks")
    result=dict(verified_runs=count,verified_f1_values=count*2,public_rows=len(public),
                experimental_changes=changed,export_rows=len(eligible))
    write(DEST/"verified.json",result)
    print(result)


if __name__=="__main__":
    verify()
