"""Build LLM Wiki demo for valuation items.

This script turns data/DatabaseExport.csv into a local Markdown wiki:
- wiki/entities/vat_tu/*.md: one page per item
- wiki/concepts/*.md: business concepts used by the demo
- wiki/sources/database_export_csv.md: source summary
- wiki/index.md and wiki/log.md: navigation and ingest log
- wiki/graph/graph_edges.csv: simple relationship graph
- wiki/search_index.json: lightweight index used by the FastAPI demo

No external Python package is required.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "DatabaseExport.csv"
RAW_DIR = BASE_DIR / "raw"
WIKI_DIR = BASE_DIR / "wiki"
CONCEPT_DIR = WIKI_DIR / "concepts"
ENTITY_DIR = WIKI_DIR / "entities" / "vat_tu"
SOURCE_DIR = WIKI_DIR / "sources"
GRAPH_DIR = WIKI_DIR / "graph"


def normalize_text(value: object) -> str:
    text = "" if value is None else str(value)
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\x91", "")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def strip_accents(value: str) -> str:
    value = unicodedata.normalize("NFD", value)
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    value = value.replace("đ", "d").replace("Đ", "D")
    return value


def slugify(value: str, fallback: str = "vat_tu") -> str:
    value = strip_accents(normalize_text(value)).lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    value = re.sub(r"_+", "_", value).strip("_")
    return value[:90] or fallback


def field(row: Dict[str, str], startswith: str) -> str:
    for key, value in row.items():
        if strip_accents(key).lower().startswith(strip_accents(startswith).lower()):
            return normalize_text(value)
    return ""


def read_rows() -> List[Dict[str, str]]:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Không thấy file dữ liệu: {DATA_FILE}")

    with DATA_FILE.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows: List[Dict[str, str]] = []
        for row in reader:
            name = field(row, "Tên hàng hóa")
            spec = field(row, "Thông số kỹ thuật")
            stt = field(row, "STT")
            if not name and spec.upper() == "SUM":
                continue
            if not name:
                continue
            clean_row = {normalize_text(k): normalize_text(v) for k, v in row.items()}
            clean_row["_stt"] = stt
            rows.append(clean_row)
    return rows


def reset_wiki() -> None:
    for path in [RAW_DIR, WIKI_DIR]:
        if path.exists():
            shutil.rmtree(path)
    for path in [RAW_DIR, CONCEPT_DIR, ENTITY_DIR, SOURCE_DIR, GRAPH_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def markdown_escape(value: str) -> str:
    return value.replace("|", "\\|")


def make_raw_page(rows: List[Dict[str, str]]) -> None:
    content = f"""# Nguồn dữ liệu thô: DatabaseExport.csv

- File nguồn: `data/DatabaseExport.csv`
- Số bản ghi hợp lệ sau làm sạch: **{len(rows)}**
- Vai trò: nguồn dữ liệu gốc cho demo LLM Wiki về vật tư định giá.

Trang này đại diện cho lớp `raw/` trong mô hình LLM Wiki. Dữ liệu gốc không nên bị sửa trực tiếp; các trang trong `wiki/` được sinh ra từ nguồn này.
"""
    write(RAW_DIR / "database_export.md", content)


def make_concept_pages() -> None:
    concepts = {
        "gia_tham_chieu": {
            "title": "Giá tham chiếu",
            "body": "Giá tham chiếu là mức giá được dùng làm căn cứ ban đầu khi chuyên viên xem xét vật tư cần định giá. Giá này không phải kết luận cuối cùng, mà cần được kiểm tra cùng thông số kỹ thuật, nguồn dữ liệu, thời điểm thẩm định và mức độ tương đồng của vật tư.",
        },
        "vat_tu_tuong_tu": {
            "title": "Vật tư tương tự",
            "body": "Vật tư tương tự là vật tư có đặc điểm gần giống về tên gọi, công năng, thông số kỹ thuật, đơn vị tính hoặc bối cảnh sử dụng. Trong demo, khái niệm này giúp giải thích vì sao hệ thống trả về các bản ghi liên quan thay vì chỉ trùng khớp tuyệt đối.",
        },
        "quy_tac_chon_gia": {
            "title": "Quy tắc chọn giá",
            "body": "Khi có nhiều dữ liệu giá, chuyên viên nên ưu tiên bản ghi có vật tư gần nhất về thông số kỹ thuật, nguồn dữ liệu rõ ràng, thời điểm thẩm định mới hơn và đơn vị tính phù hợp. Nếu dữ liệu chưa đủ mạnh, hệ thống chỉ nên đưa ra gợi ý tham khảo.",
        },
        "nguon_du_lieu": {
            "title": "Nguồn dữ liệu",
            "body": "Nguồn dữ liệu cho biết căn cứ hình thành thông tin giá, ví dụ chứng thư thẩm định, báo giá hoặc hồ sơ nội bộ. Nguồn càng rõ ràng thì khả năng giải thích kết quả định giá càng tốt.",
        },
        "second_brain": {
            "title": "Second Brain định giá",
            "body": "Second Brain là lớp tri thức giúp doanh nghiệp lưu lại dữ liệu, khái niệm, quy tắc và kinh nghiệm nghiệp vụ dưới dạng có thể truy xuất. Trong đề tài, My LLM Wiki là một triển khai minh họa cho Second Brain.",
        },
    }
    for slug, data in concepts.items():
        content = f"""---
