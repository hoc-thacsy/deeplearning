"""Read-only handoff for the public releases, documents and offline trials."""

from zipfile import ZipFile

from src.experiments import task2_v15, task3_v16a, round20, task1_after_v16, task3_v18
from src.paths import LEVELS_FILE, PRIVATE_DIR, PROJECT_ROOT, RELEASE, RESULTS_DIR, SAMPLE
from src.portable_results import check_or_restore
from src.quickcheck import read, require
from src.submission_archive import digest
from src.verify_submissions import BEST, BUNDLE, CURRENT, LATEST, LIVE, check_bundle, current_files, latest_files

DOCS = PROJECT_ROOT / "docs"
DOCUMENTS = {"BAO_CAO_VI.pdf", "MODEL_CARD_VI.pdf", "SLIDES_VI.pptx", "SLIDES_VI.pdf"}


def check_documents():
    with ZipFile(DOCS / "BO_NOP.zip") as bundle:
        require(sorted(bundle.namelist()) == sorted(DOCUMENTS), "Unexpected course package")
        for name in DOCUMENTS:
            require(bundle.read(name) == (DOCS / name).read_bytes(), f"Stale packaged document {name}")
    for filename in ("BAO_CAO_VI.md", "MODEL_CARD_VI.md", "BAN_GIAO_PC.md"):
        source = (DOCS / filename).read_text(encoding="utf-8")
        for name, score, _, _ in CURRENT:
            require(score.replace(".", ",") in source and name.split("_")[1] in source, filename)
    require((DOCS / "DONG_GOP.docx").is_file(), "Missing separate contribution form")


def check_december24():
    root = RESULTS_DIR / "NOP_BAI"
    model = RESULTS_DIR / "portable/diagnosis24"
    require(digest(model / "adapter.safetensors") == read(model / "report.json")["checkpoint_sha256"],
            "Qwen LoRA checkpoint changed")
    print("Kết quả ngày 23 và 24/12", DOCS / "THU_NGHIEM_24_12.md")
    entry = read(root / "03_DA_NOP/2026-12-24_Order24/manifest.json")["Task2_Order24"]
    saved = RESULTS_DIR / entry["file"]
    require(digest(saved) == entry["sha256"], "Order24 archive changed")
    print("Task 2 · Order24 · 0,3820 · hạng 4/15 · giữ làm mốc", saved)
    for name, changed in (("Task2_Focus24", 5), ("Task2_LoopFile24", 7)):
        folder = root / "02_THU_NGHIEM" / name
        trial = read(folder / "manifest.json")
        require(trial["base_sha256"] == entry["sha256"] and trial["changed"] == changed
                and digest(folder / "predictions.json") == trial["sha256"], "Task 2 trial mismatch")
        if name == "Task2_Focus24":
            print("Task 2 · Focus24 lưu để so sánh · chưa ưu tiên", folder / "predictions.json")
    study = RESULTS_DIR / "portable/research24"
    for info, adapter in (("partial24", "partial24"), ("size24", "exclude_listB")):
        require(digest(study / (adapter + ".safetensors")) == read(study / (info + ".json"))["sha256"],
                "Changed LoRA adapter " + adapter)
    checks = read(study / "checks.json")
    require(checks["task2"]["order_sha256"] == entry["sha256"], "Order24 baseline changed")
    require(checks["task3"] == read(root / "02_THU_NGHIEM/Task3_Evidence24/manifest.json"),
            "Stale Task 3 evidence summary")
    print("Deep Research và thí nghiệm LoRA ngày 24/12", DOCS / "NGHIEN_CUU_24_12.md")
    print("Phản biện Gemini và kiểm chứng", DOCS / "GEMINI_24_12.md")
    ledger = read(root / "03_DA_NOP/2026-12-23_Task1_Claude/manifest.json")
    current = ledger["Task1_Claude_V6"]
    require(digest(RESULTS_DIR / current["file"]) == current["sha256"], "V6 archive changed")
    print("Task 1 gần nhất · V6 · 0,9266", RESULTS_DIR / current["file"])
    for name, scored, note in (
        ("Task1_Gate24", "Task1_Claude_V4_0.9283", "Chỉ đối chiếu P1"),
        ("Task2_Order24", "Task2_Contrast_0.3798", "Đã có điểm ngày 24/12"),
        ("Task3_Evidence24", "Task3_Contrast_0.5305", "Thử nghiệm 8 phản hồi mức 2, chưa xác nhận phiên bản nộp"),
        ("Task3_Brief24", "Task3_Contrast_0.5305", "Chưa ưu tiên nộp"),
    ):
        base = root / "01_TOT_NHAT" / scored / "predictions.json"
        trial = root / "02_THU_NGHIEM" / name
        info = read(trial / "manifest.json")
        require(digest(base) == info["base_sha256"], f"{name} baseline changed")
        require(digest(trial / "predictions.json") == info["sha256"], f"{name} trial changed")
        if name == "Task2_Order24":
            require(info["sha256"] == entry["sha256"] and info["public_score"] == entry["public_score"],
                    "Mismatch between Order24 trial and archive")
        print(f"{scored} · Mốc đã chấm", base)
        print(f"{name} · {note}", trial / "predictions.json")


