from pathlib import Path
import sys
import re
import unicodedata

ENTITY_DIR = Path("wiki/entities/vat_tu")

INTENT_WORDS = {
    "giá", "gia", "của", "cua", "cho", "tôi", "toi",
    "tìm", "tim", "xem", "bao", "nhiêu", "nhieu",
    "là", "la", "hàng", "hang", "vật", "vat", "tư", "tu"
}


def has_vietnamese_accent(text: str) -> bool:
    decomposed = unicodedata.normalize("NFD", text)
    return any(unicodedata.category(ch) == "Mn" for ch in decomposed)


def normalize_no_accent(text: str) -> str:
    text = str(text).lower()
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def normalize_keep_accent(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"[^\w\sÀ-ỹ]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text: str):
    return normalize_keep_accent(text).split()


def extract_title(text: str, fallback: str):
    for line in text.splitlines():
        if line.startswith("# "):
            return line.replace("# ", "").strip()
    return fallback


def extract_field(text: str, field_name: str):
    pattern = rf"- {re.escape(field_name)}:\s*(.*)"
    match = re.search(pattern, text)
    if match:
        return match.group(1).strip()
    return ""


def get_query_terms(query: str):
    raw_terms = tokenize(query)
    raw_terms = [t for t in raw_terms if t not in INTENT_WORDS]

    normalized_terms = [
        normalize_no_accent(t)
        for t in raw_terms
        if normalize_no_accent(t) not in INTENT_WORDS
    ]

    return raw_terms, normalized_terms


def word_in_text(term: str, text: str):
    words = tokenize(text)
    return term in words


def normalized_word_in_text(term: str, text: str):
    words = normalize_no_accent(text).split()
    return term in words


def score_file(text: str, title: str, raw_terms, normalized_terms, use_accent_strict: bool):
    specs = extract_field(text, "Thông số kỹ thuật")
    source = extract_field(text, "Nguồn dữ liệu")

    score = 0

    for raw, norm in zip(raw_terms, normalized_terms):
        # Nếu người dùng nhập có dấu, ưu tiên tìm đúng dấu.
        # Ví dụ "bàn" không được nhầm với "bản".
        if use_accent_strict:
            if word_in_text(raw, title):
                score += 10
            if word_in_text(raw, specs):
                score += 4
            if word_in_text(raw, source):
                score += 1
        else:
            # Nếu người dùng nhập không dấu, dùng tìm kiếm bỏ dấu.
            if normalized_word_in_text(norm, title):
                score += 8
            if normalized_word_in_text(norm, specs):
                score += 3
            if normalized_word_in_text(norm, source):
                score += 1

    return score


def search(query: str):
    raw_terms, normalized_terms = get_query_terms(query)

    if not raw_terms:
        return [], raw_terms

    use_accent_strict = has_vietnamese_accent(query)

    results = []

    for file in ENTITY_DIR.rglob("*.md"):
        text = file.read_text(encoding="utf-8")
        title = extract_title(text, file.stem)

        score = score_file(text, title, raw_terms, normalized_terms, use_accent_strict)

        if score > 0:
            results.append({
                "score": score,
                "path": file,
                "title": title,
                "unit": extract_field(text, "Đơn vị tính"),
                "price": extract_field(text, "Giá thẩm định"),
                "date": extract_field(text, "Ngày thẩm định"),
                "certificate": extract_field(text, "Chứng thư thẩm định"),
                "source": extract_field(text, "Nguồn dữ liệu"),
            })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results, raw_terms


def main():
    if len(sys.argv) < 2:
        print('Cách dùng: python search_wiki.py "giá bàn"')
        return

    query = " ".join(sys.argv[1:])
    results, terms = search(query)

    print(f"Truy vấn: {query}")
    print(f"Từ khóa vật tư: {', '.join(terms)}")
    print("Ghi chú: nếu nhập có dấu, hệ thống ưu tiên tìm đúng dấu để tránh nhầm 'bàn' với 'bản'.")
    print(f"Tìm thấy {len(results)} vật tư liên quan")
    print("=" * 90)

    for i, item in enumerate(results[:20], start=1):
        print(f"{i}. {item['title']}")
        print(f"   Điểm phù hợp: {item['score']}")
        print(f"   File: {item['path']}")

        if item["price"]:
            print(f"   Giá thẩm định: {item['price']}")
        if item["unit"]:
            print(f"   Đơn vị tính: {item['unit']}")
        if item["date"]:
            print(f"   Ngày thẩm định: {item['date']}")
        if item["certificate"]:
            print(f"   Chứng thư: {item['certificate']}")
        if item["source"]:
            print(f"   Nguồn dữ liệu: {item['source']}")

        print("-" * 90)


if __name__ == "__main__":
    main()