"""Level 2 wording only. Factor A localizes compiler errors, factor B diagnoses P1."""
import argparse
from collections import Counter
import json
import re

from src.experiments.task3_v16a import FILE_SHA
from src.grading.feedback_audit import audit
from src.grading.guided_feedback import leakage
from src.paths import LEVELS_FILE, RELEASE, RESULTS_DIR, RUNS, SAMPLE
from src.quickcheck import audit_levels, read, require, validate
from src.submission_archive import digest
from src.verify_submissions import files_0700

OUT = RUNS / "experiments/task3_v18"
TRIAL = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM"
VARIANTS = ("V18a", "V18b", "V18ab")
FILES = {name: TRIAL / ("Task3_"+name) / "predictions.json" for name in VARIANTS}
BASE = files_0700()[2]
MANIFEST = TRIAL / "Task3_V18a/manifest.json"
GATE = "P1 là câu tiên quyết nên P2–P4 không được chấm."
LOCATION = re.compile(r"Lỗi biên dịch(?: ở (P[1-4]))? tại dòng (\d+), cột (\d+)\. (.+)")
ROLES = {
    "list": ("đọc tệp", "tạo danh sách", "tìm tướng lớn tuổi nhất", "xóa theo quốc tịch"),
    "tree": ("đọc tệp", "dựng cây tìm kiếm", "đếm theo năm sinh", "xóa theo trận đánh"),
    "battle": ("đọc tệp", "tạo danh sách", "đếm theo khoảng năm", "xóa theo tên tướng"),
}


def compiler_reason(error, old):
    """Use closed Vietnamese descriptions. Never interpolate a GCC token or suggested repair."""
    if "was not declared in this scope" in error:
        return "Tên đang dùng chưa được khai báo trong phạm vi này."
    if "shadows a parameter" in error:
        return "Tên biến khai báo trong hàm trùng với tên một tham số."
    if "expected primary-expression before" in error:
        for token, location in (("')'", "trước dấu đóng ngoặc"), ("','", "trước dấu phẩy"),
                                ("'int'", "tại chỗ xuất hiện tên kiểu số nguyên")):
            if token in error:
                return f"Biểu thức thiếu toán hạng hợp lệ {location}."
    if "return-statement with no value" in error:
        m = re.fullmatch(r"Hàm được khai báo trả về (.+) nhưng lệnh trả về ở vị trí này không có giá trị\.", old)
        if m:
            return f"Hàm khai báo kết quả là {m[1]} nhưng lệnh trả về không có giá trị."
    if "does not name a type" in error:
        for name in ("General", "Battle", "string"):
            if error.startswith("'" + name + "'"):
                return f"Trình biên dịch chưa nhận diện được {name} là kiểu dữ liệu trong khai báo này."
    if "after struct definition" in error and old.startswith("Khai báo cấu trúc"):
        return old.replace(" thiếu dấu kết thúc sau phần định nghĩa.", " thiếu dấu kết thúc.")
    if old.startswith("Hàm có kiểu trả về khác void") and "return-statement with no value" in error:
        return "Hàm có khai báo kiểu kết quả nhưng lệnh trả về lại thiếu giá trị."
    return old


def compile_note(old, kind, obs, history):
    anchor = LOCATION.fullmatch(old)
    if not anchor or not obs or len(history) != 2 or history[0] != history[1]:
        return
    part, line, col, reason = anchor.groups()
    if (history[0]["compile"] or history[0].get("line") != int(line)
            or obs != dict(line=int(line), column=int(col))):
        return
    role = ""
    if part:
        if kind not in ROLES:
            return
        role = f" ở {part} ({ROLES[kind][int(part[1])-1]})"
    cause = compiler_reason(history[0]["err"], reason)
    if not role and cause == reason:
        return
    return "part" if role else "cause", f"Lỗi biên dịch{role} tại dòng {line}, cột {col}. {cause}"


