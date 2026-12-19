"""Task 3 V9: one diagnostic and one testable hint from two matching C++11 traces."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import re

from src.grading.feedback_audit import CODE, FIX, audit
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.grading.v4 import LABEL_SENTENCE
from src.models.joint_llm import KINDS, PRIVATE
from src.paths import LEVELS_FILE, RELEASE, RUNS
from src.probes.detail_probes import build_checked, explain, extra_cases, signature, symptom
from src.probes.probe_cpp import cases, sandbox
from src.quickcheck import audit_levels, load, read, require, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest

STABLE = RUNS / "experiments/stability"
BASE = STABLE / "task3/predictions.json"
OUT = RUNS / "experiments/task3_v9"
ROOTS = (RUNS / "experiments/gcc11", RUNS)
SINGLE = ("arm", "name", "uniq")
CASES = {kind: [*cases(kind), *extra_cases(kind)] for kind in SINGLE}
# Prefer a reproducible runtime fault to secondary output errors.
PRIORITY = ("bounds", "overflow", "return", "timeout", "invalid_prefix", "nonminimal",
            "excess_prefix", "missing_count", "duplicate", "order", "silent", "wrong_count",
            "different_values", "other_output", "format", "false_negative", "false_positive")


def forbidden_power(src, statement):
    """A direct call expression in the assignment, not just the function name in a comment."""
    if not re.search(r"do not use\W+pow\b", statement, re.I):
        return None
    masked = re.sub(r"""//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""",
                    lambda m: "".join("\n" if c == "\n" else " " for c in m[0]), src)
    if re.search(r"#\s*define\s+pow\b|\bpow\s*\([^;{}]*\)\s*\{", masked):
        return None
    match = re.search(r"(?:[=+*/-]|\breturn\s+)\s*(?:std::)?\bpow\s*\(", masked)
    return masked.count("\n", 0, match.end()) + 1 if match else None


def observation(kind, stdin, expected, rc, output, lines):
    """Only return structured observations. Never send student output into a template."""
    bug, line = symptom(rc, output, lines)
    if not bug:
        bug = explain(kind, stdin, expected, output)
    result = {"issue": bug, "line": line}
    if bug == "bounds" and line:
        m = re.search(r"runtime error: index (-?\d+) out of bounds for type '[^'\[\n]+\[(\d+)\]'", output)
        if m:
            index, size = map(int, m.groups())
            if 0 < size <= 10**7 and (index < 0 or index >= size):
                result.update(index=index, size=size)
    elif bug == "overflow":
        m = re.search(r"integer overflow: -?\d+ ([-*+]) -?\d+ cannot be represented", output)
        if m:
            result["operation"] = {"*":"nhân", "+":"cộng", "-":"trừ"}[m[1]]
    elif bug == "invalid_prefix" and not re.fullmatch("[a-z]+", output.strip()):
        # A prompt or separator is not proof of an invalid prefix computation.
        result["issue"] = "unparsed"
    elif bug == "wrong_count":
        first = output.split()[0]
        if re.fullmatch(r"-?\d{1,10}", first):
            result["direction"] = "ít" if int(first) < int(expected.split()[0]) else "nhiều"
    elif bug == "different_values":
        values, ref = output.split()[1:], expected.split()[1:]
        if len(values) != len(ref):
            result["length"] = "ít" if len(values) < len(ref) else "nhiều"
    return result


def common_cases(kind, first, second):
    matches = []
    for i, (a, b, (stdin, _)) in enumerate(zip(first, second, CASES[kind])):
        if a == b and a[0] in PRIORITY:
            matches.append((PRIORITY.index(a[0]), len(stdin), i, a[0], a[1]))
    return [(i, bug, line) for _, _, i, bug, line in sorted(matches)]


