"""Task 3. Paired failures, prompt tolerance and a separate overflow sensitivity test."""

from collections import Counter
from hashlib import sha256
import re

from src.experiments.evaluate_v5 import metrics
from src.experiments.package_trials import publish
from src.experiments.task1_v6 import GCC11, STABLE
from src.experiments.task1_v9 import TRIAL
from src.experiments.task2_v11 import prompt_only, inputs
from src.experiments.task3_v14 import reader_style, SHA as SHA13
from src.grading.evidence import features
from src.grading.feedback_audit import audit, CODE, FIX
from src.grading.guided_feedback import leakage
from src.grading.refined import write
from src.grading.task2_v5 import LABELS
from src.models.joint_llm import clean, PRIVATE
from src.paths import SAMPLE, RELEASE, LEVELS_FILE, RUNS
from src.probes.detail_probes import signature
from src.probes.synthetic_data_generator import function_span
from src.probes.round16_pairs import diagnostics
from src.quickcheck import audit_levels, read, require, load, validate
from src.reproduce_best import feedback_level
from src.submission_archive import digest

OUT = RUNS / "experiments/task3_v15"
SHA14 = "73eecd2163422794dcd1e4cc54bbcfe52d65aeaba2eb11309a0f29cb654ba7cd"


def codes(row):
    return {LABELS.index(t) + 1 for t in row["taxonomy_error"]}


def prompt_verified(src, kind):
    tag = sha256(("prompt-v1" + kind + src + repr(list(inputs(kind)))).encode()).hexdigest()
    path = OUT / "controls" / (tag + ".json")
    if not path.exists():
        write(path, dict(tag=tag, passed=prompt_only(src, kind)))
    result = read(path)
    require(result["tag"] == tag, "Wrong prompt control")
    return result["passed"] is True


def evidence(cache, k, src):
    base = read(cache / "rl/tests" / (k + ".json"))
    x = features(src, base, None)
    detail = read(cache / "refined/probes" / (k + ".json"))
    require(detail["key"] == signature(src, x["kind"]) and base["revision"] == 4, "Unexpected evidence")
    retry = []
    if x["compiled"] and not x["multi"]:
        extra = read(cache / "task13/probes" / (k + ".json"))
        require(extra["key"] == sha256(("1" + x["kind"] + src).encode()).hexdigest(), "Wrong retry")
        retry = extra.get("results", [])
    return x, Counter(t for t, _ in detail.get("checks", [])), retry


def paired_note(kind, tags, level, pairs, checks):
    if kind == "name" and 3 in tags and tags <= {3, 8}:
        tie, resume, tail = pairs["tie"], pairs["resume"], pairs["tail"]
        if level == 2:
            if tie == ["ok", "nonminimal"] * 6:
                text = (
                    "Ở bước chọn tiền tố của tên đầu, kết quả đúng khi ký tự thứ hai nhỏ hơn chữ đầu của tên sau. "
                    "Khi hai ký tự bằng nhau, tên ghép vẫn hợp lệ nhưng sai vì chưa nhỏ nhất theo thứ tự từ điển."
                )
                if resume == ["ok", "invalid"] * 6:
                    text += " Khi một ký tự nhỏ hơn xuất hiện sau ký tự lớn hơn, chuỗi in ra còn vi phạm điều kiện ghép hai tiền tố."
                return "prefix_equal", text
            if tail == ["nonminimal"] * 12 and pairs["short"] == ["ok"] * 12:
                return "prefix_end", (
                    "Ở phần chọn tiền tố, bài cho kết quả đúng với tên đầu chỉ có một chữ. "
                    "Khi các chữ còn lại của tên đầu đều nhỏ hơn chữ mở đầu tên sau, kết quả sai vì tên ghép chưa nhỏ nhất theo thứ tự từ điển."
                )
        if level == 3 and "no_suffix" in sum(pairs.values(), []) and "no_suffix" in (tail[0], resume[0]):
            return "lost_suffix", (
                "Ở phần ghép tên, có ca chuỗi in ra bị thiếu ký tự cuối của kết quả mong đợi. "
                "Tên đăng nhập sai vì không còn là phép ghép hai tiền tố khác rỗng. "
                "Em thử đánh dấu phần đóng góp của từng tên vào chuỗi ngay trước lúc in."
            )
    if (
        kind == "uniq"
        and level == 3
        and tags == {3, 5}
        and checks["wrong_count"]
        and (
            pairs["zero"] == ["ok", "other"] * 6
            and all(v == ["ok"] * 12 for k, v in pairs.items() if k != "zero")
        )
    ):
        return "repeat_zero", (
            "Ở bước loại trùng, mảng cho kết quả đúng với số dương lặp lại nhưng sai khi cùng các vị trí đó chứa số 0. "
            "Một số ca có số 0 cũng báo sai số lượng giá trị phân biệt. "
            "Em thử theo dõi biến đếm ở lần gặp số 0 đầu tiên và lần gặp tiếp theo."
        )
    return None