def csv_note(old, tags, obs, gate, history, details):
    if not obs or not gate["group"].endswith("_blocked") or "P1" not in old or len(history) != 2:
        return
    tree = gate["kind"] == "tree"
    expected = {case+"_"+n for case in ("original", "reversed", "subset")
                for n in (["zero"] if tree else ["zero", "size"])}
    if set(obs) != expected:
        return
    states = {x[0] for x in obs.values()}
    lines = {x[1] for x in obs.values()}
    detail = next(iter(details.values())) if details.keys() == expected and len(set(details.values())) == 1 else None
    if set(gate["runs"]) != {"-O0", "-O2"} or any(not expected <= run.keys() for run in gate["runs"].values()):
        return
    full = [x for run in gate["runs"].values() for x in run.values()]
    if not full or any(state == "ok" for _,state in full):
        return
    issues = [rec.get("issues", {}) for rec in history]
    def corroborated(name):
        return all(all(d.get(slot, [None])[0] == name for slot in ("1", "5")) for d in issues)

    if states == {"return"} and tags == {3, 6} and len(lines) == 1 and None not in lines:
        line = next(iter(lines))
        if corroborated("return") and all(rec["1"][1] == line for rec in issues):
            return "missing_return", (f"Ở P1, hàm đọc tệp gần dòng {line} kết thúc mà không trả về giá trị. "
                                      f"Lỗi lặp lại trên cả ba tệp thử. {GATE}")
    if states == {"conversion"} and tags in ({6}, {3, 6}) and corroborated("conversion"):
        if detail in {"stoi", "stol", "stod", "stof"}:
            return "conversion", (f"P1 sai khi đọc tệp. Hàm {detail} gặp lỗi chuyển dữ liệu thành số "
                                  f"trên cả tệp gốc, tệp đảo thứ tự và tệp rút gọn. {GATE}")
    if states == {"ok"} and tags == {3, 6} and all(ordered and state == "runtime" for ordered,state in full):
        return "nested", ("Ở P1, hàm đọc đúng số bản ghi, tên và thứ tự. Khi kiểm tra thêm các trường "
                          f"chi tiết, chương trình dừng bất thường nên chưa xác nhận được toàn bộ dữ liệu. {GATE}")
    if tags != {3} or "gần dòng" in old:
        return
    if (states == {"bounds"} and tree and detail == "index" and all(state == "runtime" for _,state in full)
            and all({d.get(slot, [None])[0] for d in issues} in ({"bounds", "crash"}, {"bounds"})
                    for slot in ("1", "5"))):
        return "bounds", ("Ở P1, chương trình dừng bất thường khi đọc tệp. Phép kiểm tra giới hạn "
                          f"phát hiện chỉ số nằm ngoài phạm vi hợp lệ trên cả ba tệp thử. {GATE}")
    if states == {"count"} and all(state == "record_count" for _,state in full):
        if detail == "zero":
            return "zero_count", ("P1 trả sai số lượng bản ghi. Hàm báo không có bản ghi nào "
                                  f"trên cả tệp gốc, tệp đảo thứ tự và tệp rút gọn. {GATE}")
        return "count", ("Ở P1, số bản ghi trả về không khớp với số dòng dữ liệu "
                         f"trên cả tệp gốc, tệp đảo thứ tự và tệp rút gọn. {GATE}")
    if states == {"order"} and all(not ordered for ordered,_ in full):
        return "order", ("Khi kiểm tra riêng tên ở P1, hàm trả đủ số bản ghi nhưng tên "
                         f"hoặc thứ tự sai so với tệp trên cả ba ca thử. {GATE}")
    if (not tree and all(v[0] == ("count" if key.endswith("_zero") else "order")
                         for key,v in obs.items())):
        return "initial_count", ("Ở P1, khi số lượng ban đầu bằng 0, hàm trả sai số bản ghi. "
                                 f"Khi truyền sẵn số dòng, số lượng khớp nhưng tên hoặc thứ tự sai. {GATE}")
    return None


def check_rows(base, candidate, levels, labels):
    require(base.keys() == candidate.keys() == levels.keys(), "Mismatched IDs")
    changed = set()
    for k, row in candidate.items():
        require(row["taxonomy_error"] == base[k]["taxonomy_error"], "Labels changed")
        text, level = row["feedback"], levels[k]
        tags = [labels.index(x)+1 for x in row["taxonomy_error"]]
        require(not audit(text, level, tags) and not leakage(text, level), "Feedback audit failed")
        if row != base[k]:
            require(level == 2 and "GCC" not in text and "“" not in text, "Out of scope")
            changed.add(k)
    return changed


def feedback_input(row):
    # The labelled sample embeds the Task 2 answer. Only expose public input fields.
    fields = ("exam_id", "exam_type", "language", "code_file", "compile_log", "test_report",
              "target_feedback_level")
    return {key: row[key] for key in fields if key in row}


def inputs(root):
    table = read(root / "task3_feedback.json")
    samples = {r["sample_id"]:feedback_input(r["input"]) for r in table["samples"]}
    require(len(samples) == len(table["samples"]) == table["n_samples"], "Duplicate IDs")
    space = read(root / "label_space.json")
    allowed = {d["level"]:int(d["level"].split()[1]) for d in space["feedback_level"]}
    levels = {k:allowed[inp["target_feedback_level"]] for k,inp in samples.items()}
    require(set(levels.values()) <= {1, 2, 3}, "Unsupported level")
    if root == RELEASE:
        require(Counter(levels.values()) == {1:115, 2:163, 3:50}, "Unexpected level distribution")
        if LEVELS_FILE.exists():
            audit_levels(read(LEVELS_FILE), {r["sample_id"]:r for r in table["samples"]}, space["feedback_level"])
    return samples, levels, space["taxonomy_error"]