type: concept
slug: {slug}
---

# {data['title']}

{data['body']}

## Liên kết liên quan

- [[gia_tham_chieu]]
- [[vat_tu_tuong_tu]]
- [[quy_tac_chon_gia]]
- [[nguon_du_lieu]]
- [[second_brain]]
"""
        write(CONCEPT_DIR / f"{slug}.md", content)


def row_value(row: Dict[str, str], name: str) -> str:
    return field(row, name)


def make_entity_pages(rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    index: List[Dict[str, str]] = []
    graph_edges: List[List[str]] = [["source", "target", "relation", "evidence"]]

    for i, row in enumerate(rows, start=1):
        stt = row.get("_stt") or str(i)
        name = row_value(row, "Tên hàng hóa")
        category = row_value(row, "Loại hàng hóa") or "Hàng hóa/Vật tư"
        unit = row_value(row, "Đơn vị tính")
        spec = row_value(row, "Thông số kỹ thuật")
        price = row_value(row, "Giá thẩm định")
        certificate = row_value(row, "Chứng thư thẩm định số")
        date = row_value(row, "Ngày thẩm định")
        source = row_value(row, "Nguồn dữ liệu")
        appraiser = row_value(row, "Người thẩm định")
        slug = f"{str(stt).zfill(4)}_{slugify(name)}"
        rel_path = f"wiki/entities/vat_tu/{slug}.md"

        content = f"""---
type: vat_tu
stt: "{stt}"
title: "{name}"
category: "{category}"
unit: "{unit}"
price: "{price}"
date: "{date}"
---

# {name}

## Thông tin định giá

| Trường | Giá trị |
|---|---|
| STT | {markdown_escape(stt)} |
| Loại hàng hóa | {markdown_escape(category)} |
| Tên hàng hóa | {markdown_escape(name)} |
| Đơn vị tính | {markdown_escape(unit)} |
| Giá thẩm định | {markdown_escape(price)} |
| Chứng thư thẩm định | {markdown_escape(certificate)} |
| Ngày thẩm định | {markdown_escape(date)} |
| Nguồn dữ liệu | {markdown_escape(source)} |
| Người thẩm định | {markdown_escape(appraiser)} |

## Thông số kỹ thuật

{spec or 'Chưa có thông số kỹ thuật chi tiết.'}

## Liên kết tri thức

- [[gia_tham_chieu]]: giá của vật tư này có thể dùng làm căn cứ tham khảo ban đầu.
- [[vat_tu_tuong_tu]]: dùng để so sánh với vật tư cần định giá.
- [[quy_tac_chon_gia]]: cần kiểm tra thông số, nguồn và thời điểm trước khi dùng giá.
- [[nguon_du_lieu]]: chứng thư/nguồn dữ liệu giúp tăng khả năng giải thích.
- [[second_brain]]: trang này là một đơn vị tri thức trong kho LLM Wiki.

## Ghi chú demo

Trang này được sinh tự động từ `DatabaseExport.csv`. Trong hệ thống hoàn chỉnh, AI Agent có thể đọc trang này để lấy dữ liệu tham chiếu và tạo giải thích cho chuyên viên định giá.
"""
        write(ENTITY_DIR / f"{slug}.md", content)

        item = {
            "stt": stt,
            "name": name,
            "category": category,
            "unit": unit,
            "specifications": spec,
            "price": price,
            "certificate_number": certificate,
            "appraisal_date": date,
            "source": source,
            "appraiser": appraiser,
            "slug": slug,
            "wiki_file": rel_path,
            "concepts": ["gia_tham_chieu", "vat_tu_tuong_tu", "quy_tac_chon_gia", "nguon_du_lieu", "second_brain"],
            "search_text": strip_accents(" ".join([name, category, unit, spec, price, certificate, date, source, appraiser])).lower(),
        }
        index.append(item)

        for target, relation in [
            ("concepts/gia_tham_chieu", "co_gia_tham_chieu"),
            ("concepts/vat_tu_tuong_tu", "co_the_so_sanh_tuong_tu"),
            ("concepts/quy_tac_chon_gia", "can_ap_dung_quy_tac"),
            ("concepts/nguon_du_lieu", "co_nguon_du_lieu"),
        ]:
            graph_edges.append([f"vat_tu/{slug}", target, relation, name])

    with (GRAPH_DIR / "graph_edges.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(graph_edges)

    write(WIKI_DIR / "search_index.json", json.dumps(index, ensure_ascii=False, indent=2))
    return index


def make_source_page(rows: List[Dict[str, str]]) -> None:
    content = f"""---