def overflow_only(ev, panel, paired):
    if panel != ["ok"] * 40 or paired != ["ok"] * 48:
        return False
    for x, checks, retry in ev:
        if (
            x["kind"] != "arm"
            or x["hard"]
            or x["pow"]
            or x["counts"] != {"ok": 28}
            or sum(checks.values()) != 40
            or set(checks) != {"ok", "overflow"}
            or not 1 <= checks["overflow"] <= 2
            or retry != ["ok"] * 40
        ):
            return False
    return True


def quoted_parameter(src):
    """A string literally spelling the formal P1 parameter, not a generic CSV path."""
    src = clean(src)
    try:
        i, j = function_span(src, "prob1")
    except (ValueError, IndexError):
        return False
    header = src[:i].split("prob1")[-1]
    param = re.search(r"\(\s*(?:const\s+)?(?:std::)?string\s*&?\s*(\w+)\s*[,)]", header)
    if not param:
        return False
    files = re.findall(r'(?:\.\s*open|\bi?fstream\s+\w+)\s*\(\s*"([^"]+)"', src[i:j])
    return bool(files) and set(files) == {param[1]}


def propose(src, level, tags, old, ev, panel, pairs, strict=False):
    x, checks, retry = ev[0]
    kind = x["kind"]
    if not tags or any(not u["compiled"] or u["kind"] != kind for u, _, _ in ev):
        return None
    if x["multi"]:
        # Prioritize the one directly observable prerequisite failure over downstream guesses.
        marker = "P1 là câu tiên quyết nên P2–P4 không được chấm."
        if (
            level == 2
            and {3, 9} <= tags <= {3, 4, 9, 10}
            and marker in old
            and "Kiểm tra riêng" in old
            and all(u["blocked"] and isinstance(u["data"], list) and u["data"] == x["data"] for u, _, _ in ev)
            and reader_style(src) == "path"
            and (not strict or quoted_parameter(src))
        ):
            head = old.partition(marker)[0].removeprefix("P1 sai. ")
            if strict:
                return (
                    "path",
                    {9},
                    (
                        "Trong P1, hàm mở tệp có tên cố định trùng với tên tham số. "
                        "Đường dẫn người gọi truyền vào không được dùng ở lần mở này. " + head + marker
                    ),
                )
            return (
                "path",
                {9},
                (
                    "Trong P1 có thao tác mở tệp bằng tên cố định nên lần mở này không dùng tên tệp được truyền vào. "
                    + head
                    + marker
                ),
            )
        return None
    if not pairs or len(panel) != 40 or checks != ev[1][1] or retry != ev[1][2]:
        return None
    vals = sum(pairs.values(), [])
    if len(vals) != 48 or any(u["counts"]["time"] or u["counts"]["crash"] or u["hard"] for u, _, _ in ev):
        return None
    if (
        tags == {2}
        and level == 1
        and panel + vals == ["prompt"] * 88
        and retry
        and set(retry) == {"presentation"}
        and prompt_verified(src, kind)
    ):
        return (
            "input_prompt",
            set(),
            "Phần kết quả khớp với yêu cầu trên các ca đã thử. Em tiếp tục phát huy nhé!",
        )
    if level == 1:
        if 3 in tags and 24 <= panel.count("ok") < 40 and 24 <= vals.count("ok") < 48:
            return (
                "mixed",
                tags,
                "Em đã làm đúng nhiều ca thử. Vẫn còn một số trường hợp cho kết quả chưa đúng.",
            )
        return None
    if panel + vals == ["silent"] * 88 and tags == {2, 3} and set(checks) == {"silent"}:
        code = clean(src)
        if not re.search(r"\b(?:cout|puts|putchar|printf|fprintf|write|fwrite|putc|fputs)\b", code):
            text = "Ở phần xuất kết quả, không thấy lệnh in ra màn hình. Bài chưa đúng vì chương trình kết thúc với đầu ra trống ở tất cả các ca thử."
            if level == 3:
                text += " Em thử lần theo dữ liệu từ lúc đọc vào đến lúc chương trình kết thúc."
            return "no_output", tags, text
    if (
        kind == "arm"
        and tags == {2, 3}
        and level == 3
        and panel + vals == ["ok"] * 88
        and retry == ["padding"] * 40
        and set(checks) == {"ok", "overflow"}
        and checks["overflow"] <= 2
    ):
        # Preserve the observed UB risk even though normalized output matches.
        return (
            "padding",
            tags,
            (
                "Ở phần in kết quả, khoảng trắng thừa làm sai định dạng dù giá trị đúng sau khi bỏ khoảng trắng. "
                "Phép tính cũng có nguy cơ tràn số nguyên ở đầu vào lớn. Em thử đối chiếu từng ký tự đầu ra và kiểm tra miền giá trị của tổng trung gian."
            ),
        )
    note = paired_note(kind, tags, level, pairs, checks)
    if note:
        return note[0], tags, note[1]


