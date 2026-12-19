"""Validate and bundle the two local candidates without modifying a submitted file."""
from src.experiments.package_trials import DEST, EXPERIMENTS, archive, publish
from src.grading.evidence import features
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.paths import LEVELS_FILE, RELEASE, RUNS
from src.quickcheck import audit_levels, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest
from src.verify_submissions import BASE_1105, files_1105


def main():
    _,limits,space,tables,files=load(RELEASE)
    names=space["taxonomy_error"]
    require(len(files)==328, "Unexpected release")
    audit_levels(read(LEVELS_FILE),tables[2],space["feedback_level"])
    contents={}
    for task,name in ((1,"Task1_V8"),(3,"Task3_V12")):
        folder=EXPERIMENTS/name.lower()
        ref=read(folder/"report.json")["public"]
        old=files_1105()[task-1]
        trial=DEST/name/"predictions.json"
        require(digest(old)==ref["baseline_sha256"]==BASE_1105[task-1][3], "Wrong submission")
        require(digest(trial)==ref["sha256"]==digest(folder/"predictions.json"), "Different export")
        before,after=[validate(read(p),set(files),task,limits,names) for p in (old,trial)]
        changed={k for k in after if before[k]!=after[k]}
        require(len(changed)==ref["changed"] and changed and ref["public_score"] is None,
                "Wrong change count or score")
        if task==1:
            blocked=set()
            for root in (EXPERIMENTS/"gcc11", RUNS):
                for k,src in files.items():
                    raw=read(root/"rl/tests"/(k+".json"))
                    if features(src,raw,None)["blocked"]:
                        blocked.add(k)
            require(not (changed & blocked), "Modified a blocked submission")
            print("P1 unchanged",len(blocked))
        else:
            for k,row in after.items():
                level=feedback_level(tables[2][k]["input"]["target_feedback_level"],space)
                tags=[names.index(t)+1 for t in row["taxonomy_error"]]
                text=row["feedback"]
                require(not audit(text,level,tags) and not leakage(text,level),"Feedback check failed")
            for field,metric in (("taxonomy_error","label_changes"),("feedback","text_changes")):
                require(sum(before[k][field]!=after[k][field] for k in changed)==ref[metric],
                        "Incorrect breakdown")
        print(name,len(after),len(changed),digest(trial))
        contents[name+"/predictions.json"]=trial.read_bytes()
    publish(DEST,{"V8_V12.zip":archive(contents)})
    print("V8_V12.zip",digest(DEST/"V8_V12.zip"))


if __name__=="__main__":
    main()
