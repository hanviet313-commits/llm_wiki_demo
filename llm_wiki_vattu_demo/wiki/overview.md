# LLM Wiki vật tư định giá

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
