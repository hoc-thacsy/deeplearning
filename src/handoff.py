"""Read-only handoff for the public releases, documents and offline trials."""

from zipfile import ZipFile

from src.experiments import task2_v15, task3_v16a, round20, task1_after_v16, task3_v18
from src.paths import LEVELS_FILE, PRIVATE_DIR, PROJECT_ROOT, RELEASE, RESULTS_DIR, SAMPLE
from src.portable_results import check_or_restore
from src.quickcheck import read, require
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
    print(f"OK | {count} tệp kết quả | {archived} mục lưu trữ | 20/12/2026 lúc 10:44")
    print("Bảng public 1/9 | hạng trung bình 1,33 | lượt đang hiển thị")
    for path, (name, score, rank, expected) in zip(latest_files(), LATEST, strict=True):
        print(f"{name} | {score} | hạng {rank} | SHA-256 {expected[:12]}")
        print(path)
    print("Nhật ký nộp", RESULTS_DIR / LIVE / "manifest.json")
    print("Điểm tốt nhất từng task trong các lần nộp đúng tệp")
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
    print("Giữ Task 3 V18b đạt 0,5282 | tăng 0,0030 so với V16a", current_files()[2])
    print("Kế hoạch 21/12", DOCS / "KE_HOACH_TOP_1.md")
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
