"""Publish only trial outputs that pass the current release and evidence checks."""
from src.experiments.package_trials import DEST, EXPERIMENTS, archive, publish
from src.grading.evidence import features
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.paths import LEVELS_FILE, RELEASE, RUNS
from src.quickcheck import audit_levels, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest
from src.verify_submissions import check_bundle, current_files


def main():
    check_bundle()
    _, limits, space, tables, files = load(RELEASE)
    names = space["taxonomy_error"]
    require(len(files)==328, "Wrong split")
    audit_levels(read(LEVELS_FILE),tables[2],space["feedback_level"])
    unstable={k for cc in ("gcc11","gcc15") for k,checks in
              read(EXPERIMENTS/"stability"/(cc+"_checks.json")).items() if not all(checks)}
    bundle = {}
    for task,ver in ((1,"Task1_V11"),(3,"Task3_V13")):
        previous=current_files()[task-1]
        path=DEST/ver/"predictions.json"
        run=EXPERIMENTS/ver.lower()
        summary=read(run/"report.json")["public"]
        require(digest(path)==summary["sha256"]==digest(run/"predictions.json"), "Changed export")
        before,after=[validate(read(p),set(files),task,limits,names) for p in (previous,path)]
        changed={k for k in after if before[k]!=after[k]}
        require(not changed & unstable and summary["public_score"] is None, "Unstable edits or assigned score")
        if task==1:
            require(len(changed)==summary["changes_from_v8"], "Wrong V8 comparison")
            for k in changed:
                for root in (EXPERIMENTS/"gcc11",RUNS):
                    obs=features(files[k],read(root/"rl/tests"/(k+".json")),None)
                    require(not obs["blocked"] and (not obs["multi"] or obs["pass1"]), "P1 gate")
        else:
            require(len(changed)==summary["changed"] and digest(previous)==summary["baseline_sha256"],
                    "Wrong V12 comparison")
            for k,item in after.items():
                tags=[names.index(t)+1 for t in item["taxonomy_error"]]
                level=feedback_level(tables[2][k]["input"]["target_feedback_level"],space)
                text=item["feedback"]
                require(not audit(text,level,tags) and not leakage(text,level),"Feedback failed")
                if level==1:
                    require(text==before[k]["feedback"],"Level 1 changed")
        bundle[ver+"/predictions.json"]=path.read_bytes()
        print(ver,len(after),len(changed),digest(path))
    name="V11_V13.zip"
    publish(DEST,{name:archive(bundle)})
    print(name,digest(DEST/name))


if __name__=="__main__":
    main()