def replay(job):
    """Use the established sandbox. Keep only a repeat of the same symptom on the same input."""
    kind, src, choices, check_output = job
    if not choices:
        return None
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        if not build_checked(folder, src):
            return None
        def check(i, bug, line):
            stdin, expected = CASES[kind][i]
            rc, output = sandbox(folder, ["./main"], stdin)
            record = observation(kind, stdin, expected, rc, output, len(src.splitlines()))
            if record["issue"] == bug and record["line"] == line:
                record["case"] = i
                return record
            return None

        for option in choices[:3]:
            record = check(*option)
            if not record:
                continue
            if check_output and record["issue"] == "bounds":
                other = next((v for v in choices if v[1] in ("missing_count", "silent", "other_output")), None)
                if other and (second := check(*other)):
                    record["secondary"] = second
            return record
    return None


def evidence(pool, sources, exams, tasks, levels, saved):
    stamps = [(root / "evidence_inputs.sha256").read_text().strip() for root in ROOTS]
    require(stamps[0] == stamps[1], "Different code or CSV inputs")
    unstable = set()
    for ver in ("gcc11", "gcc15"):
        repeats = read(STABLE / (ver + "_checks.json"))
        unstable.update(k for k, values in repeats.items() if not all(values))
    queue, results = {}, {}
    for k, src in sources.items():
        kind = KINDS[tasks[k]["input"]["exam_id"]]
        if levels[k] == 1 or kind not in SINGLE or not saved[k]["taxonomy_error"] or k in unstable:
            continue
        probes = [read(root/"rl/tests"/(k+".json")) for root in ROOTS]
        require(all(r["kind"] == kind and r["revision"] == 4 for r in probes), "Stale tests")
        if not all(r["compile"] for r in probes):
            continue
        records = [read(root/"refined/probes"/(k+".json")) for root in ROOTS]
        require(all(r["key"] == signature(src, kind) for r in records), "Stale code evidence")
        checks = [r.get("checks", []) for r in records]
        options = common_cases(kind, *checks)
        if options:
            queue[k] = (kind, src, options, "Lỗi nhập/xuất" in saved[k]["taxonomy_error"])
        elif kind == "arm" and all(len(ch) == len(CASES[kind]) and all(b=="ok" for b,_ in ch) for ch in checks):
            line = forbidden_power(src, exams[tasks[k]["input"]["exam_id"]]["statement"])
            if line:
                results[k] = dict(issue="pow", line=line)
    for k, result in zip(queue, pool.map(replay, queue.values()), strict=True):
        if result:
            results[k] = result
    return results


def witness(kind, idx):
    data = CASES[kind][idx][0].split()
    if kind == "arm":
        return "Với số " + data[0]
    if kind == "name":
        return f"Với hai tên “{data[0]}” và “{data[1]}”"
    size = int(data[0])
    if size == 1:
        return f"Với mảng chỉ chứa phần tử {data[1]}"
    if size <= 9:
        return "Với mảng gồm các giá trị (" + ", ".join(data[1:]) + ")"
    if len(set(data[1:])) == 1:
        return f"Với mảng gồm {size} phần tử đều bằng {data[1]}"
    if len(set(data[1:])) == size:
        return f"Với mảng gồm {size} phần tử khác nhau"
    return f"Với mảng có {size} phần tử"


