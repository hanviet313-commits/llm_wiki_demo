

DatabaseExport.csv là nguồn dữ liệu thô.
build_wiki.py đóng vai trò ingest pipeline.
raw/ lưu mô tả nguồn gốc dữ liệu.
wiki/sources/ lưu trang tóm tắt nguồn.
wiki/concepts/ lưu khái niệm nghiệp vụ.
wiki/entities/ lưu từng vật tư thành một trang tri thức.
wiki/index.md là mục lục.
wiki/log.md là nhật ký xử lý.
wiki/graph/graph_edges.csv là dữ liệu quan hệ để vẽ graph.

LLM không chỉ trả lời tức thời, mà xây một wiki bền vững từ nguồn dữ liệu; repo cũng mô tả ingest theo hai bước là LLM đọc nguồn để phân tích, rồi sinh wiki files như source summary, entity pages, concept pages, cập nhật index.md, log.md, overview.md.




cd "D:\Nam 4\KLTN\llm_wiki_vattu_demo"
.\.venv\Scripts\activate
python search_wiki.py "bàn"