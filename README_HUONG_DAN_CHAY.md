## Cấu trúc

```text
llm_wiki_frontend_demo/
├── backend/
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── index.css
│       └── main.jsx
└── llm_wiki_vattu_demo/
    ├── data/DatabaseExport.csv
    ├── build_wiki.py
    ├── raw/
    ├── wiki/
    ├── search_wiki.py
    └── lint_wiki.py
```

## Bước 1: Build lại LLM Wiki

```bash
cd llm_wiki_frontend_demo
python build_wiki.py
```

Kết quả mong đợi:

```text
Đã build LLM Wiki thành công: 1877 trang vật tư
```

Script sẽ sinh:

```text
wiki/entities/vat_tu/*.md
wiki/concepts/*.md
wiki/sources/database_export_csv.md
wiki/index.md
wiki/log.md
wiki/graph/graph_edges.csv
wiki/search_index.json
```

## Bước 2: Chạy backend riêng

Mở terminal mới:

```bash
cd backend
pip install -r requirements.txt
python -m venv .venv
\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8001
```

Chạy API:

```bash
uvicorn main:app --reload --port 8001
```

Test trên trình duyệt:

```text
http://localhost:8001/wiki/status
http://localhost:8001/wiki/search?q=máy%20in
```

## Bước 3: Chạy frontend riêng

Mở terminal mới:

```bash
cd frontend
npm install
npm run dev -- --port 5174
```

Mở trình duyệt:

```text
http://localhost:5174
```

## Lưu ý

- Nếu frontend báo không kết nối được backend, kiểm tra backend đã chạy ở cổng `8001` chưa.
- Nếu `/wiki/status` có `ready=false`, chạy lại `python build_wiki.py` trong thư mục `llm_wiki_vattu_demo`.
- Demo hiện dùng keyword search có chuẩn hóa tiếng Việt, chưa phải AI Agent hoàn chỉnh. Đây là nền tảng Second Brain để sau này AI Agent gọi vào.