def describe(kind, rec):
    """Return a bounded observation and one question to investigate, never a correction."""
    issue, line = rec["issue"], rec["line"]
    if issue == "pow":
        return (f"Ở dòng {line}, bài kiểm tra số Armstrong dùng hàm pow để tính lũy thừa dù đề cấm dùng hàm này.",
                "mô phỏng phép tính lũy thừa của một chữ số mà không gọi hàm đó")
    scope = witness(kind, rec["case"])
    if issue == "bounds" and "index" in rec:
        index, size = rec["index"], rec["size"]
        if index < 0:
            detail = f"chỉ số âm {index} cho mảng có {size} phần tử"
            hint = "lần ngược xem chỉ số này nhận giá trị âm ở lượt nào"
        else:
            detail = f"chỉ số {index} cho mảng chỉ có {size} phần tử"
            hint = "đối chiếu chỉ số ở lượt gặp lỗi với vị trí cuối cùng hợp lệ của mảng"
        secondary = rec.get("secondary", {}).get("issue")
        note = {"missing_count":" Ở một ca khác, đầu ra thiếu số lượng giá trị phân biệt.",
                "silent":" Ở một ca khác, chương trình kết thúc mà không in kết quả.",
                "other_output":" Ở một ca khác, đầu ra còn có nội dung ngoài các số nguyên."}.get(secondary,"")
        return f"{scope}, phép truy cập ở dòng {line} sai vì dùng {detail}." + note, hint
    if issue == "overflow" and "operation" in rec:
        operation = rec["operation"]
        return (f"{scope}, phép {operation} ở dòng {line} làm tràn số nguyên nên kết quả trung gian có thể sai.",
                f"ghi lại hai toán hạng của phép {operation} qua từng lượt lặp trong hàm để tìm lúc giá trị vượt giới hạn")
    if issue == "return" and line:
        return (f"{scope}, hàm ở dòng {line} kết thúc mà không trả về giá trị nên kết quả có thể sai.",
                "lần theo đường chạy của hàm từ lượt lặp cuối đến điểm thoát")
    if issue == "false_negative":
        return (f"{scope}, chương trình kết luận sai và bỏ sót một số Armstrong.",
                "đối chiếu tổng trong hàm sau mỗi lượt lặp với tổng em tính tay cho số này")
    if issue == "timeout":
        return (f"{scope}, chương trình không kết thúc trong thời gian thử.",
                "so sánh giá trị điều khiển vòng lặp ở hai lượt liên tiếp để xem nó có tiến tới điều kiện dừng không")
    if issue == "invalid_prefix":
        return (f"{scope}, tên đăng nhập sai vì không thể tách thành hai tiền tố khác rỗng theo yêu cầu.",
                "đánh dấu ranh giới giữa hai phần của chuỗi in ra để xem mỗi tên đã đóng góp ký tự nào")
    if issue == "silent" and kind == "name":
        return (f"{scope}, đầu ra chưa đúng vì chương trình kết thúc mà không in tên đăng nhập.",
                "lần theo đường chạy từ lượt ghép ký tự đầu tiên đến bước in để tìm vị trí kết quả bị bỏ qua")
    if issue == "missing_count":
        return (f"{scope}, đầu ra sai định dạng vì có dãy giá trị phân biệt nhưng thiếu số lượng ở đầu.",
                "đối chiếu số phần tử còn lại sau lượt duyệt mảng cuối với phần đầu của dữ liệu đã in")
    if issue == "wrong_count" and "direction" in rec:
        relation = "lớn" if rec["direction"]=="nhiều" else "nhỏ"
        return (f"{scope}, số đầu tiên trong đầu ra chưa đúng vì {relation} hơn số giá trị phân biệt.",
                "ghi lại số giá trị khác nhau đã gặp sau từng lượt duyệt mảng và đối chiếu với số đã in")
    if issue == "different_values" and "length" in rec:
        return (f"{scope}, số lượng ở đầu kết quả đúng nhưng số phần tử in phía sau {rec['length']} hơn nên đầu ra vẫn sai.",
                "so sánh số phần tử thực sự được in với số lượng chương trình đã báo")
    if issue == "other_output":
        return (f"{scope}, đầu ra có nội dung ngoài các số nguyên mà đề yêu cầu.",
                "đối chiếu từng lượt in với định dạng đầu ra trong đề để nhận ra phần thừa")
    return None


def edit(old, kind, level, labels, rec):
    if not rec or not labels or level not in (2, 3):
        return old
    # Preserve V8's contrast tests. At Level 2, only refine a pre-existing bounds report.
    if level == 2 and (rec["issue"] != "bounds" or "chỉ số truy cập vượt giới hạn" not in old):
        return old
    pair = describe(kind, rec)
    if not pair:
        return old
    text, hint = pair
    if level == 3:
        text += " Em thử " + hint + "."
    if (audit(text, level, sorted(labels)) or leakage(text, level) or CODE.search(text) or FIX.search(text)
            or text.count("Em thử ") != int(level==3)):
        return old
    return text


