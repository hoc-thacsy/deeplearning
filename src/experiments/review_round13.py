"""Local, order-balanced feedback comparison. Does not score labels or change outputs."""
import argparse
from collections import Counter
from unittest.mock import patch

from src.experiments import feedback_pairs as pairs
from src.experiments.task3_v11 import OUT, GCC11, EVIDENCE, source_rows, diagnostic_key
from src.models.joint_llm import SPEC, csv_for
from src.paths import RELEASE
from src.quickcheck import load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest
from src.verify_submissions import BASE_1105, files_1105


def observations(row,src,exam):
    x = row["x"]
    if not x["multi"]:
        return dict(compile=x["compiled"], outcomes=dict(x["counts"]),
                    checks=Counter(check[0] for check in row["detail"].get("checks",[])))
    aux = EVIDENCE/"diagnostics"/(diagnostic_key(row["kind"],src,csv_for(exam))+".json")
    details = read(aux) if aux.exists() else {}
    if not x["compiled"]:
        return dict(compile=False, location=details.get("location"),
                    error=x["raw"].get("err","").split("; did you mean")[0][:150])
    return dict(compile=True, count_names_details=x["data"], names_only=details.get("csv",{}),
                issues={k:v[0] for k,v in row["detail"].get("issues",{}).items() if v})


def prepare():
    exams,_,space,tables,files=load(RELEASE)
    prev=files_1105()[2]
    root=OUT.with_name("task3_v12")
    trial=root/"predictions.json"
    require(digest(prev)==BASE_1105[2][3] and digest(trial)==read(root/"report.json")["public"]["sha256"],
            "Wrong comparison")
    old,new=[validate(read(p),set(files),3,{},space["taxonomy_error"]) for p in (prev,trial)]
    controls=list(pairs.controls())
    inputs=[]
    for row in source_rows(GCC11)[2]:
        k=row["id"]
        inp=tables[2][k]["input"]
        level=feedback_level(inp["target_feedback_level"],space)
        texts=[r[k]["feedback"] for r in (old,new)]
        if level not in (2,3) or texts[0]==texts[1]:
            continue
        context=dict(level=level, problem=SPEC[row["kind"]],
                     observation=observations(row,files[k],exams[inp["exam_id"]]))
        inputs.append(dict(context=context, texts=texts, control=None))
    require(len(inputs)>0,"No feedback changes")
    return controls+inputs


def main(port):
    prompt=pairs.SYSTEM.replace("Hai phản hồi A và B có cùng nhãn dự đoán.",
                                "Chỉ so sánh lời nhận xét A và B, không chấm nhãn.")
    out=EVIDENCE/"review"
    out.mkdir(exist_ok=True,parents=True)
    data=dict(pairs=prepare(),digest=pairs.model_digest(port))
    print(len(data["pairs"]), "pairs including controls",flush=True)
    with patch.object(pairs,"SYSTEM",prompt):
        pairs.evaluate(port,data,out)
    print(read(out/"metrics.json"))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=11583)
    main(parser.parse_args().port)
