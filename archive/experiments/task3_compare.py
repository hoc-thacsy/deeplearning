"""Task 3 on the 32 labelled samples: template v3 vs template v4 vs controlled LLM rewrite.

All three use the same label set (v5 rule part) so only the text differs.
Deterministic measures: layered audit hits, level violations, label coverage, number grounding,
length. Reference measure: local LLM-as-judge (mistral) comparing each text with the
instructor's comment and gold labels. The judge shares weights with the rewriter, so a
self-preference bias is expected and reported; it is never used to choose the submission alone.
"""
import hashlib
import json
import re
import urllib.request

from src.grading.feedback_audit import audit, is_safe
from src.grading.task2_v5 import OUT
from src.grading.task3_v4 import feedback_v4
from src.grading.v4 import feedback_v3

MODEL = "mistral:latest"


def call(prompt, schema, port=11434):
    payload = {"model": MODEL, "prompt": prompt, "format": schema, "stream": False,
               "options": {"temperature": 0, "seed": 42, "num_predict": 300}}
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/generate", json.dumps(payload).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=600) as r:
        return json.loads(json.load(r)["response"])


RULES = {1: "Chỉ báo có vấn đề hoặc khen. KHÔNG nêu vị trí, nguyên nhân, KHÔNG đưa code.",
         2: "Nêu vị trí và nguyên nhân. KHÔNG đưa cách sửa cụ thể, KHÔNG đưa code, KHÔNG dùng từ 'hãy', 'nên', 'em thử'.",
         3: "Nêu vị trí, nguyên nhân và một hướng kiểm tra. KHÔNG đưa lời giải hay code."}


def rewrite(facts, level):
    prompt = ("Viết lại phản hồi tiếng Việt cho sinh viên, tự nhiên và ngắn gọn (tối đa 3 câu).\n"
              f"Quy định mức Level {level}: {RULES[level]}\n"
              "Chỉ dùng đúng các sự kiện dưới đây, không thêm sự kiện, số liệu hay tên biến mới:\n" + facts)
    return call(prompt, {"type": "object", "properties": {"feedback": {"type": "string"}}, "required": ["feedback"]})["feedback"].strip()


def judge(teacher, gold, text, level):
    prompt = ("Bạn đánh giá phản hồi tự động so với nhận xét của giảng viên.\n"
              f"Nhận xét giảng viên: \"{teacher}\"\nNhãn lỗi đúng: {gold}\n"
              f"Phản hồi cần chấm (Level {level}): \"{text}\"\n"
              "Cho điểm diagnosis từ 0 đến 10: phản hồi chẩn đoán đúng vấn đề mà giảng viên nêu tới mức nào "
              "(không đòi hỏi chi tiết vượt quá mức yêu cầu). violation=true nếu Level 1-2 mà đưa code sửa hoặc lời giải.")
    schema = {"type": "object", "properties": {"diagnosis": {"type": "integer"}, "violation": {"type": "boolean"}},
              "required": ["diagnosis", "violation"]}
    out = call(prompt, schema)
    return max(0, min(10, int(out["diagnosis"]))), bool(out["violation"])


def main():
    from src.experiments.evaluate_v5 import SAMPLE, load_all
    data = load_all()
    real = data["sample"]
    rows = {r["sample_id"]: r for r in json.loads((SAMPLE / "task3_feedback.json").read_text(encoding="utf-8"))["samples"]}
    cache = OUT / "task3_compare.json"
    store = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    names = ["Lỗi biên dịch", "Lỗi nhập/xuất", "Lỗi logic", "Lỗi vòng lặp", "Lỗi mảng/chuỗi",
             "Lỗi hàm", "Lỗi edge case", "Lỗi thuật toán", "Lỗi hard-code", "Lỗi style"]
    summary = {}
    for r in real:
        k = r["id"]
        level = int(rows[k]["input"]["target_feedback_level"][6])
        teacher = rows[k]["output"]["feedback"]
        tags = set(r["rule"]) - {7}
        gold = sorted(names[i - 1] for i in r["y"])
        texts = {"template_v3": feedback_v3(r["x"], tags, r["detail"], level),
                 "template_v4": feedback_v4(r["x"], tags, r["detail"], level)}
        key = f"{k}:llm:{hashlib.sha256(texts['template_v4'].encode()).hexdigest()[:12]}"
        if key not in store:
            store[key] = rewrite(texts["template_v4"], level) if level >= 2 else texts["template_v4"]
        llm = store[key]
        numbers = set(re.findall(r"\b\d+\b", texts["template_v4"]))
        texts["llm_controlled"] = llm if is_safe(llm, level, sorted(tags), numbers) else texts["template_v4"]
        texts["llm_raw"] = llm
        for name, text in texts.items():
            jkey = f"{k}:{name}:judge:{hashlib.sha256(text.encode()).hexdigest()[:12]}"
            if jkey not in store:
                store[jkey] = judge(teacher, gold, text, level)
            score, violation = store[jkey]
            hits = audit(text, level, sorted(tags), numbers)
            s = summary.setdefault(name, {"judge_diagnosis": 0, "judge_violation": 0, "audit_severe": 0,
                                          "coverage_missing": 0, "ungrounded_numbers": 0, "words": 0, "fallback": 0})
            s["judge_diagnosis"] += score / len(real)
            s["judge_violation"] += violation
            s["audit_severe"] += sum(h[0] in {"code", "fix", "compiler", "location", "cause", "solution", "praise", "consistency"} for h in hits)
            s["coverage_missing"] += sum(h[0] == "coverage" for h in hits)
            s["ungrounded_numbers"] += sum(h[0] == "grounding" for h in hits)
            s["words"] += len(text.split()) / len(real)
        summary["llm_controlled"]["fallback"] += texts["llm_controlled"] != llm
        cache.write_text(json.dumps(store, ensure_ascii=False, indent=1), encoding="utf-8")
        print(k, level, flush=True)
    for s in summary.values():
        s["judge_diagnosis"] = round(s["judge_diagnosis"], 3)
        s["words"] = round(s["words"], 1)
    examples = [{"id": r["id"], "teacher": rows[r["id"]]["output"]["feedback"][:200],
                 "llm_raw": [v for kk, v in store.items() if kk.startswith(r["id"] + ":llm:")][-1:]} for r in real[:6] + real[-6:]]
    (OUT / "task3_compare_summary.json").write_text(json.dumps({"summary": summary, "examples": examples},
                                                               ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