def control_programs():
    """Known faults on independent non-student programs. No label estimation or fitting."""
    from src.probes.synthetic_data_generator import SEEDS
    for kind in SINGLE:
        for family, src in list(SEEDS[kind].items())[:2]:
            yield kind, family, "clean", src, set()
            if kind == "uniq":
                marker = "cout<<m;" if family == "uniqA" else "cout<<res.size();"
                for name, value in (("overcount", "2"), ("undercount", "0")):
                    yield kind, family, name, src.replace(marker, f"cout<<{value};"), {3,4,5}
                for name, index in (("negative", "-1"), ("upper", "4")):
                    injection = f"volatile int a9[3]={{}},i9={index},r9=a9[i9];"
                    yield kind, family, name, src.replace("int main(){", "int main(){"+injection), {5}
            elif kind == "arm":
                inject = "volatile int a9=1000000,b9=a9*a9;"
                yield kind, family, "multiply", src.replace("int main(){", "int main(){"+inject), {3,4}
                if family == "armA":
                    changed = src.replace("power(t%10,d)", "std::pow(t%10,d)")
                else:
                    changed = src.replace("for(int j=0;j<d;j++) p=p*(s[i]-'0');", "p=std::pow(s[i]-'0',d);")
                require(changed != src, "Control mutation missing")
                yield kind, family, "pow", "#include <cmath>\n"+changed, {8}
            else:
                marker = "cout<<r<<endl;" if family == "nameA" else "cout<<best(first,last);"
                yield kind, family, "silent", src.replace(marker, ""), {2,3,4}
                yield kind, family, "prefix", src.replace(marker, 'cout<<"q";'), {3,8}


# Fine-grained properties of each known fault. These tests do not rate prose quality.
PROPERTY = {
    "negative": r"chỉ số (?:âm|[-−])",
    "upper": r"chỉ số 4\b.*\b3 phần tử",
    "multiply": r"(?:phép nhân|tích).*tràn|tràn.*(?:phép nhân|tích)",
    "overcount": r"(?:lớn|nhiều|cao) hơn.*phân biệt",
    "undercount": r"(?:nhỏ|ít|thấp) hơn.*phân biệt",
    "pow": r"\bpow\b",
    "silent": r"không in|không xuất",
    "prefix": r"tiền tố khác rỗng",
}


def control_test(job):
    from src.grading.evidence import features
    from src.tasks.task3_v6 import render
    kind, family, fault, src, labels = job
    # Use case zero as a preselected witness so that both renderers get the very same observation.
    stdin, expected = CASES[kind][0]
    with TemporaryDirectory(dir="/tmp") as tmp:
        folder = Path(tmp)
        require(build_checked(folder, src), "Control compilation failed")
        rc, output = sandbox(folder, ["./main"], stdin)
    rec = observation(kind, stdin, expected, rc, output, len(src.splitlines()))
    rec["case"] = 0
    status = "crash" if rc else "ok" if rec["issue"]=="ok" else "wrong"
    x = features(src, dict(kind=kind, compile=True, tests=[status]), [0]*7)
    row = dict(x=x, detail=dict(checks=[[rec["issue"],rec["line"]]]))
    old = render(row, labels, 3)[1]
    if rec["issue"] == "ok" and kind == "arm":
        line = forbidden_power(src, "Do not use pow.")
        if line:
            rec = dict(issue="pow", line=line)
    new = edit(old, kind, 3, labels, rec)
    if fault == "clean":
        require(rec["issue"] == "ok" and old == new, "Unexpected fault on clean control")
        return dict(family=family, fault=fault, before=False, after=False)
    flags = [bool(re.search(PROPERTY[fault], t, re.I)) for t in (old,new)]
    return dict(family=family, fault=fault, before=flags[0], after=flags[1])


def controls(pool):
    tests = list(pool.map(control_test, control_programs()))
    faults = [r for r in tests if r["fault"] != "clean"]
    report = dict(clean=len(tests)-len(faults), clean_false_positives=0, faults=len(faults),
                  property_before=sum(r["before"] for r in faults), property_after=sum(r["after"] for r in faults),
                  cases=tests)
    require(all(r["after"] for r in faults), "Regression on controlled programs")
    return report


