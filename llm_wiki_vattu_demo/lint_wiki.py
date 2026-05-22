from pathlib import Path

WIKI_DIR = Path("wiki")


def main():
    issues = []

    for file in WIKI_DIR.rglob("*.md"):
        text = file.read_text(encoding="utf-8")

        if "[[" not in text:
            issues.append((file, "Trang không có wikilink"))

        if file.name != "log.md" and len(text.strip()) < 100:
            issues.append((file, "Trang quá ngắn"))

    print(f"Phát hiện {len(issues)} vấn đề:")

    for file, issue in issues[:50]:
        print("-", file, "=>", issue)


if __name__ == "__main__":
    main()