def check_december25():
    root = RESULTS_DIR / "NOP_BAI"
    reports = RESULTS_DIR / "portable/next25"
    summary = read(reports / "summary.json")
    ledger = read(root / "03_DA_NOP/2026-12-25_Proof25/manifest.json")
    entry = ledger["Task2_Proof25"]
    for number, candidate, reference in (
        (2, "Task2_Proof25", "Task2_Order24_0.3820"),
        (3, "Task3_Ground25", "Task3_Contrast_0.5305"),
    ):
        folder = root / "02_THU_NGHIEM" / candidate
        baseline = root / "01_TOT_NHAT" / reference / "predictions.json"
        path = folder / "predictions.json"
        info = read(folder / "manifest.json")
        require(info == summary[f"task{number}"] and info["sha256"] == digest(path)
                and info["base_sha256"] == digest(baseline), f"File changed for {candidate}")
        old = read(baseline)
        trial = read(path)
        require(len(trial) == len(old) == 328 and
                all(a["sample_id"] == b["sample_id"] for a,b in zip(old,trial)) and
                sum(a != b for a,b in zip(old,trial)) == info["changed"], "Unexpected trial rows")
        if number == 2:
            require(RESULTS_DIR / entry["file"] == path and RESULTS_DIR / entry["rollback"] == baseline
                    and all(entry[k] == info[k] for k in ("public_score", "micro_f1", "sha256", "base_sha256"))
                    and entry["public_score"] < entry["base_score"], "Task 2 submission mismatch")
            print("Task 2 · Proof25 · 0,3779 · hạng 5/15 · KHÔNG NỘP LẠI")
            print("Task 2 · đề xuất khôi phục Order24 · 0,3820", baseline)
        else:
            for review in ("blind.json", "individual.json"):
                require(read(reports / review)["sha256"] == digest(path), "Stale comparison")
            latest = ledger["Task3_unconfirmed_version"]
            require(latest["public_score"] == 0.532 and latest["file"] is None, "Unknown Task 3 release")
            print("Task 3 · giữ 0,5320 trên cổng · chưa xác định tệp nộp lúc 23:58")
    for filename in ("contrast.json", "consultation.json", "reader.json"):
        require(read(reports / filename), "Missing results " + filename)
    pair = root / "02_THU_NGHIEM/Task2_Pair25"
    trial = read(pair / "manifest.json")
    require(trial == read(reports / "precision.json")["candidate"]
            and digest(pair / "predictions.json") == trial["sha256"]
            and trial["base_sha256"] == entry["base_sha256"]
            and trial["status"] == "offline_only" and trial["public_score"] is None,
            "Pair25 changed")
    require(read(reports / "jury.json") and read(reports / "stack.json"), "Missing Task 2 comparison")
    require((DOCS / "SAU_PROOF25.md").is_file(), "Missing post-submission guide")
    print("Task 2 · Pair25 chỉ để nghiên cứu · chưa khuyên nộp", DOCS / "SAU_PROOF25.md")
    require((DOCS / "THU_NGHIEM_25_12.md").is_file(), "Missing 25 December guide")
    print("Hướng dẫn chọn lượt nộp ngày 25/12", DOCS / "THU_NGHIEM_25_12.md")


