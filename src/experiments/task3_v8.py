"""Compare three evidence-gated Level 2 edits against the exact same Task 3 baseline."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from src.grading.feedback_audit import audit
from src.grading.guided_feedback import RESULTS, leakage
from src.grading.refined import write
from src.grading.task2_v5 import predict_public, real_rows, rule_labels, synthetic_rows
from src.grading.task3_v4 import FIELDS, p1_status
from src.grading.v4 import LABEL_SENTENCE
from src.models.joint_llm import KINDS, PRIVATE
from src.models.run_bandit import lexical
from src.paths import LEVELS_FILE, RELEASE, RESULTS_DIR, RUNS, SAMPLE, SYNTHETIC
from src.probes.control_task1_v4 import control
from src.probes.detail_probes import explain, signature
from src.probes.probe_cpp import build, harness, sandbox
from src.probes.probe_task1_v4 import OUT as V4_CACHE, driver, execute, jobs
from src.probes.synthetic_data_generator import CSV, DATA, SEEDS, function_span
from src.probes.task2_warnings import digest as warning_key
from src.quickcheck import audit_levels, read, require, validate
from src.submission_archive import EXPECTED, V6_PATH, digest
from src.tasks.task3_v6 import render

OUT = RUNS / "experiments/task3_v8"
REBUILT = RUNS / "experiments/rebuilt/task3/predictions.json"
# Different initial letters avoid learning a particular string. All cases obey length <= 10.
PAIRS = {
    "equal": (("hb", "bx"), ("rc", "cz"), ("ta", "ag")),
    "less": (("ha", "bx"), ("rb", "cz"), ("tc", "dg")),
    "greater": (("hc", "bx"), ("rd", "cz"), ("te", "dg")),
    "one": (("h", "bx"), ("r", "cz"), ("t", "dg")),
}
CONDITION = {
    "equal": "ký tự thứ hai của tên đầu trùng ký tự đầu của tên sau",
    "less": "ký tự thứ hai của tên đầu đứng trước ký tự đầu của tên sau trong bảng chữ cái",
    "greater": "ký tự thứ hai của tên đầu đứng sau ký tự đầu của tên sau trong bảng chữ cái",
    "one": "tên đầu chỉ có một ký tự",
}
PREFIX = {
    "invalid_prefix": "chuỗi in ra sai vì không thể tách thành hai tiền tố khác rỗng theo đề",
    "nonminimal": "chuỗi ghép từ hai tiền tố hợp lệ nhưng kết quả chưa đúng vì chưa nhỏ nhất theo thứ tự từ điển",
    "excess_prefix": "kết quả chưa đúng vì chuỗi in ra còn ký tự thừa sau một tiền tố đã là tên đăng nhập hợp lệ",
}


def repeated_prefix(observations):
    """At least two distinct inputs with the same symptom and input condition."""
    groups = defaultdict(set)
    for condition, pair, result in observations:
        if result in PREFIX:
            groups[(condition, result)].add(tuple(pair))
    return [(cond, bug, len(pairs)) for (cond, bug), pairs in groups.items() if len(pairs) >= 2]


def name_probe(folder, src):
    if not build(folder, src)[0]:
        return None
    answers = []
    for condition, pairs in PAIRS.items():
        for a, b in pairs:
            stdin = a + " " + b + "\n"
            rc, out = sandbox(folder, ["./main"], stdin)
            if rc:
                return None  # Never turn a timeout or a crash into a prefix diagnosis.
            if not re.fullmatch("[a-z]+", out.strip()):
                continue
            expected = min(a[:i]+b[:j] for i in range(1,len(a)+1) for j in range(1,len(b)+1))
            answers.append((condition, (a, b), explain("name", stdin, expected, out)))
    return repeated_prefix(answers) if answers else None


def csv_symptoms(kind, rows, out):
    """Keep count, order, identity and individual fields separate. Ignore ambiguous output."""
    counts = re.findall(r"^@N (-?\d+)$", out, re.M)
    if len(counts) != 1 or not 0 <= int(counts[0]) <= 100:
        return None
    count = int(counts[0])
    if count != len(rows):
        return ["short" if count < len(rows) else "extra"]
    parsed = re.findall(r"^@R (\d+)\|([^\n]*)$", out, re.M)
    if [int(i) for i, _ in parsed] != list(range(count)):
        return None
    vals = [line.split("|") for _, line in parsed]
    got, want = [v[0] for v in vals], [r[0] for r in rows]
    if got != want:
        return ["order" if Counter(got) == Counter(want) else "name"]
    first = dict(re.findall(r"^@F (\d+)\|([^\n]*)$", out, re.M))
    diff = set()
    for i, (v, row) in enumerate(zip(vals, rows)):
        if len(v) != 5:
            return None
        if kind == "battle":
            names = ("location", "start", "end")
            fields, items = row[1:4], row[6].split(";")
        else:
            names = ("nationality", "birth", "death")
            fields = [row[1]] + [str(int(x.split("-")[2].split()[0])) for x in row[2:4]]
            items = row[4].split("|")
        diff.update(name for name, a, b in zip(names, v[1:4], fields) if a != b)
        if v[4] != str(len(items)):
            diff.add("item_count")
        elif first.get(str(i)) != items[0]:
            diff.add("item_first")
    return sorted(diff)


def csv_probe(folder, kind, src, opt):
    """Use the same filename, row count and initial n. Change only order or one field."""
    path = DATA / CSV[kind]
    head, *rows = list(csv.reader(path.read_text(encoding="utf-8-sig").splitlines()))
    require(len(rows) == 20, "Unexpected CSV size")
    full, _ = harness(kind, src, path.name)
    if not full:
        return None
    student, sep, main = full.rpartition("\n#undef main\n")
    require(sep and "return 0;}\n" in main, "P1 driver changed")
    program = student + sep + main.partition("return 0;}\n")[0] + "return 0;}\n}"
    if not build(folder, program)[0]:
        return None

    def run(data):
        with (folder / path.name).open("w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows([head, *data])
        rc, out = sandbox(folder, ["./main", opt])
        return None if rc else csv_symptoms(kind, data, out)

    a = run(rows)
    if a is None:
        return None
    b = run(rows[::-1])
    alt = [r.copy() for r in rows]
    alt[0][1] = next(r[1] for r in rows if r[1] != rows[0][1])
    c = run(alt)
    if b is None or c is None:
        return None
    return sorted(set(a) & set(b) & set(c))


def collect(job):
    kind, src, opt = job
    key = sha256(repr(("v8.2", kind, src, opt, PAIRS if kind == "name" else digest(DATA/CSV[kind]))).encode()).hexdigest()
    path = OUT / "checks" / (key + ".json")
    if not path.exists():
        with TemporaryDirectory(dir="/tmp") as tmp:
            result = (name_probe(Path(tmp), src) if kind == "name"
                      else csv_probe(Path(tmp), kind, src, opt))
        write(path, dict(key=key, result=result))
    rec = read(path)
    require(rec["key"] == key, "Stale V8 checks")
    return rec["result"]


def controls():
    """Unfitted diagnostic checks grouped by original program, not by mutation."""
    for kind in ("name", "list", "tree", "battle"):
        seen = set()
        for seed, code in SEEDS[kind].items():
            if kind == "name":
                start, end = code.index("cout<<"), code.index(";", code.index("cout<<"))
                a, b = ("first", "last") if "string first,last;" in code else ("a", "b")
                edits = {
                    "invalid_prefix": 'cout<<"q"',
                    "excess_prefix": f"cout<<{a}[0]<<{b}",
                    "nonminimal": f"cout<<{a}[0]<<{b}[0]",
                }
            else:
                lo, hi = function_span(code, "prob1")
                if code[lo:hi] in seen:
                    continue  # treeA and treeB have identical parsers.
                seen.add(code[lo:hi])
                start = code.rindex("return ", lo, hi)
                end = start
                arr = code[start+7:code.index(";", start)]
                field = "location" if kind == "battle" else "nationality"
                edits = {
                    "short": f"{arr}.pop_back();" if kind == "tree" else "n--;",
                    "order": f"swap({arr}[0],{arr}[1]);",
                    "name": f'{arr}[0].name="incorrect";',
                    field: f'{arr}[0].{field}="incorrect";',
                }
                if kind != "battle":
                    edits.update(birth=f"{arr}[0].born.year++;", death=f"{arr}[0].death.year++;")
                items = "list_famous_generals" if kind == "battle" else "known_battles"
                size = "total_famous_generals" if kind == "battle" else "total_known_battles"
                edits["item_count"] = (f"{arr}[0].known_battles.pop_back();" if kind == "tree"
                                       else f"{arr}[0].{size}--;")
                edits["item_first"] = f'{arr}[0].{items}[0]="wrong";'
            yield seed, "ok", (kind, code, "1")
            for bug, edit in edits.items():
                yield seed, bug, (kind, code[:start] + edit + code[end:], "1")


def part_controls():
    for kind in ("list", "tree", "battle"):
        for family, source in ((kind+"A", SEEDS[kind][kind+"A"]), ("reference_"+kind, control(kind))):
            for part in "234":
                lo, hi = function_span(source, "prob"+part)
                body = {"2":"return nullptr;", "3":"return General();" if kind == "list" else "return -1;",
                        "4":"return;"}[part]
                for outcome, code in [("ok", source), ("wrong", source[:lo] + body + source[hi:])]:
                    yield family, part, outcome, driver(code, kind, part)


def separate_part(job):
    code, expected = job
    key = sha256(("adapter2"+code+repr(expected)).encode()).hexdigest()
    path = V4_CACHE / (key+".json")
    if not path.exists():
        path = OUT / "checks" / (key+".json")
        if not path.exists():
            write(path, dict(key=key, checks=execute(code, expected)))
    data = read(path)
    require(data["key"] == key, "Stale function checks")
    checks = data["checks"]
    if checks == ["unsupported"]:
        return None
    require(len(checks) == len(expected) and set(checks) <= {"ok","crash","timeout","wrong"},
            "Malformed function checks")
    return next((s for s in ("crash", "timeout", "wrong") if s in checks), "ok")


def local_rows(root):
    rows = {}
    for item in read(root / "task1_grading.json")["samples"]:
        k = item["sample_id"]
        src = (root / item["input"]["code_file"]).read_text(encoding="utf-8-sig")
        raw, detail, info = [read(RUNS / folder / (k+".json"))
                             for folder in ("rl/tests", "refined/probes", "task2_v2/warnings")]
        require(raw["kind"] == KINDS[item["input"]["exam_id"]] and raw.get("revision") == 4
                and info["key"] == warning_key(src) and detail["key"] == signature(src, raw["kind"]),
                "Stale evidence " + k)
        labels, x = rule_labels(src, raw, detail, info["warnings"], edge=False)
        rows[k] = dict(src=src, detail=detail, x=x, rule=labels)
    return rows


def extra_jobs(rows, levels):
    for key, row in rows.items():
        x = row["x"]
        if levels[key] != 2 or not x["compiled"] or x["blank"]:
            continue
        if x["kind"] == "name":
            if any(bug in PREFIX for bug, _ in row["detail"].get("checks", [])):
                yield key, ("name", row["src"], "1")
        elif x["multi"] and isinstance(x["data"], list) and not x["parts"].get("limited"):
            opt = "1" if x["parts"].get("1") == x["data"] else "6"
            yield key, (x["kind"], row["src"], opt)


def levels_for(root, rows):
    space = read(root / "label_space.json")
    items = read(root / "task3_feedback.json")["samples"]
    indexed = {r["sample_id"]: r for r in items}
    require(len(items) == len(rows) and rows.keys() == indexed.keys(), "Task 3 ID mismatch")
    if root == RELEASE:
        audit_levels(read(LEVELS_FILE), indexed, space["feedback_level"])
    return {k: int(r["input"]["target_feedback_level"][6]) for k, r in indexed.items()}


def check_controls(pool):
    report = defaultdict(Counter)
    seeds = defaultdict(set)

    def record(branch, family, target, actual):
        seeds[branch].add(family)
        c = report[branch]
        if actual is None:
            c["unsupported"] += 1
        elif target == "ok":
            c["clean" if actual == "ok" else "false_positive"] += 1
        else:
            c["hit" if actual == target else "miss"] += 1

    pairs = list(controls())
    for (family, expected, job), obs in zip(pairs, pool.map(collect, [j for _,_,j in pairs])):
        kind = job[0]
        actual = None if obs is None else "ok"
        if obs:
            actual = obs[0][1] if kind == "name" else obs[0]
        record("A_name" if kind == "name" else "C_"+kind, family, expected, actual)
    pairs = list(part_controls())
    for (family, part, expected, _), outcome in zip(pairs, pool.map(separate_part, [j for _,_,_,j in pairs])):
        record("B_"+family.removeprefix("reference_").removesuffix("A"), family, expected, outcome)
    return {k: dict(seeds=sorted(seeds[k]), **{m:c[m] for m in
                     ("clean", "false_positive", "hit", "miss", "unsupported")}) for k,c in report.items()}


def prefix_edit(text, observations):
    """Replace generic prose with a verified witness. Retain any distinct primary diagnosis."""
    generic = LABEL_SENTENCE[3][0]
    if generic not in text:
        return text
    for primary in PREFIX:
        old = f"Ở phần ghép tên, {RESULTS[primary][0]}."
        if not text.startswith(old):
            continue
        # A different observed symptom adds information beyond the original diagnosis.
        for cond, bug, n in sorted(observations, key=lambda o: o[1] == primary):
            if n < 2:
                continue
            note = f"Trong các ca thử mà {CONDITION[cond]}, {PREFIX[bug]}."
            if bug != primary:
                return text.replace(generic, note)
            return (note + text[len(old):]).replace(" " + generic, "")
    return text


def csv_edit(text, kind, symptoms):
    """Only replace a statement on the same observed property, keeping caveats and the P1 gate."""
    if not symptoms:
        return text
    if symptoms[0] in ("short", "extra"):
        direction = "ít hơn" if symptoms[0] == "short" else "nhiều hơn"
        return text.replace("Ở P1, số bản ghi trả về khác số dòng dữ liệu trong tệp thử.",
                            f"Ở P1, số bản ghi trả về {direction} số dòng dữ liệu trong tệp thử.")
    if symptoms[0] in ("name", "order"):
        reason = ("danh sách tên vẫn chưa khớp với tệp ngay cả khi bỏ qua thứ tự" if symptoms[0] == "name"
                  else "thứ tự tên khác thứ tự trong tệp dù các tên đều có mặt")
        return text.replace("P1 trả đủ số bản ghi nhưng tên hoặc thứ tự không khớp với tệp.",
                            f"P1 trả đủ số bản ghi nhưng {reason}.")
    item = "tướng" if kind == "battle" else "trận đánh"
    specifics = [FIELDS[f] for f in symptoms if f in FIELDS]
    if "item_count" in symptoms:
        specifics.append("số lượng " + item)
    if "item_first" in symptoms:
        specifics.append(item + " đầu tiên trong danh sách")
    if specifics:
        text = text.replace("một số trường chi tiết chưa khớp với tệp.",
                            ", ".join(specifics) + " chưa khớp với tệp.")
        specific_items = [s for s in specifics if item in s]
        if specific_items:
            text = text.replace("danh sách " + item, " và ".join(specific_items), 1)
    return text


def later_edit(text, x, outcomes):
    if not x["pass1"] or x["blocked"]:
        return text
    detail = {
        "list": ("thứ tự tên trong danh sách", "tên người có tuổi thọ cao nhất", "danh sách sau khi xóa theo quốc tịch"),
        "tree": ("thứ tự tên khi duyệt cây theo thứ tự giữa", "số người sinh trong năm được hỏi", "các nút còn lại sau khi lọc theo trận đánh"),
        "battle": ("thứ tự tên các trận đánh", "số trận trong khoảng năm", "danh sách sau khi lọc theo tên tướng"),
    }
    for part in "234":
        status = outcomes.get(part)
        if (status not in ("ok", "wrong", "timeout", "crash") or part in x["missing"] or x["parts"].get(part) is not None
                or re.search(rf"\bP{part}\b", text)):
            continue
        if status == "wrong":
            issue = detail[x["kind"]][int(part)-2]
            note = f"Khi thử riêng hàm P{part}, {issue} chưa khớp với kết quả mong đợi ở một số ca."
        elif status == "crash":
            note = f"Hàm P{part} dừng bất thường ở một số ca thử riêng."
        elif status == "timeout":
            note = f"Hàm P{part} không kết thúc trong thời gian thử riêng."
        else:
            note = f"P{part} cho kết quả đúng trên các ca thử riêng."
        if status in ("wrong", "crash"):
            text = text.replace(" " + LABEL_SENTENCE[6][0], "")
        before = re.search(rf"(?=P[{int(part)+1}-4]\b)", text) if part != "4" else None
        at = before.start() if before and text[before.start()-2:before.start()] == ". " else len(text)
        text = " ".join(t for t in [text[:at].strip(), note, text[at:].strip()] if t)
    return text


def revise(row, tags, level, text, observations, later, variant):
    x = row["x"]
    if level != 2 or not x["compiled"] or x["blank"] or not tags:
        return text
    revised = text
    if "A" in variant and x["kind"] == "name" and observations:
        revised = prefix_edit(revised, observations)
    if "C" in variant and x["multi"] and observations:
        p1 = p1_status(x, row["detail"])
        if revised.startswith(p1):
            revised = csv_edit(p1, x["kind"], observations) + revised[len(p1):]
    if "B" in variant and x["multi"] and later:
        revised = later_edit(revised, x, later)
    if audit(revised, level, sorted(tags)) or leakage(revised, level):
        return text
    return revised


def make_baseline(rows, names, levels, labels):
    out = []
    for k, row in rows.items():
        y = set(labels[k]) - {7}
        text = render(row, y, levels[k])[1]
        out.append(dict(sample_id=k, output=dict(taxonomy_error=[names[i-1] for i in sorted(y)], feedback=text)))
    return out


def get_baselines(path, datasets, levels, names, proxy):
    sample, public = datasets[SAMPLE], datasets[RELEASE]
    if not path and not proxy:
        path = next((p for p in (RESULTS_DIR / V6_PATH, REBUILT, RUNS / "reproduced/task3/predictions.json")
                     if p.exists()), None)
    sample_labels = {k:r["rule"] for k,r in sample.items()}
    labels = {k:r["rule"] for k,r in public.items()}
    sample_source = "rules_only"
    if (not proxy and (SYNTHETIC / "dataset.json").exists() and (RUNS/"rl/review").is_dir()
            and all((RUNS/"rl/llm"/(k+".json")).exists() for d in datasets.values() for k in d)):
        from src.reproduce_best import preflight
        try:
            preflight(True)
        except ValueError as exc:
            if "Missing or stale second-pass" not in str(exc):
                raise
        else:
            real, synth = real_rows(SAMPLE, True), synthetic_rows()
            sample_source = "held_out_by_exam_kind"
            for kind in sorted({r["kind"] for r in real}):
                train = [r for r in real if r["kind"] != kind]
                test = [r for r in real if r["kind"] == kind]
                y = predict_public(dict(sample=train, synthetic=synth, public=test), .5, .4)[0]
                sample_labels.update({r["id"]:v for r,v in zip(test,y,strict=True)})
            if not path:
                test = real_rows(RELEASE, False)
                y = predict_public(dict(sample=real, synthetic=synth, public=test), .5, .4)[0]
                labels = {r["id"]:v for r,v in zip(test,y,strict=True)}
    baselines = {SAMPLE: make_baseline(sample, names, levels[SAMPLE], sample_labels)}
    if path:
        raw = read(path)
        base = validate(raw, set(public), 3, {}, names)
        pinned = digest(path) == EXPECTED[2]
        for k, saved in base.items():
            tokens = {names.index(t)+1 for t in saved["taxonomy_error"]}
            if render(public[k], tokens, levels[RELEASE][k])[1] != saved["feedback"]:
                require(pinned, "Supplied baseline differs from local V6 rendering at " + k)
                # The scored V6 is authoritative. Different local evidence cannot justify editing it.
                public[k]["freeze"] = True
        baselines[RELEASE] = raw
        source = "saved_v6"
    else:
        source = "regenerated_v6" if sample_source == "held_out_by_exam_kind" else "rules_only"
        baselines[RELEASE] = make_baseline(public, names, levels[RELEASE], labels)
    return baselines, source, sample_source


def evaluate(pool, dest, root, rows, levels, names, baseline):
    base = validate(baseline, set(rows), 3, {}, names)
    extra = list(extra_jobs(rows, levels))
    unique = list(dict.fromkeys(j for _,j in extra))
    probes = dict(zip(unique, pool.map(collect, unique), strict=True))
    obs = {k:probes[j] for k,j in extra}
    parts = defaultdict(dict)
    for k, p, code, expected, _ in jobs(root, rows):
        if levels[k] == 2 and rows[k]["x"]["parts"].get(p) is None:
            parts[k][p] = separate_part((code, expected))
    report = dict(n=len(rows), levels=Counter(levels.values()),
                  frozen_replay_mismatch=sum(bool(r.get("freeze")) for r in rows.values()),
                  compiler=sum(levels[k]==2 and not r["x"]["compiled"] for k,r in rows.items()),
                  functions=Counter(s or "unsupported" for group in parts.values() for s in group.values()),
                  variants={})
    if root == RELEASE:
        require(report["levels"] == {1:115, 2:163, 3:50} and report["compiler"] == 73, "Scope changed")
    for variant in ("baseline", "A", "B", "C", "ABC"):
        output, changed = [], {}
        for k, old in base.items():
            tags = {names.index(label)+1 for label in old["taxonomy_error"]}
            text = old["feedback"]
            if variant != "baseline" and not rows[k].get("freeze"):
                text = revise(rows[k], tags, levels[k], text, obs.get(k), parts.get(k), variant)
            require(not audit(text, levels[k], sorted(tags)) and not leakage(text,levels[k]), "Unsafe output " + k)
            if text != old["feedback"]:
                require(levels[k]==2 and rows[k]["x"]["compiled"], "Frozen text changed")
                changed[k] = rows[k]["x"]["kind"]
            output.append(dict(sample_id=k, output=dict(taxonomy_error=old["taxonomy_error"], feedback=text)))
        by_id = validate(output, set(rows), 3, {}, names)
        require(all(by_id[k]["taxonomy_error"] == base[k]["taxonomy_error"] for k in base), "Labels changed")
        metric = dict(changed=len(changed), by_kind=Counter(changed.values()), audit_errors=0, leakage=0)
        if root == SAMPLE:
            # Read reference feedback only after prediction. Never use it as features or for generation.
            gold = {r["sample_id"]: r["output"]["feedback"] for r in read(root/"task3_feedback.json")["samples"]}
            overlaps = [lexical(gold[k], by_id[k]["feedback"]) for k in by_id if levels[k]==2]
            metric.update(level2_word_f1=round(sum(overlaps)/len(overlaps), 5))
        else:
            path = dest / variant / "predictions.json"
            write(path, output, prediction=True)
            metric["sha256"] = digest(path)
        report["variants"][variant] = metric
    write(dest / ("public_checks.json" if root==RELEASE else "sample_checks.json"),
          dict(diagnostics=obs, independent=parts))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--baseline", type=Path, help="Saved Task 3 V6 JSON, checked against the local renderer")
    mode.add_argument("--proxy", action="store_true", help="Disable LLM and use fixed rule labels for diagnostics")
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    require(not PRIVATE and 1 <= args.workers <= 8, "Use the public split and 1 to 8 workers")
    datasets = {root: local_rows(root) for root in (SAMPLE, RELEASE)}
    levels = {root: levels_for(root, rows) for root,rows in datasets.items()}
    names = read(RELEASE/"label_space.json")["taxonomy_error"]
    base, source, sample_source = get_baselines(args.baseline, datasets, levels, names, args.proxy)
    filename = sha256((json.dumps(base[RELEASE], ensure_ascii=False, indent=2)+"\n").replace("\n","\r\n").encode()).hexdigest()
    dest = OUT / ("proxy" if source == "rules_only" else "pinned" if filename == EXPECTED[2] else "rebuilt")
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        checks = check_controls(pool)
        write(OUT / "controls.json", checks)
        require(all(c["clean"] and c["hit"] and not (c["miss"] or c["false_positive"] or c["unsupported"])
                    for c in checks.values()), "Control check failed, keep V6")
        report = dict(public_source=source, sample_source=sample_source, exact_scored_v6=filename==EXPECTED[2],
                      controls=checks, official_v8_score=None, seed=42)
        for root, split in ((SAMPLE, "sample"), (RELEASE, "public")):
            report[split] = evaluate(pool, dest, root, datasets[root], levels[root], names, base[root])
        require(report["public"]["variants"]["baseline"]["sha256"] == filename, "Baseline serialization differs")
        write(dest / "report.json", report)
        print(dest / "report.json")
        print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
