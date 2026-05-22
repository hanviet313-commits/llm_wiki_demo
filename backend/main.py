from __future__ import annotations

import csv
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

APP_DESCRIPTION = """
Standalone FastAPI backend for the LLM Wiki / Second Brain demo.

This backend does not use the group's PostgreSQL app. It only reads the local
`llm_wiki_vattu_demo/wiki` folder and exposes demo APIs for the React/Vite UI.
"""

BASE_DIR = Path(__file__).resolve().parent.parent
DEMO_DIR = BASE_DIR / "llm_wiki_vattu_demo"
WIKI_DIR = DEMO_DIR / "wiki"
INDEX_FILE = WIKI_DIR / "search_index.json"
CONCEPT_DIR = WIKI_DIR / "concepts"
GRAPH_FILE = WIKI_DIR / "graph" / "graph_edges.csv"

RELATION_LABELS = {
    "co_gia_tham_chieu": "Có giá tham chiếu",
    "co_the_so_sanh_tuong_tu": "Có thể so sánh tương tự",
    "can_ap_dung_quy_tac": "Cần áp dụng quy tắc",
    "co_nguon_du_lieu": "Có nguồn dữ liệu",
    "co_don_vi_tinh": "Có đơn vị tính",
    "co_ngay_tham_dinh": "Có ngày thẩm định",
    "co_chung_thu": "Có chứng thư",
    "co_nguoi_tham_dinh": "Có người thẩm định",
    "co_thong_so_ky_thuat": "Có thông số kỹ thuật",
    "gan_voi_vat_tu_tuong_tu": "Gần với vật tư tương tự",
}

CONCEPT_LABELS = {
    "concepts/gia_tham_chieu": "Giá tham chiếu",
    "concepts/vat_tu_tuong_tu": "Vật tư tương tự",
    "concepts/quy_tac_chon_gia": "Quy tắc chọn giá",
    "concepts/nguon_du_lieu": "Nguồn dữ liệu",
    "concepts/second_brain": "Second Brain",
}

STOPWORDS = {
    "bo",
    "cai",
    "chiec",
    "cum",
    "cac",
    "khac",
    "cho",
    "voi",
    "va",
    "hoac",
    "theo",
    "duoc",
    "gom",
    "bao",
    "hang",
    "san",
    "xuat",
    "model",
    "kich",
    "thuoc",
    "chieu",
    "cao",
    "rong",
    "sau",
    "cong",
    "suat",
    "tham",
    "chieu",
    "gia",
    "thiet",
    "bi",
}