def main():
    check_bundle()
    count, archived, _ = check_or_restore(RESULTS_DIR)
    check_documents()
    task3_v16a.check(task3_v16a.FILE)
    round20.check()
    task1_after_v16.check_trial()
    task2_v15.check()
    task3_v18.check()
    manifest = read(RESULTS_DIR / BEST / "manifest.json")
    check_december24()
    print(f"Lịch sử 20/12 · {count} tệp kết quả · {archived} mục lưu trữ")
    print("Bảng public lúc 10:44 trước V19 | hạng 1/9 | hạng trung bình 1,33")
    for path, (name, score, rank, expected) in zip(latest_files(), LATEST, strict=True):
        print(f"{name} | {score} | hạng {rank} | SHA-256 {expected[:12]}")
        print(path)
    print("Nhật ký nộp", RESULTS_DIR / LIVE / "manifest.json")
    print("Bộ nền trước Hybrid")
    for path, (name, score, rank, expected) in zip(current_files(), CURRENT, strict=True):
        hour = manifest[name]["submitted_at"][11:16]
        print(f"{name} | {score} | hạng {rank} | {hour} | SHA-256 {expected[:12]}")
        print(path)
    print("Bản sao dự phòng", RESULTS_DIR / BEST / BUNDLE)
    print("Báo cáo và slide", DOCS / "BO_NOP.zip")
    print("Bảng đóng góp để nhóm điền và ký", DOCS / "DONG_GOP.docx")
    print("Task 1 V17 đạt 0,9123 | đã nộp lại V15 theo xác nhận của người học")
    print("Task 2 V15 đạt 0,3695 | Micro-F1 0,4922 | V13 cao hơn 0,0023", current_files()[1])
    print("Lượt nhầm 0,3797 đã được thay thế và loại khỏi so sánh", DOCS / "RA_SOAT_NOP_NHAM_TASK2.md")
    folder = RESULTS_DIR / "NOP_BAI/03_DA_NOP/2026-12-20_Task3_V19"
    v19 = read(folder / "manifest.json")["Task3_V19"]
    trial = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM/Task3_V19/predictions.json"
    require(v19["public_score"] == 0.5221 and digest(folder / v19["file"]) == v19["sha256"] == digest(trial),
            "Task 3 V19 archive mismatch")
    print("Trước Hybrid 23/12/2026 | 4/15 | V15, V15, V19 | 0,9180 / 0,3695 / 0,5221 | hạng 5, 5, 4")
    from src.replay_hybrid import check
    print("Các mốc lịch sử trước Contrast")
    check()
    from src.experiments.hybrid_regression import check as check_regressions
    check_regressions()
    from src.contrast_archive import check as check_contrast
    print("Hai lượt Contrast ngày 23/12", DOCS / "DOI_CHUNG_LOC_TRUNG.md")
    check_contrast()
    for name, baseline in zip(("Task1_V18", "Task2_V16", "Task3_V20"), current_files(), strict=True):
        directory = RESULTS_DIR / "NOP_BAI/02_THU_NGHIEM" / name
        info = read(directory / "manifest.json")
        path = directory / "predictions.json"
        require(info["base_sha256"] == digest(baseline), f"{name} baseline mismatch")
        require(info["sha256"] == digest(path), f"{name} prediction mismatch")
        require(info["public_score"] is None, f"Update the release status for {name}")
        print(f"{name} | thử nghiệm chưa có điểm public | SHA-256 {info['sha256'][:12]}", path)
    print("Kế hoạch và lịch sử", DOCS / "KE_HOACH_TOP_1.md")
    for name, path in (
        ("Mẫu", SAMPLE / "exams.json"),
        ("Public", RELEASE / "exams.json"),
        ("Mức phản hồi", LEVELS_FILE),
        ("Private", PRIVATE_DIR / "exams.json"),
    ):
        print(name, "tìm thấy" if path.is_file() else "thiếu", path)
    print("Hướng dẫn và các thử nghiệm tiếp theo", DOCS / "BAN_GIAO_PC.md")
    check_december25()


if __name__ == "__main__":
    main()