def score(gold, pred):
    summary = metrics(gold, pred)
    return {k: v for k, v in summary.items() if isinstance(v, (int, float))}


def run(root, strict=False):
    folder = OUT.with_name("task3_v15b") if strict else OUT
    public = root == RELEASE
    part = "public" if public else "sample"
    _, _, space, tables, sources = load(root)
    require(space["taxonomy_error"] == LABELS, "Taxonomy mismatch")
    if public:
        audit_levels(read(LEVELS_FILE), tables[2], space["feedback_level"])

    def version(v, sha):
        prev = OUT.parent / f"task3_v{v}"
        path = prev / ("predictions.json" if public else "sample.json")
        require(digest(path) == read(prev / "report.json")[part]["sha256"], "Version mismatch")
        if public:
            require(digest(path) == sha, "Changed public baseline")
        return validate(read(path), set(sources), 3, {}, LABELS)

    old = version(13, SHA13)
    base = version(14, SHA14)
    unstable = {
        k
        for v in ("gcc11", "gcc15")
        for k, flags in read(STABLE / (v + "_checks.json")).items()
        if not all(flags)
    }
    probes = {k: (a, p) for k, a, p in diagnostics(root)}
    changes, output, risky = {}, [], set()
    for k, prior in base.items():
        level = feedback_level(tables[2][k]["input"]["target_feedback_level"], space)
        src = sources[k]
        tags = codes(prior)
        text = prior["feedback"]
        if k not in unstable and (k in probes or 9 in tags):
            ev = [evidence(cc, k, src) for cc in (GCC11, RUNS)]
            panel, pairs = probes.get(k, ([], {}))
            if tags == {3} and level == 1 and overflow_only(ev, panel, sum(pairs.values(), [])):
                risky.add(k)
            result = propose(src, level, tags, text, ev, panel, pairs, strict)
            if result:
                branch, new, text = result
                require(new <= tags and (new or branch == "input_prompt"), "Unconfirmed tag removal")
                require(
                    level < 3 or ("Em thử" in text and not (CODE.search(text) or FIX.search(text))), branch
                )
                changes[k] = dict(level=level, branch=branch, removed=sorted(tags - new))
                tags = new
        require(not audit(text, level, sorted(tags)) and not leakage(text, level), "Invalid feedback")
        output.append(
            dict(
                sample_id=k, output=dict(taxonomy_error=[LABELS[t - 1] for t in sorted(tags)], feedback=text)
            )
        )
    out = validate(output, set(sources), 3, {}, LABELS)
    require({k for k in out if base[k] != out[k]} == changes.keys(), "Unexpected change")
    require(all(out[k] == old[k] for k in unstable if k in out), "Unstable row changed")
    dest = folder / ("predictions.json" if public else "sample.json")
    write(dest, output, prediction=True)
    write(folder / (part + "_changes.json"), changes)

    def diff(before):
        return dict(
            changed=sum(before[k] != out[k] for k in out),
            text=sum(before[k]["feedback"] != out[k]["feedback"] for k in out),
            labels=sum(codes(before[k]) != codes(out[k]) for k in out),
        )

    report = dict(
        n=len(out),
        from_v13=diff(old),
        from_v14=diff(base),
        by_rule=Counter(c["branch"] for c in changes.values()),
        by_level=Counter(c["level"] for c in changes.values()),
        overflow_kept=len(risky),
        audit_hits=0,
        leakage_hits=0,
        sha256=digest(dest),
    )
    if public:
        report.update(public_score=None)
    else:
        gold = [codes(tables[1][k]["output"]) for k in out]
        for ver, rows in (("v13", old), ("v14", base), ("v15", out)):
            report[ver] = score(gold, [codes(rows[k]) for k in out])
        report["ablation"] = {
            branch: score(
                gold, [codes(out[k] if changes.get(k, {}).get("branch") == branch else base[k]) for k in out]
            )
            for branch in ("input_prompt", "path")
        }
        report["ablation"]["ignore_overflow"] = score(
            gold, [set() if k in risky else codes(out[k]) for k in out]
        )
    return report


def main():
    require(not PRIVATE, "Public only")
    for strict in (False, True):
        name = "Task3_V15b" if strict else "Task3_V15"
        folder = OUT.with_name(name.lower())
        report = dict(sample=run(SAMPLE, strict), public=run(RELEASE, strict))
        print(name, report["public"])
        if strict:
            report["sample"]["v15b"] = report["sample"].pop("v15")
        write(folder / "report.json", report)
        metric = "v15b" if strict else "v15"
        require(
            report["sample"][metric]["sample_f1"] >= report["sample"]["v14"]["sample_f1"], "Sample regression"
        )
        publish(TRIAL / name, {"predictions.json": (folder / "predictions.json").read_bytes()})


if __name__ == "__main__":
    main()
