"""Executable controls for the new probes. Programs are independent synthetic variants."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

from src.experiments.task2_v11 import prompt_only, prompt
from src.experiments.task3_v15 import quoted_parameter, GCC11
from src.experiments.task3_v14 import reader_style
from src.grading.refined import write
from src.grading.evidence import features
from src.models.joint_llm import PRIVATE
from src.probes.round16 import build_run, OUT, FLAGS
from src.probes.round16_pairs import run as run_pairs
from src.probes.synthetic_data_generator import SEEDS
from src.quickcheck import require, read


def variants():
    for kind in ("name", "uniq", "arm"):
        src = SEEDS[kind][kind + "A"]
        yield kind, "clean", src
        prefix = 'cout<<"Input data: "; '
        yield kind, "prompt", src.replace("cin>>", prefix + "cin>>", 1)
        yield kind, "corrupt", src.replace("cin>>", prefix + "cin>>", 1).replace(
            "return 0;", 'cout<<"!"; return 0;'
        )
        if kind == "name":
            yield kind, "tie", src.replace("a[i]<b", "a[i]<=b")
            yield kind, "drop", src.replace("r+=b[0];", "")
            yield kind, "silent", src.replace("cout<<r<<endl;", "")
            yield kind, "nul", src.replace("cout<<r<<endl;", r"cout<<r<<'\0';")
        if kind == "uniq":
            yield kind, "skip_zero", src.replace("bool seen=false;", "bool seen=a[i]==0;")
            yield kind, "abs", src.replace("cin>>a[i];", "{cin>>a[i];if(a[i]<0)a[i]=-a[i];}")
        if kind == "arm":
            yield kind, "always_true", src.replace("return sum==n;", "return true;")


def check(item):
    kind, condition, src = item
    key = sha256(("controls1" + src).encode()).hexdigest()
    dest = OUT / "controls" / (key + ".json")
    if not dest.exists():
        obs = [(build_run(kind, src, opt), run_pairs(kind, src, opt)) for opt in FLAGS]
        write(dest, dict(key=key, modes=obs, prompt=prompt_only(src, kind)))
    result = read(dest)
    require(result["key"] == key, "Control mismatch")
    a, b = result["modes"]
    if a != b or result["prompt"] != (condition == "prompt"):
        return False
    panel, pairs = a
    all_cases = panel + sum(pairs.values(), [])
    if len(all_cases) != 88:
        return False
    if condition in ("clean", "prompt", "silent", "nul"):
        return set(all_cases) == {"ok" if condition == "clean" else condition}
    if condition == "corrupt":
        return "prompt" not in all_cases
    if condition == "tie":
        return pairs["tie"] == ["ok", "nonminimal"] * 6 and "nonminimal" in panel
    if condition == "drop":
        return "no_suffix" in panel and pairs["tail"] == ["no_suffix"] * 12
    if condition == "skip_zero":
        return pairs["zero"] == ["ok", "other"] * 6 and "other" in panel
    if condition == "abs":
        return pairs["sign"] == ["ok", "count_match"] * 6 and "count_match" in panel
    if condition == "always_true":
        return pairs["near"] == ["ok", "false_alarm"] * 6 and "false_alarm" in panel
    raise ValueError(condition)


def main():
    require(not PRIVATE, "Public only")
    cases = list(variants())
    with ThreadPoolExecutor(max_workers=4) as pool:
        report = {
            k + "_" + cond: value for (k, cond, _), value in zip(cases, pool.map(check, cases), strict=True)
        }
    for kind in ("list", "battle", "tree"):
        src = SEEDS[kind][kind + "A"]
        report[kind + "_param"] = reader_style(src) != "path"
        report[kind + "_constant"] = (
            reader_style(src.replace("fin(filename)", 'fin("constant.csv")')) == "path"
        )
        report[kind + "_quoted"] = quoted_parameter(src.replace("fin(filename)", 'fin("filename")'))
        report[kind + "_other_path"] = not quoted_parameter(
            src.replace("fin(filename)", 'fin("constant.csv")')
        )
    print(report)
    require(all(report.values()), "Control failed")
    write(OUT / "controls.json", report)
    # Screening only. These programs have no assigned feedback level or graded free text.
    folder = GCC11 / "v5/synthetic"
    samples = read(folder / "dataset.json")["rows"]
    stats = dict(n=len(samples), input_prompt=0, blocked_literal=0, also_logic=0, quoted_parameter=0)
    for sample in samples:
        src = (folder / "programs" / (sample["id"] + ".cpp")).read_text(encoding="utf-8-sig")
        if sample["kind"] in ("name", "arm", "uniq"):
            stats["input_prompt"] += int(prompt(src) is not None)
        else:
            x = features(src, sample["evidence"]["probe"], None)
            if x["compiled"] and x["blocked"] and reader_style(src) == "path":
                stats["blocked_literal"] += 1
                stats["also_logic"] += int(3 in sample["labels"])
                stats["quoted_parameter"] += int(quoted_parameter(src))
    print(stats)
    write(OUT / "synthetic_screen.json", stats)


if __name__ == "__main__":
    main()