app = FastAPI(
    title="LLM Wiki Second Brain Demo API",
    description=APP_DESCRIPTION,
    version="1.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def normalize(value: Any) -> str:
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


def tokenize(value: str) -> List[str]:
    normalized = strip_accents(normalize(value)).lower()
    return [tok for tok in re.split(r"[^a-z0-9]+", normalized) if len(tok) >= 2]


def important_tokens(value: str) -> set[str]:
    return {token for token in tokenize(value) if token not in STOPWORDS and len(token) >= 3}


def word_match(token: str, text: str) -> bool:
    """
    Match theo từ độc lập để giảm nhiễu tiếng Việt/số:
    - 17 không match nhầm 117
    - bàn không match nhầm bằng
    - đứng không match nhầm dựng
    """
    if not token:
        return False

    pattern = rf"(?<![a-zA-Z0-9À-ỹ]){re.escape(token)}(?![a-zA-Z0-9À-ỹ])"
    return re.search(pattern, text, flags=re.IGNORECASE) is not None


def token_has_accent(token: str) -> bool:
    token_norm = normalize(token).lower()
    return strip_accents(token_norm) != token_norm


@lru_cache(maxsize=1)
def load_index() -> List[Dict[str, Any]]:
    if not INDEX_FILE.exists():
        return []

    with INDEX_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_graph_edges() -> List[Dict[str, str]]:
    if not GRAPH_FILE.exists():
        return []

    edges: List[Dict[str, str]] = []

    with GRAPH_FILE.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            relation = row.get("relation", "")

            edges.append(
                {
                    "source": row.get("source", ""),
                    "target": row.get("target", ""),
                    "relation": relation,
                    "relation_label": RELATION_LABELS.get(relation, relation),
                    "evidence": row.get("evidence", ""),
                }
            )

    return edges


def item_source_id(item: Dict[str, Any]) -> str:
    return f"vat_tu/{item.get('slug', '')}"


def item_for_source(source: str) -> Optional[Dict[str, Any]]:
    for item in load_index():
        if item_source_id(item) == source:
            return item

    return None


def score_item(item: Dict[str, Any], query: str) -> float:
    raw_query = normalize(query).lower().strip()

    if not raw_query:
        return 0.0

    raw_tokens = raw_query.split()
    norm_tokens = tokenize(query)
    query_norm = " ".join(norm_tokens)

    name_raw = normalize(item.get("name", "")).lower()
    spec_raw = normalize(item.get("specifications", "")).lower()
    unit_raw = normalize(item.get("unit", "")).lower()
    source_raw = normalize(item.get("source", "")).lower()
    appraiser_raw = normalize(item.get("appraiser", "")).lower()

    name_norm = strip_accents(name_raw)
    spec_norm = strip_accents(spec_raw)

    full_raw_text = f"{name_raw} {spec_raw} {unit_raw} {source_raw} {appraiser_raw}"
    full_norm_text = strip_accents(full_raw_text)

    score = 0.0

    if raw_query in name_raw:
        score += 100

    if raw_query in spec_raw:
        score += 60

    if query_norm and query_norm in name_norm:
        score += 35

    if query_norm and query_norm in spec_norm:
        score += 20

    matched_tokens = 0

    for idx, raw_token in enumerate(raw_tokens):
        norm_token = norm_tokens[idx] if idx < len(norm_tokens) else strip_accents(raw_token)
        token_hit = False

        if token_has_accent(raw_token):
            token_hit = word_match(raw_token, full_raw_text)
        else:
            token_hit = word_match(norm_token, full_norm_text)

        if token_hit:
            matched_tokens += 1

            if token_has_accent(raw_token):
                if word_match(raw_token, name_raw):
                    score += 20
                elif word_match(raw_token, spec_raw):
                    score += 10
            else:
                if word_match(norm_token, name_norm):
                    score += 12
                elif word_match(norm_token, spec_norm):
                    score += 6

    if len(raw_tokens) >= 2 and matched_tokens < len(raw_tokens):
        return 0.0

    if matched_tokens == 0 and score == 0:
        return 0.0

    if matched_tokens == len(raw_tokens):
        score += 25

    if item.get("appraisal_date"):
        score += 0.2

    if item.get("price"):
        score += 0.2

    return score


def best_item_for_query(q: Optional[str]) -> Optional[Dict[str, Any]]:
    items = load_index()

    if not items:
        return None

    if not q or not q.strip():
        return items[0]

    scored: List[tuple[float, Dict[str, Any]]] = []

    for item in items:
        score = score_item(item, q)

        if score > 0:
            scored.append((score, item))

    if not scored:
        return None

    scored.sort(key=lambda row: row[0], reverse=True)

    return scored[0][1]


def concept_summary(target: str) -> str:
    slug = target.split("/")[-1]
    path = CONCEPT_DIR / f"{slug}.md"

    if not path.exists():
        return "Concept nghiệp vụ trong LLM Wiki."

    text = path.read_text(encoding="utf-8")
    body = re.sub(r"---.*?---", "", text, flags=re.DOTALL).strip()
    body = re.sub(r"^#\s+.+$", "", body, flags=re.MULTILINE).strip()

    return re.sub(r"\n+", " ", body).strip()[:360]


def short_text(value: Any, limit: int = 240) -> str:
    text = normalize(value)

    if len(text) <= limit:
        return text

    return text[:limit].rstrip() + "..."


def add_node(nodes: List[Dict[str, Any]], seen: set[str], node: Dict[str, Any]) -> None:
    node_id = node.get("id")

    if not node_id or node_id in seen:
        return

    seen.add(node_id)
    nodes.append(node)


def make_data_node(
    source_id: str,
    key: str,
    label: str,
    value: Any,
    node_type: str = "data",
    summary: str = "",
) -> Optional[Dict[str, Any]]:
    cleaned = normalize(value)

    if not cleaned or cleaned in {"...", "nan", "None", "N/A"}:
        return None

    return {
        "id": f"{source_id}::{key}",
        "label": label,
        "value": cleaned,
        "type": node_type,
        "summary": summary or cleaned,
    }


def similar_items_for_item(center: Dict[str, Any], limit: int = 4) -> List[Dict[str, Any]]:
    center_id = item_source_id(center)
    center_text = f"{center.get('name', '')} {center.get('specifications', '')}"
    center_tokens = important_tokens(center_text)

    if not center_tokens:
        return []

    scored: List[tuple[int, Dict[str, Any]]] = []

    for candidate in load_index():
        if item_source_id(candidate) == center_id:
            continue

        candidate_text = f"{candidate.get('name', '')} {candidate.get('specifications', '')}"
        candidate_tokens = important_tokens(candidate_text)
        overlap = center_tokens.intersection(candidate_tokens)

        if not overlap:
            continue

        score = len(overlap) * 10

        center_name_tokens = important_tokens(center.get("name", ""))
        candidate_name_tokens = important_tokens(candidate.get("name", ""))

        if center_name_tokens.intersection(candidate_name_tokens):
            score += 12

        if candidate.get("price"):
            score += 2

        scored.append((score, candidate))

    scored.sort(key=lambda row: row[0], reverse=True)

    return [item for _, item in scored[:limit]]


def build_dynamic_visual_graph(item: Dict[str, Any], query: str = "") -> Dict[str, Any]:
    source_id = item_source_id(item)
    source_edges = [edge for edge in load_graph_edges() if edge["source"] == source_id]

    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    seen_nodes: set[str] = set()

    center_node = {
        "id": source_id,
        "label": item.get("name", source_id),
        "type": "vat_tu",
        "file": item.get("wiki_file", ""),
        "summary": short_text(item.get("specifications", ""), 360),
        "price": item.get("price", ""),
        "unit": item.get("unit", ""),
        "appraisal_date": item.get("appraisal_date", ""),
        "certificate_number": item.get("certificate_number", ""),
        "source": item.get("source", ""),
        "appraiser": item.get("appraiser", ""),
    }

    add_node(nodes, seen_nodes, center_node)

    dynamic_data_nodes = [
        make_data_node(
            source_id,
            "price",
            f"Giá: {item.get('price', '')}",
            item.get("price", ""),
            "price",
            "Mức giá thẩm định/tham chiếu được lấy từ dữ liệu gốc.",
        ),
        make_data_node(
            source_id,
            "unit",
            f"Đơn vị: {item.get('unit', '')}",
            item.get("unit", ""),
            "unit",
            "Đơn vị tính của vật tư trong dữ liệu định giá.",
        ),
        make_data_node(
            source_id,
            "date",
            f"Ngày: {item.get('appraisal_date', '')}",
            item.get("appraisal_date", ""),
            "date",
            "Thời điểm thẩm định/ghi nhận giá, giúp đánh giá độ mới của dữ liệu.",
        ),
        make_data_node(
            source_id,
            "certificate",
            "Chứng thư",
            item.get("certificate_number", ""),
            "certificate",
            f"Số chứng thư: {item.get('certificate_number', '')}",
        ),
        make_data_node(
            source_id,
            "appraiser",
            f"Người TĐ: {item.get('appraiser', '')}",
            item.get("appraiser", ""),
            "appraiser",
            "Người thẩm định hoặc người nhập/ghi nhận dữ liệu.",
        ),
        make_data_node(
            source_id,
            "data_source",
            "Nguồn dữ liệu",
            item.get("source", ""),
            "source",
            short_text(item.get("source", ""), 300),
        ),
        make_data_node(
            source_id,
            "spec",
            "Thông số kỹ thuật",
            item.get("specifications", ""),
            "spec",
            short_text(item.get("specifications", ""), 420),
        ),
    ]

    for node in dynamic_data_nodes:
        if node:
            add_node(nodes, seen_nodes, node)

    data_edge_specs = [
        ("price", "co_gia_tham_chieu", "Giá tham chiếu của vật tư này trong dữ liệu định giá."),
        ("unit", "co_don_vi_tinh", "Đơn vị tính giúp chuyên viên so sánh đúng quy cách."),
        ("date", "co_ngay_tham_dinh", "Ngày thẩm định giúp đánh giá độ mới của giá."),
        ("certificate", "co_chung_thu", "Chứng thư là căn cứ truy vết nguồn định giá."),
        ("appraiser", "co_nguoi_tham_dinh", "Người thẩm định giúp kiểm tra trách nhiệm dữ liệu."),
        ("data_source", "co_nguon_du_lieu", "Nguồn dữ liệu giúp đánh giá độ tin cậy của giá."),
        ("spec", "co_thong_so_ky_thuat", "Thông số kỹ thuật là căn cứ chính để so sánh vật tư."),
    ]

    for key, relation, explanation in data_edge_specs:
        target_id = f"{source_id}::{key}"

        if target_id not in seen_nodes:
            continue

        edges.append(
            {
                "id": f"{source_id}--{relation}--{key}",
                "source": source_id,
                "target": target_id,
                "relation": relation,
                "relation_label": RELATION_LABELS.get(relation, relation),
                "evidence": explanation,
                "explanation": explanation,
            }
        )

    for idx, edge in enumerate(source_edges):
        target = edge["target"]

        concept_node = {
            "id": target,
            "label": CONCEPT_LABELS.get(target, target.split("/")[-1]),
            "type": "concept",
            "file": f"wiki/{target}.md" if target.startswith("concepts/") else target,
            "summary": concept_summary(target),
        }

        add_node(nodes, seen_nodes, concept_node)

        relation = edge["relation"]
        relation_label = edge.get("relation_label") or RELATION_LABELS.get(relation, relation)

        edges.append(
            {
                "id": f"concept-edge-{idx}-{relation}",
                "source": source_id,
                "target": target,
                "relation": relation,
                "relation_label": relation_label,
                "evidence": edge.get("evidence", ""),
                "explanation": (
                    f"Quan hệ '{relation_label}' cho biết trang vật tư này được liên kết với concept "
                    f"'{CONCEPT_LABELS.get(target, target)}'. AI Agent có thể dùng liên kết này để lấy "
                    "ngữ cảnh nghiệp vụ và giải thích khi hỗ trợ định giá."
                ),
            }
        )

    similar_items = similar_items_for_item(item, limit=4)

    for idx, similar in enumerate(similar_items):
        similar_id = item_source_id(similar)

        similar_node = {
            "id": similar_id,
            "label": similar.get("name", similar_id),
            "type": "similar",
            "file": similar.get("wiki_file", ""),
            "summary": short_text(similar.get("specifications", ""), 320),
            "price": similar.get("price", ""),
            "unit": similar.get("unit", ""),
            "appraisal_date": similar.get("appraisal_date", ""),
            "certificate_number": similar.get("certificate_number", ""),
        }

        add_node(nodes, seen_nodes, similar_node)

        edges.append(
            {
                "id": f"similar-edge-{idx}-{similar.get('slug', idx)}",
                "source": source_id,
                "target": similar_id,
                "relation": "gan_voi_vat_tu_tuong_tu",
                "relation_label": "Vật tư tương tự",
                "evidence": (
                    f"Cùng có một số token/thuộc tính liên quan với vật tư trung tâm. "
                    f"Giá tham khảo: {similar.get('price', 'chưa có')}."
                ),
                "explanation": (
                    "Node này là vật tư có độ gần tương đồng theo tên/thông số trong LLM Wiki. "
                    "Trong hệ thống hoàn chỉnh, AI Agent có thể dùng các vật tư tương tự để tham chiếu giá."
                ),
            }
        )

    return {
        "query": query,
        "found": True,
        "item": center_node,
        "nodes": nodes,
        "edges": edges,
        "total_edges_for_item": len(edges),
        "similar_count": len(similar_items),
    }


@app.get("/")
def root() -> Dict[str, str]:
    return {
        "message": "LLM Wiki / Second Brain demo API",
        "status_url": "/wiki/status",
        "search_url": "/wiki/search?q=máy in",
        "visual_graph_url": "/wiki/graph/visual?q=máy in",
    }


@app.get("/wiki/status")
def wiki_status() -> Dict[str, Any]:
    items = load_index()
    concept_count = len(list(CONCEPT_DIR.glob("*.md"))) if CONCEPT_DIR.exists() else 0
    graph_count = len(load_graph_edges())

    return {
        "ready": INDEX_FILE.exists() and bool(items),
        "demo_dir": str(DEMO_DIR),
        "wiki_dir": str(WIKI_DIR),
        "item_count": len(items),
        "concept_count": concept_count,
        "graph_edge_count": graph_count,
        "note": "Nếu ready=false, hãy chạy: cd llm_wiki_vattu_demo && python build_wiki.py",
    }


@app.get("/wiki/search")
def search_wiki(
    q: str = Query(..., min_length=1, description="Từ khóa tìm kiếm vật tư"),
    limit: int = Query(12, ge=1, le=50),
) -> List[Dict[str, Any]]:
    items = load_index()

    if not items:
        raise HTTPException(
            status_code=503,
            detail="Chưa có search_index.json. Hãy chạy build_wiki.py trước.",
        )

    scored = []

    for item in items:
        score = score_item(item, q)

        if score > 0:
            result = dict(item)
            result.pop("search_text", None)
            result["score"] = round(score, 2)
            result["source_id"] = item_source_id(item)
            result["explanation"] = (
                "Kết quả này được lấy từ trang entity trong LLM Wiki. "
                "Điểm phù hợp dựa trên tên vật tư, thông số kỹ thuật và các trường dữ liệu liên quan. "
                "Giá hiển thị là giá tham chiếu để chuyên viên kiểm tra, không phải kết luận định giá cuối cùng."
            )
            result["wiki_links"] = [
                "[[gia_tham_chieu]]",
                "[[vat_tu_tuong_tu]]",
                "[[quy_tac_chon_gia]]",
                "[[nguon_du_lieu]]",
                "[[second_brain]]",
            ]

            scored.append(result)

    scored.sort(key=lambda x: x["score"], reverse=True)

    return scored[:limit]


@app.get("/wiki/concepts")
def get_concepts() -> List[Dict[str, str]]:
    if not CONCEPT_DIR.exists():
        return []

    concepts: List[Dict[str, str]] = []

    for path in sorted(CONCEPT_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title_match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else path.stem

        body = re.sub(r"---.*?---", "", text, flags=re.DOTALL).strip()
        body = re.sub(r"^#\s+.+$", "", body, flags=re.MULTILINE).strip()
        summary = re.sub(r"\n+", " ", body).strip()

        concepts.append(
            {
                "slug": path.stem,
                "title": title,
                "summary": summary[:450],
                "file": f"wiki/concepts/{path.name}",
            }
        )

    return concepts


@app.get("/wiki/graph")
def get_graph(limit: int = Query(200, ge=1, le=1000)) -> Dict[str, Any]:
    edges = load_graph_edges()[:limit]

    return {
        "edges": edges,
        "count": len(edges),
        "total": len(load_graph_edges()),
    }


@app.get("/wiki/graph/visual")
def get_visual_graph(
    q: str = Query("", description="Từ khóa chọn vật tư trung tâm cho graph"),
    source: str = Query("", description="Source id dạng vat_tu/<slug> nếu muốn chọn chính xác"),
) -> Dict[str, Any]:
    if source:
        item = item_for_source(source)
    else:
        item = best_item_for_query(q)

    if item is None:
        return {
            "query": q,
            "found": False,
            "message": "Không tìm thấy vật tư phù hợp để dựng graph.",
            "nodes": [],
            "edges": [],
            "item": None,
        }

    return build_dynamic_visual_graph(item, query=q)


@app.post("/wiki/reload")
def reload_wiki() -> Dict[str, Any]:
    load_index.cache_clear()
    load_graph_edges.cache_clear()

    return wiki_status()