type: source
source_file: DatabaseExport.csv
---

# Tóm tắt nguồn: DatabaseExport.csv

Nguồn dữ liệu gồm **{len(rows)}** bản ghi vật tư hợp lệ sau khi loại dòng tổng và dòng trống.

## Các trường chính

- STT
- Loại hàng hóa
- Tên hàng hóa
- Đơn vị tính
- Thông số kỹ thuật
- Giá thẩm định
- Chứng thư thẩm định số
- Ngày thẩm định
- Nguồn dữ liệu
- Người thẩm định

## Vai trò trong LLM Wiki

Nguồn này được ingest thành các trang vật tư trong `wiki/entities/vat_tu/`. Mỗi trang vật tư được liên kết với các concept nghiệp vụ như [[gia_tham_chieu]], [[vat_tu_tuong_tu]], [[quy_tac_chon_gia]] và [[nguon_du_lieu]].
"""
    write(SOURCE_DIR / "database_export_csv.md", content)


def make_overview_and_index(items: List[Dict[str, str]]) -> None:
    sample = items[:30]
    sample_lines = "\n".join(f"- [[entities/vat_tu/{item['slug']}|{item['name']}]]" for item in sample)
    overview = f"""# LLM Wiki vật tư định giá

Đây là demo Second Brain / My LLM Wiki cho đề tài ứng dụng AI vào chuyển đổi số doanh nghiệp định giá.

## Mục tiêu

- Chuyển dữ liệu vật tư từ CSV thành các trang tri thức Markdown.
- Tách rõ nguồn dữ liệu, khái niệm nghiệp vụ, entity vật tư, index, log và graph.
- Tạo nền tảng để AI Agent tra cứu căn cứ và giải thích kết quả định giá.

## Thành phần

- `raw/`: mô tả nguồn dữ liệu gốc.
- `wiki/sources/`: tóm tắt nguồn dữ liệu đã ingest.
- `wiki/concepts/`: các khái niệm nghiệp vụ.
- `wiki/entities/vat_tu/`: trang tri thức cho từng vật tư.
- `wiki/graph/graph_edges.csv`: quan hệ giữa vật tư và concept.
- `wiki/search_index.json`: index để backend demo tìm kiếm nhanh.
"""
    write(WIKI_DIR / "overview.md", overview)

    index = f"""# Index LLM Wiki vật tư

## Trang tổng quan

- [[overview]]
- [[sources/database_export_csv]]

## Concept nghiệp vụ

- [[concepts/gia_tham_chieu|Giá tham chiếu]]
- [[concepts/vat_tu_tuong_tu|Vật tư tương tự]]
- [[concepts/quy_tac_chon_gia|Quy tắc chọn giá]]
- [[concepts/nguon_du_lieu|Nguồn dữ liệu]]
- [[concepts/second_brain|Second Brain định giá]]

## Một số vật tư mẫu

{sample_lines}

> Tổng số trang vật tư đã sinh: **{len(items)}**.
"""
    write(WIKI_DIR / "index.md", index)

    log = f"""# Log LLM Wiki

- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}: Ingest `DatabaseExport.csv`, sinh {len(items)} trang vật tư, concept, source summary, graph và search index.
"""
    write(WIKI_DIR / "log.md", log)

    stats = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "item_count": len(items),
        "concept_count": 5,
        "source": "data/DatabaseExport.csv",
    }
    write(WIKI_DIR / "stats.json", json.dumps(stats, ensure_ascii=False, indent=2))


def main() -> None:
    rows = read_rows()
    reset_wiki()
    make_raw_page(rows)
    make_concept_pages()
    make_source_page(rows)
    items = make_entity_pages(rows)
    make_overview_and_index(items)
    print(f"✅ Đã build LLM Wiki thành công: {len(items)} trang vật tư")
    print(f"📁 Wiki: {WIKI_DIR}")
    print("▶ Chạy frontend demo sau khi bật backend để tìm kiếm trong kho tri thức.")


if __name__ == "__main__":
    main()
