"""Bounded independent probes for Task 3. Run untrusted code only inside Bubblewrap."""
from pathlib import Path
from random import Random
import json
import re
from tempfile import TemporaryDirectory

from src.experiments.task3_v7 import part_at
from src.probes.detail_probes import build_checked
from src.probes.probe_cpp import sandbox
from src.probes.round13 import panel
from src.probes.round13_holdout import disjoint
from src.experiments.task1_v6 import tests_for
from src.quickcheck import require


def fresh_arrays():
    rng = Random(42)
    known = {x for x,_ in tests_for("uniq")} | {x for _,x,_ in panel("uniq")} | {x for x,_ in disjoint("uniq")}
    for size in (2,7,19,128,333,1024,4097):
        choices = [-10**9,0,10**9] + [rng.randint(-50,50) for _ in range(size//3)]
        data = [rng.choice(choices) for _ in range(size)]
        for seq in (data, data[::-1], sorted(data)):
            key = str(size)+"\n"+" ".join(map(str,seq))+"\n"
            if key in known:
                continue
            known.add(key)
            distinct = list(dict.fromkeys(seq))
            yield key, " ".join(map(str,[len(distinct), *distinct]))


def fresh_check(src):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder=Path(tmp)
        if not build_checked(folder,src):
            return False
        for stdin,expected in fresh_arrays():
            rc,out=sandbox(folder,["./main"],stdin)
            if rc or " ".join(out.split()) != expected:
                return False
        return True


def compiler_errors(src, kind):
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder=Path(tmp)
        (folder/"main.cpp").write_text(src,encoding="utf-8")
        rc,raw=sandbox(folder,["g++","-std=c++11","-fsyntax-only","-w","-fmax-errors=12",
                               "-fdiagnostics-format=json","main.cpp"],compile=True)
    require(rc in (0,1), "Compiler limit")
    if not rc:
        return []
    try:
        parsed=json.loads(raw)
    except ValueError:
        return []
    results=[]
    for item in parsed:
        if item.get("kind") not in ("error","fatal error") or not item.get("locations"):
            continue
        point=item["locations"][0].get("caret",{})
        if point.get("file")!="main.cpp":
            continue
        line,col=point.get("line"),point.get("column")
        if not line or not col or line>len(src.splitlines()):
            continue
        msg=item["message"]
        category="other"
        if "return-statement with no value" in msg:
            category="bare_return"
        elif "after struct definition" in msg:
            category="struct_end"
        elif "does not name a type" in msg:
            category="type"
        elif "no matching function" in msg:
            category="signature"
        elif "cannot convert" in msg or "could not convert" in msg:
            category="conversion"
        part=part_at(src,line,kind)[:2]
        results.append(dict(line=line,column=col,category=category,part=part))
    return results


def diagnostics(job):
    kind,src,compile_error=job
    if compile_error:
        return {"compiler":compiler_errors(src,kind)}
    return {"extra_pass":fresh_check(src)}


def controls():
    """Independent checks of the array suite and count contrast on paired source programs."""
    from src.probes.synthetic_data_generator import SEEDS, CSV, DATA
    from src.probes.round13_multi import check_names

    results={}
    for kind in ("list","battle"):
        src=SEEDS[kind][kind+"A"]
        # Disable the pass that counts records. The altered function now assumes n is supplied.
        prior=src.index("    n=0;",src.index("prob1("))
        end=src.index("    fin.close();",prior)
        fault=src[:prior]+src[end:]
        for code,label,expected in ((src,"clean",["ok","ok"]),(fault,"assumes_n",["count","ok"])):
            with TemporaryDirectory(dir="/tmp") as folder:
                check=check_names(Path(folder),code,kind,DATA/CSV[kind])
            results[kind+"_"+label]=(len(check)==3 and all(out==expected for out in check.values()))
    for family in ("uniqA","uniqB"):
        src=SEEDS["uniq"][family]
        token="cout<<m;" if family=="uniqA" else "cout<<res.size();"
        results[family+"_clean"]=fresh_check(src)
        results[family+"_no_count"]=not fresh_check(src.replace(token,""))
    for kind,typ in (("list","General"),("battle","Battle")):
        declaration="struct "+typ+" {};"
        header=declaration+"\n"+typ+"* prob1() { "
        results[kind+"_valid_return"]=not compiler_errors(header+"return nullptr; }",kind)
        errors=compiler_errors(header+"return; }",kind)
        results[kind+"_bare_return"]=len(errors)==1 and errors[0]["line"]==2 and errors[0]["category"]=="bare_return"
    return results