def generate(root, probes, gates, *, public_base=None):
    from src.experiments.task3_v7 import part_at
    from src.probes.task3_v18 import GCC11, fingerprint, csv_for, KINDS
    from src.grading.refined import write
    samples, levels, labels = inputs(root)
    public = root == RELEASE
    path = (public_base or BASE) if public else RUNS / "experiments/task3_v16a/sample.json"
    if public:
        require(digest(path) == FILE_SHA, "Wrong V16a input")
    base = validate(read(path), set(samples), 3, {}, labels)
    exams = {r["exam_id"]:r for r in read(root / "exams.json")["exams"]}
    updates = {"a": {}, "b": {}}
    rules = Counter()
    for k, row in base.items():
        if levels[k] != 2 or k not in probes:
            continue
        inp = samples[k]
        exam = exams[inp["exam_id"]]
        kind = KINDS[inp["exam_id"]]
        src = (root / inp["code_file"]).read_text(encoding="utf-8-sig")
        probe = probes[k]
        factor = "a" if "compiler" in probe else "b"
        data = csv_for(exam) if factor == "b" else None
        require(fingerprint(src, data) == probe["stamp"], "Stale probe")
        old = row["feedback"]
        tags = {labels.index(x)+1 for x in row["taxonomy_error"]}
        if factor == "a":
            history = [read(cc / "rl/tests" / (k+".json")) for cc in (GCC11, RUNS)]
            edit = compile_note(old, kind, probe["compiler"], history) if 1 in tags else None
            if edit and edit[0] == "part":
                line = probe["compiler"]["line"]
                if src.splitlines()[line-1].strip() == "}":
                    line -= 1
                require(part_at(src, line, kind)[:2] == LOCATION.fullmatch(old)[1], "Unverified part")
        else:
            history = [read(cc / "refined/probes" / (k+".json")) for cc in (GCC11, RUNS)]
            edit = csv_note(old, tags, probe["csv"], gates[k], history, probe["details"])
        if edit and edit[1] != old:
            rules[edit[0]] += 1
            updates[factor][k] = dict(row, feedback=edit[1])
    require(updates["a"].keys().isdisjoint(updates["b"]), "Factors overlap")
    result = dict(rules=rules)
    for name in VARIANTS:
        out = base.copy()
        for factor in name[3:]:
            out.update(updates[factor])
        records = [dict(sample_id=k, output=r) for k,r in out.items()]
        verify = validate(records, set(base), 3, {}, labels)
        changed = check_rows(base, verify, levels, labels)
        dest = OUT / name / ("predictions.json" if public else "sample.json")
        write(dest, records, prediction=True)
        result[name] = dict(changed=len(changed), sha256=digest(dest),
                            before_words=sum(len(base[k]["feedback"].split()) for k in changed),
                            after_words=sum(len(out[k]["feedback"].split()) for k in changed))
    return result


def check():
    require(digest(BASE) == FILE_SHA, "Expected V16a")
    info = read(MANIFEST)
    require(info["base_sha256"] == FILE_SHA, "Wrong manifest")
    base = {r["sample_id"]:r["output"] for r in read(BASE)}
    require(len(base) == 328, "Expected 328 IDs")
    labels = levels = None
    if (RELEASE / "exams.json").exists():
        _, levels, labels = inputs(RELEASE)
    edits = {}
    for name, path in FILES.items():
        require(digest(path) == info["public"][name]["sha256"], "Wrong Task 3 payload")
        rows = read(path)
        out = {r["sample_id"]:r["output"] for r in rows}
        require(len(rows) == 328 and out.keys() == base.keys(), "Wrong IDs")
        require(all(o["taxonomy_error"] == base[k]["taxonomy_error"] for k,o in out.items()), "Label drift")
        if levels is not None:
            check_rows(base, validate(rows, set(base), 3, {}, labels), levels, labels)
        edits[name] = {k:r for k,r in out.items() if r != base[k]}
        require(len(edits[name]) == info["public"][name]["changed"] > 0, "Unexpected edit count")
    a, b, both = (edits[n] for n in VARIANTS)
    require(a.keys().isdisjoint(b) and (a | b) == both, "Incorrect combination")
    return info


def build():
    from src.experiments.package_trials import publish
    from src.grading.refined import write
    require(digest(BASE) == FILE_SHA, "Wrong V16a")
    probes = read(RUNS / "task3_v18_probes.json")
    gates = read(RUNS / "task1_recheck.json")
    report = dict(base_sha256=FILE_SHA, sample=generate(SAMPLE, probes, gates),
                  public=generate(RELEASE, probes, gates))
    write(OUT / "manifest.json", report)
    for name, path in FILES.items():
        publish(path.parent, {path.name: (OUT / name / path.name).read_bytes()})
    publish(MANIFEST.parent, {MANIFEST.name: (OUT / MANIFEST.name).read_bytes()})
    return check()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    print(json.dumps(build() if parser.parse_args().build else check(), indent=2))
