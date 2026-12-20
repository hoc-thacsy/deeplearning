"""Read-only handoff for the public releases, documents and offline trials."""

from zipfile import ZipFile

from src.experiments import task3_v16a, round20, task1_after_v16, task3_v18
from src.paths import LEVELS_FILE, PRIVATE_DIR, PROJECT_ROOT, RELEASE, RESULTS_DIR, SAMPLE
from src.portable_results import check_or_restore
from src.quickcheck import read, require
from src.verify_submissions import BEST, BUNDLE, CURRENT, check_bundle, current_files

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


def main():
    check_bundle()
    count, archived, _ = check_or_restore(RESULTS_DIR)
    check_documents()
    task3_v16a.check(task3_v16a.FILE)
    round20.check()
    task1_after_v16.check_trial()
    task3_v18.check()
    manifest = read(RESULTS_DIR / BEST / "manifest.json")
    print(f"OK | {count} tệp kết quả | {archived} mục lưu trữ | 20/12/2026 lúc 07:00")
    for path, (name, score, rank, expected) in zip(current_files(), CURRENT, strict=True):
        hour = manifest[name]["submitted_at"][11:16]
        print(f"{name} | {score} | hạng {rank} | {hour} | SHA-256 {expected[:12]}")
        print(path)
    print("Bản sao dự phòng", RESULTS_DIR / BEST / BUNDLE)
    print("Báo cáo và slide", DOCS / "BO_NOP.zip")
    print("Bảng đóng góp để nhóm điền và ký", DOCS / "DONG_GOP.docx")
    print("Task 1 V17 đạt 0,9123 | đã nộp lại V15 theo xác nhận của người học")
    print("Task 3 | nếu thử, bắt đầu bằng V18a", task3_v18.FILES["V18a"])
    print("Giữ lượt khôi phục bản tốt nhất. Hướng dẫn lượt thứ hai", DOCS / "TASK3_V18.md")
    for name, path in (
        ("Mẫu", SAMPLE / "exams.json"),
        ("Public", RELEASE / "exams.json"),
        ("Mức phản hồi", LEVELS_FILE),
        ("Private", PRIVATE_DIR / "exams.json"),
    ):
        print(name, "tìm thấy" if path.is_file() else "thiếu", path)
    print("Hướng dẫn và các thử nghiệm tiếp theo", DOCS / "BAN_GIAO_PC.md")


if __name__ == "__main__":
    main()