def check_change(kind, level, tags, text, rec):
    allowed = {str(abs(rec[p])) for p in ("index", "size", "line") if rec.get(p) is not None}
    if "case" in rec:
        allowed.update(re.findall(r"\d+", CASES[kind][rec["case"]][0]))
    require(not audit(text, level, tags, allowed), "Unsupported detail in revised feedback")
    require(not CODE.search(text) and not FIX.search(text), "Possible solution leakage")
    require(text.count("Em thử ") == int(level == 3), "Unexpected number of hints")
    require(level == 3 or (level == 2 and rec.get("issue") == "bounds"), "Unexpected level")


def generic_count(text):
    return sum(text.count(generic) for generic,_ in LABEL_SENTENCE.values())


def run():
    require(not PRIVATE, "Task 3 experiment uses public inputs")
    exams, _, space, tables, sources = load(RELEASE)
    names = space["taxonomy_error"]
    audit_levels(read(LEVELS_FILE), tables[2], space["feedback_level"])
    levels = {k:feedback_level(r["input"]["target_feedback_level"], space) for k,r in tables[2].items()}
    require(Counter(levels.values()) == {1:115, 2:163, 3:50}, "Expected 328 public requests")
    base_sha = digest(BASE)
    require(base_sha == read(STABLE/"report.json")["task3"]["sha256"], "Baseline checksum mismatch")
    saved = validate(read(BASE), set(sources), 3, {}, names)
    with ThreadPoolExecutor(max_workers=3) as pool:
        paired = controls(pool)
        traces = evidence(pool, sources, exams, tables[2], levels, saved)

    changes, issues, output = {}, Counter(), []
    stats = {v:Counter() for v in ("level","kind","generic","hint","details")}
    for k, original in saved.items():
        old, labels = original["feedback"], original["taxonomy_error"]
        tags = sorted(names.index(t)+1 for t in labels)
        level, kind = levels[k], KINDS[tables[2][k]["input"]["exam_id"]]
        rec = traces.get(k)
        text = edit(old, kind, level, tags, rec)
        require(not audit(text, level, tags) and not leakage(text, level), "Unsafe feedback for " + k)
        if old != text:
            check_change(kind, level, tags, text, rec)
            changes[k] = rec
            issues[rec["issue"]] += 1
            stats["level"][level] += 1
            stats["kind"][kind] += 1
            for when, value in (("before", old), ("after", text)):
                stats["generic"][when] += generic_count(value)
                if level == 3:
                    stats["hint"][when] += value.count("Em thử ") == 1
            for prop in ("index", "operation", "direction", "length", "secondary"):
                if prop in rec:
                    stats["details"][prop] += 1
            if rec["issue"] == "pow":
                stats["details"]["forbidden_call"] += 1
        output.append(dict(sample_id=k, output=dict(taxonomy_error=labels, feedback=text)))
    result = validate(output, set(sources), 3, {}, names)
    require(all(row["taxonomy_error"] == result[k]["taxonomy_error"] for k,row in saved.items()),
            "A predicted label changed")
    require(all(result[k] == saved[k] for k in saved if levels[k]==1), "Level 1 must remain unchanged")
    path = OUT/"predictions.json"
    write(path, output, prediction=True)
    require(validate(read(path), set(sources), 3, {}, names) == result, "Serialized output mismatch")
    write(OUT/"traces.json", changes)
    report = dict(n=len(result), baseline_sha256=base_sha, sha256=digest(path), public_score=None,
                  labels_unchanged=len(saved), levels=Counter(levels.values()), changed=len(changes),
                  changed_by_issue=issues, edits=stats, audit_hits=0, leakage_hits=0, controls=paired)
    write(OUT/"report.json", report)
    return report


if __name__ == "__main__":
    report = run()
    print({k:v for k,v in report.items() if k!="controls"})
