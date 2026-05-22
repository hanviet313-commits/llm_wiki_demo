import { useEffect, useMemo, useState } from "react";
import axios from "axios";
import {
  AlertCircle,
  ArrowLeft,
  BookOpen,
  Brain,
  CalendarDays,
  Cpu,
  Database,
  Eye,
  FileCheck,
  FileText,
  GitBranch,
  Loader2,
  MousePointerClick,
  Network,
  Package,
  Search,
  Sparkles,
  Tag,
  UserRound,
  Wallet,
} from "lucide-react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8001";

function formatValue(value, fallback = "N/A") {
  if (value === null || value === undefined || value === "") return fallback;
  return value;
}

function truncate(value, max = 92) {
  if (!value) return "";
  return value.length > max ? `${value.slice(0, max)}...` : value;
}

function StatCard({ icon: Icon, label, value }) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5 shadow-xl shadow-slate-950/30">
      <div className="flex items-center gap-3">
        <div className="rounded-xl bg-blue-500/10 p-3 text-blue-300">
          <Icon size={22} />
        </div>
        <div>
          <p className="text-sm text-slate-400">{label}</p>
          <p className="text-2xl font-bold text-white">{value}</p>
        </div>
      </div>
    </div>
  );
}

function TabButton({ active, children, onClick, icon: Icon }) {
  return (
    <button
      onClick={onClick}
      className={`flex items-center gap-2 rounded-xl px-4 py-3 text-sm font-semibold transition-all ${
        active
          ? "bg-blue-500 text-white shadow-lg shadow-blue-950/40"
          : "bg-slate-900 text-slate-300 hover:bg-slate-800 hover:text-white"
      }`}
    >
      <Icon size={18} />
      {children}
    </button>
  );
}

function Info({ label, value }) {
  return (
    <div className="rounded-xl bg-slate-950/50 p-3">
      <p className="text-xs text-slate-500">{label}</p>
      <p className="mt-1 text-sm font-medium text-slate-200">
        {formatValue(value)}
      </p>
    </div>
  );
}

function ProductCard({ item, onViewGraph }) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-6 shadow-xl shadow-slate-950/30 transition hover:border-blue-500/40">
      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <div className="mb-2 flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-blue-500/10 px-3 py-1 text-xs font-semibold text-blue-300">
              {item.category || "Hàng hóa/Vật tư"}
            </span>
            <span className="rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-300">
              Score: {item.score}
            </span>
          </div>

          <h3 className="text-xl font-bold text-white">{item.name}</h3>
          <p className="mt-1 text-sm text-slate-400">
            Trang wiki: {item.wiki_file}
          </p>
        </div>

        <div className="rounded-xl bg-slate-950/70 px-4 py-3 text-right">
          <p className="text-xs text-slate-500">Giá tham chiếu</p>
          <p className="text-lg font-bold text-blue-200">
            {formatValue(item.price, "Chưa có")}
          </p>
        </div>
      </div>

      <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
        <Info label="STT" value={item.stt} />
        <Info label="Đơn vị tính" value={item.unit} />
        <Info label="Ngày thẩm định" value={item.appraisal_date} />
        <Info label="Số chứng thư" value={item.certificate_number} />
        <Info label="Nguồn dữ liệu" value={item.source} />
        <Info label="Người thẩm định" value={item.appraiser} />
      </div>

      <div className="mt-5 rounded-xl bg-slate-950/60 p-4">
        <p className="mb-2 flex items-center gap-2 text-sm font-semibold text-slate-200">
          <Cpu size={16} /> Thông số kỹ thuật
        </p>
        <p className="line-clamp-5 whitespace-pre-line text-sm leading-6 text-slate-300">
          {formatValue(item.specifications, "Chưa có thông số kỹ thuật")}
        </p>
      </div>

      <div className="mt-5 grid gap-4 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4">
          <p className="mb-2 flex items-center gap-2 text-sm font-semibold text-slate-200">
            <BookOpen size={16} /> Liên kết tri thức
          </p>

          <div className="flex flex-wrap gap-2">
            {(item.wiki_links || []).map((link) => (
              <span
                key={link}
                className="rounded-lg bg-slate-800 px-3 py-1 text-xs text-slate-300"
              >
                {link}
              </span>
            ))}
          </div>
        </div>

        <div className="rounded-xl border border-blue-500/20 bg-blue-500/5 p-4">
          <p className="mb-2 flex items-center gap-2 text-sm font-semibold text-blue-200">
            <Brain size={16} /> Giải thích demo
          </p>
          <p className="text-sm leading-6 text-slate-300">{item.explanation}</p>
        </div>
      </div>

      <div className="mt-5 flex justify-end">
        <button
          onClick={() => onViewGraph(item)}
          className="inline-flex items-center gap-2 rounded-xl bg-blue-500 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-blue-950/40 transition hover:bg-blue-400"
        >
          <Eye size={17} />
          Xem graph trực quan
        </button>
      </div>
    </div>
  );
}

const graphPositions = {
  data: [
    { x: 15, y: 22 },
    { x: 15, y: 40 },
    { x: 15, y: 58 },
    { x: 15, y: 76 },
  ],
  concept: [
    { x: 85, y: 25 },
    { x: 85, y: 43 },
    { x: 85, y: 61 },
    { x: 85, y: 79 },
  ],
  similar: [
    { x: 50, y: 14 },
    { x: 50, y: 90 },
  ],
};

function getNodeIcon(type) {
  if (type === "vat_tu") return Package;
  if (type === "concept") return BookOpen;
  if (type === "similar") return GitBranch;
  if (type === "price") return Wallet;
  if (type === "unit") return Tag;
  if (type === "date") return CalendarDays;
  if (type === "certificate") return FileCheck;
  if (type === "appraiser") return UserRound;
  if (type === "spec") return Cpu;
  if (type === "source") return Database;
  return FileText;
}

function getNodeTheme(type, selected) {
  const base = selected ? "ring-4 ring-blue-500/30 " : "";

  if (type === "vat_tu") {
    return `${base}border-blue-400/70 bg-blue-500/15 shadow-blue-950/50`;
  }

  if (type === "concept") {
    return `${base}border-purple-400/40 bg-purple-500/10 shadow-purple-950/30`;
  }

  if (type === "similar") {
    return `${base}border-emerald-400/40 bg-emerald-500/10 shadow-emerald-950/30`;
  }

  if (type === "price") {
    return `${base}border-amber-400/40 bg-amber-500/10 shadow-amber-950/30`;
  }

  return `${base}border-slate-700 bg-slate-900/90 shadow-slate-950/50`;
}

function prepareVisibleGraph(data) {
  const nodes = data.nodes || [];
  const center = nodes.find((node) => node.type === "vat_tu");

  const dataNodes = nodes.filter((node) =>
    ["price", "unit", "date", "certificate"].includes(node.type),
  );

  const conceptNodes = nodes
    .filter((node) => node.type === "concept")
    .filter((node) =>
      [
        "Giá tham chiếu",
        "Vật tư tương tự",
        "Quy tắc chọn giá",
        "Nguồn dữ liệu",
      ].includes(node.label),
    );

  const similarNodes = nodes.filter((node) => node.type === "similar");

  const selectedData = dataNodes.slice(0, 4);
  const selectedConcepts = conceptNodes.slice(0, 4);
  const selectedSimilar = similarNodes.slice(0, 2);

  const visibleNodes = [
    center,
    ...selectedData,
    ...selectedConcepts,
    ...selectedSimilar,
  ].filter(Boolean);
  const visibleIds = new Set(visibleNodes.map((node) => node.id));
  const visibleEdges = (data.edges || []).filter(
    (edge) => visibleIds.has(edge.source) && visibleIds.has(edge.target),
  );

  const counters = {
    data: 0,
    concept: 0,
    similar: 0,
  };

  const positionedNodes = visibleNodes.map((node) => {
    if (node.type === "vat_tu") {
      return { ...node, x: 50, y: 52 };
    }

    if (node.type === "concept") {
      const position =
        graphPositions.concept[counters.concept] ||
        graphPositions.concept[graphPositions.concept.length - 1];
      counters.concept += 1;
      return { ...node, ...position };
    }

    if (node.type === "similar") {
      const position =
        graphPositions.similar[counters.similar] ||
        graphPositions.similar[graphPositions.similar.length - 1];
      counters.similar += 1;
      return { ...node, ...position };
    }

    const position =
      graphPositions.data[counters.data] ||
      graphPositions.data[graphPositions.data.length - 1];
    counters.data += 1;
    return { ...node, ...position };
  });

  return {
    positionedNodes,
    visibleEdges,
  };
}

function VisualGraph({ data, selected, onSelect }) {
  if (!data?.found) {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-8 text-center text-slate-300">
        Không có dữ liệu graph phù hợp.
      </div>
    );
  }

  const { positionedNodes, visibleEdges } = prepareVisibleGraph(data);
  const byId = new Map(positionedNodes.map((node) => [node.id, node]));

  return (
    <div className="space-y-5">
      <div className="relative min-h-[760px] overflow-hidden rounded-3xl border border-slate-800 bg-[radial-gradient(circle_at_center,rgba(59,130,246,0.12),rgba(15,23,42,0.18)_35%,rgba(2,6,23,0.9)_75%)] p-4 shadow-2xl shadow-slate-950/40">
        <div className="absolute left-4 top-4 z-20 rounded-full border border-slate-700 bg-slate-950/80 px-3 py-1 text-xs text-slate-300">
          Click vào node hoặc edge để xem chi tiết bên dưới panel
        </div>

        <div className="absolute bottom-4 left-4 z-20 grid gap-2 rounded-2xl border border-slate-800 bg-slate-950/80 p-3 text-xs text-slate-300">
          <div className="flex items-center gap-2">
            <span className="h-3 w-3 rounded-full bg-blue-500" /> Vật tư trung
            tâm
          </div>
          <div className="flex items-center gap-2">
            <span className="h-3 w-3 rounded-full bg-amber-500" /> Thuộc tính dữ
            liệu
          </div>
          <div className="flex items-center gap-2">
            <span className="h-3 w-3 rounded-full bg-purple-500" /> Concept
            nghiệp vụ
          </div>
          <div className="flex items-center gap-2">
            <span className="h-3 w-3 rounded-full bg-emerald-500" /> Vật tư
            tương tự
          </div>
        </div>

        <svg
          className="absolute inset-0 h-full w-full"
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
        >
          <defs>
            <marker
              id="arrow"
              markerWidth="6"
              markerHeight="6"
              refX="5"
              refY="3"
              orient="auto"
              markerUnits="strokeWidth"
            >
              <path d="M0,0 L0,6 L6,3 z" fill="#60a5fa" opacity="0.75" />
            </marker>
          </defs>

          {visibleEdges.map((edge) => {
            const source = byId.get(edge.source);
            const target = byId.get(edge.target);

            if (!source || !target) return null;

            const isSelected =
              selected?.kind === "edge" && selected?.id === edge.id;

            return (
              <g
                key={edge.id}
                className="cursor-pointer"
                onClick={() => onSelect({ kind: "edge", ...edge })}
              >
                <line
                  x1={source.x}
                  y1={source.y}
                  x2={target.x}
                  y2={target.y}
                  stroke="transparent"
                  strokeWidth="6"
                />

                <line
                  x1={source.x}
                  y1={source.y}
                  x2={target.x}
                  y2={target.y}
                  stroke={isSelected ? "#93c5fd" : "#3b82f6"}
                  strokeWidth={isSelected ? "0.75" : "0.35"}
                  strokeDasharray={isSelected ? "0" : "1.5 1.2"}
                  markerEnd="url(#arrow)"
                  opacity={isSelected ? 0.95 : 0.55}
                />

                {isSelected && (
                  <foreignObject
                    x={(source.x + target.x) / 2 - 10}
                    y={(source.y + target.y) / 2 - 3.2}
                    width="20"
                    height="6.4"
                  >
                    <div className="rounded-full border border-blue-300 bg-blue-500 px-1.5 py-0.5 text-center text-[3px] font-semibold text-white">
                      {edge.relation_label}
                    </div>
                  </foreignObject>
                )}
              </g>
            );
          })}
        </svg>

        {positionedNodes.map((node) => {
          const isCenter = node.type === "vat_tu";
          const isSelected =
            selected?.kind === "node" && selected?.id === node.id;
          const Icon = getNodeIcon(node.type);

          return (
            <button
              key={node.id}
              onClick={() => onSelect({ kind: "node", ...node })}
              style={{ left: `${node.x}%`, top: `${node.y}%` }}
              className={`absolute z-10 w-[210px] -translate-x-1/2 -translate-y-1/2 rounded-2xl border p-3 text-left shadow-2xl transition hover:scale-[1.02] ${getNodeTheme(node.type, isSelected)}`}
            >
              <div className="mb-2 flex items-center gap-2">
                <span
                  className={`rounded-lg p-2 ${isCenter ? "bg-blue-500 text-white" : "bg-slate-800 text-blue-200"}`}
                >
                  <Icon size={15} />
                </span>

                <span className="rounded-full bg-slate-950/60 px-2 py-1 text-[10px] font-semibold text-slate-200">
                  {node.type === "vat_tu"
                    ? "Vật tư"
                    : node.type === "similar"
                      ? "Tương tự"
                      : node.type === "concept"
                        ? "Concept"
                        : "Thuộc tính"}
                </span>
              </div>

              <p
                className={`${isCenter ? "text-sm" : "text-xs"} font-bold leading-5 text-white`}
              >
                {truncate(node.label, isCenter ? 76 : 42)}
              </p>

              {node.type === "vat_tu" && (
                <p className="mt-2 text-xs text-blue-100">
                  Giá: {formatValue(node.price, "Chưa có")}
                </p>
              )}

              {node.type !== "vat_tu" && node.value && (
                <p className="mt-2 text-[11px] text-slate-300">
                  {truncate(node.value, 42)}
                </p>
              )}
            </button>
          );
        })}
      </div>

      <GraphDetailPanel selected={selected} data={data} />
    </div>
  );
}

function GraphDetailPanel({ selected, data }) {
  const fallback = data?.item ? { kind: "node", ...data.item } : null;
  const detail = selected || fallback;

  if (!detail) {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-5 text-slate-300">
        Chọn một node hoặc một quan hệ để xem chi tiết.
      </div>
    );
  }

  if (detail.kind === "edge") {
    return (
      <aside className="rounded-2xl border border-blue-500/20 bg-slate-950/70 p-5 shadow-xl shadow-slate-950/30">
        <div className="mb-4 flex items-center gap-3 text-blue-200">
          <MousePointerClick size={22} />

          <div>
            <h3 className="text-xl font-bold text-white">Chi tiết quan hệ</h3>
            <p className="text-sm text-slate-400">
              Edge được chọn trong graph LLM Wiki
            </p>
          </div>
        </div>

        <div className="grid gap-3 md:grid-cols-3">
          <Info
            label="Relation"
            value={detail.relation_label || detail.relation}
          />
          <Info label="Source" value={detail.source} />
          <Info label="Target" value={detail.target} />
        </div>

        <div className="mt-4 grid gap-4 lg:grid-cols-2">
          <div className="rounded-xl bg-slate-900 p-4">
            <p className="text-xs text-slate-500">Evidence</p>
            <p className="mt-2 text-sm leading-6 text-slate-200">
              {formatValue(detail.evidence, "Không có")}
            </p>
          </div>

          <div className="rounded-xl border border-blue-500/20 bg-blue-500/5 p-4">
            <p className="mb-2 flex items-center gap-2 text-sm font-semibold text-blue-200">
              <Sparkles size={16} /> Ý nghĩa demo
            </p>
            <p className="text-sm leading-6 text-slate-300">
              {detail.explanation}
            </p>
          </div>
        </div>
      </aside>
    );
  }

  return (
    <aside className="rounded-2xl border border-slate-800 bg-slate-950/70 p-5 shadow-xl shadow-slate-950/30">
      <div className="mb-4 flex items-center gap-3 text-blue-200">
        {(() => {
          const Icon = getNodeIcon(detail.type);
          return <Icon size={22} />;
        })()}

        <div>
          <h3 className="text-xl font-bold text-white">
            {detail.type === "vat_tu"
              ? "Trang vật tư"
              : detail.type === "similar"
                ? "Vật tư tương tự"
                : detail.type === "concept"
                  ? "Concept nghiệp vụ"
                  : "Thuộc tính dữ liệu"}
          </h3>
          <p className="text-sm text-slate-400">{detail.file || detail.id}</p>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-[0.9fr_1.1fr]">
        <div className="space-y-3">
          <div className="rounded-xl bg-slate-900 p-4">
            <p className="text-xs text-slate-500">Tên node</p>
            <p className="mt-2 text-sm font-semibold leading-6 text-slate-100">
              {detail.label}
            </p>
          </div>

          {detail.value && (
            <div className="rounded-xl border border-blue-500/20 bg-blue-500/5 p-4">
              <p className="text-xs text-blue-200">Giá trị</p>
              <p className="mt-2 text-sm leading-6 text-slate-100">
                {detail.value}
              </p>
            </div>
          )}

          {(detail.type === "vat_tu" || detail.type === "similar") && (
            <div className="grid gap-3 sm:grid-cols-2">
              <Info label="Giá tham chiếu" value={detail.price} />
              <Info label="Đơn vị tính" value={detail.unit} />
              <Info label="Ngày thẩm định" value={detail.appraisal_date} />
              <Info label="Chứng thư" value={detail.certificate_number} />
            </div>
          )}
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
          <p className="text-xs text-slate-500">Tóm tắt</p>
          <p className="mt-2 text-sm leading-6 text-slate-300">
            {formatValue(detail.summary, "Không có mô tả")}
          </p>
        </div>
      </div>
    </aside>
  );
}

function GraphPage({
  graphName,
  graphData,
  graphLoading,
  selectedGraphItem,
  setSelectedGraphItem,
  onBack,
  graphTotal,
}) {
  return (
    <section className="space-y-6">
      <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-xl shadow-slate-950/30">
        <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
          <div>
            <button
              onClick={onBack}
              className="mb-4 inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-950 px-4 py-2 text-sm font-semibold text-slate-200 transition hover:border-blue-400 hover:text-white"
            >
              <ArrowLeft size={17} />
              Quay lại kết quả tìm kiếm
            </button>

            <div className="flex items-center gap-3">
              <Network className="text-blue-300" size={28} />
              <div>
                <h2 className="text-3xl font-bold text-white">
                  Graph trực quan LLM Wiki
                </h2>
                <p className="mt-2 text-slate-400">
                  Đang hiển thị graph cho:{" "}
                  <span className="font-semibold text-blue-200">
                    {graphName || "Vật tư đã chọn"}
                  </span>
                </p>
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-950/70 px-4 py-3 text-sm text-slate-300">
            {graphLoading
              ? "Đang tải graph..."
              : `Graph từ ${graphTotal || 0} quan hệ nền`}
          </div>
        </div>
      </div>

      {graphLoading && (
        <div className="flex items-center justify-center rounded-2xl border border-slate-800 bg-slate-900 p-8 text-blue-200">
          <Loader2 className="mr-3 animate-spin" size={22} />
          Đang tải graph trực quan...
        </div>
      )}

      {!graphLoading && (
        <VisualGraph
          data={graphData}
          selected={selectedGraphItem}
          onSelect={setSelectedGraphItem}
        />
      )}
    </section>
  );
}

function App() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [concepts, setConcepts] = useState([]);
  const [graph, setGraph] = useState({ edges: [], count: 0, total: 0 });
  const [visualGraph, setVisualGraph] = useState(null);
  const [selectedGraphSource, setSelectedGraphSource] = useState("");
  const [selectedGraphItem, setSelectedGraphItem] = useState(null);
  const [selectedGraphName, setSelectedGraphName] = useState("");
  const [status, setStatus] = useState(null);
  const [activePage, setActivePage] = useState("search");
  const [loading, setLoading] = useState(false);
  const [graphLoading, setGraphLoading] = useState(false);
  const [error, setError] = useState(null);

  const exampleQueries = useMemo(
    () => ["máy in", "bàn", "camera", "tủ", "loa"],
    [],
  );

  useEffect(() => {
    axios
      .get(`${API_BASE_URL}/wiki/status`)
      .then((res) => setStatus(res.data))
      .catch(() =>
        setError(
          "Không kết nối được backend LLM Wiki. Hãy bật FastAPI ở cổng 8001.",
        ),
      );

    axios
      .get(`${API_BASE_URL}/wiki/concepts`)
      .then((res) => setConcepts(res.data))
      .catch(() => {});
    axios
      .get(`${API_BASE_URL}/wiki/graph`, { params: { limit: 80 } })
      .then((res) => setGraph(res.data))
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!query.trim()) {
      setResults([]);
      return;
    }

    const timeoutId = setTimeout(async () => {
      setLoading(true);
      setError(null);

      try {
        const response = await axios.get(`${API_BASE_URL}/wiki/search`, {
          params: { q: query, limit: 12 },
        });

        setResults(response.data);
      } catch (err) {
        console.error(err);
        setError(
          "Không thể tìm kiếm trong LLM Wiki. Hãy kiểm tra backend và chạy build_wiki.py.",
        );
      } finally {
        setLoading(false);
      }
    }, 450);

    return () => clearTimeout(timeoutId);
  }, [query]);

  useEffect(() => {
    if (!selectedGraphSource) return;

    const timeoutId = setTimeout(async () => {
      setGraphLoading(true);
      setSelectedGraphItem(null);

      try {
        const response = await axios.get(`${API_BASE_URL}/wiki/graph/visual`, {
          params: { source: selectedGraphSource },
        });

        setVisualGraph(response.data);
      } catch (err) {
        console.error(err);
        setError("Không thể tải graph trực quan. Hãy kiểm tra backend.");
      } finally {
        setGraphLoading(false);
      }
    }, 150);

    return () => clearTimeout(timeoutId);
  }, [selectedGraphSource]);

  function handleViewGraphFromProduct(item) {
    setSelectedGraphSource(item.source_id);
    setSelectedGraphName(item.name);
    setSelectedGraphItem(null);
    setActivePage("graph");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function goBackToSearch() {
    setActivePage("search");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  return (
    <main className="min-h-screen bg-slate-950 px-4 py-10 text-slate-50">
      <section className="mx-auto max-w-7xl">
        <div className="mb-10 rounded-3xl border border-slate-800 bg-gradient-to-br from-slate-900 via-slate-900 to-slate-950 p-8 shadow-2xl shadow-slate-950/50 md:p-10">
          <div className="grid gap-8 lg:grid-cols-[1.3fr_0.7fr] lg:items-center">
            <div>
              <h1 className="text-4xl font-extrabold tracking-tight text-white md:text-5xl">
                LLM Wiki cho dữ liệu vật tư định giá
              </h1>

              <p className="mt-5 max-w-3xl text-lg leading-8 text-slate-300">
                Demo này biến dữ liệu CSV thành kho tri thức có entity, concept,
                source, index, log và graph. Đây là phần Second Brain để nhóm
                hiểu vai trò của My LLM Wiki trong đề tài ứng dụng AI vào chuyển
                đổi số doanh nghiệp định giá.
              </p>
            </div>

            <div className="grid gap-4 sm:grid-cols-3 lg:grid-cols-1">
              <StatCard
                icon={Package}
                label="Trang vật tư"
                value={status?.item_count ?? "..."}
              />
              <StatCard
                icon={BookOpen}
                label="Concept"
                value={status?.concept_count ?? "..."}
              />
              <StatCard
                icon={GitBranch}
                label="Graph edges"
                value={status?.graph_edge_count ?? "..."}
              />
            </div>
          </div>
        </div>

        {activePage !== "graph" && (
          <div className="mb-6 flex flex-wrap gap-3">
            <TabButton
              active={activePage === "search"}
              onClick={() => setActivePage("search")}
              icon={Search}
            >
              Tìm trong LLM Wiki
            </TabButton>

            <TabButton
              active={activePage === "concepts"}
              onClick={() => setActivePage("concepts")}
              icon={BookOpen}
            >
              Concept nghiệp vụ
            </TabButton>
          </div>
        )}

        {error && (
          <div className="mb-6 flex items-center gap-3 rounded-2xl border border-red-500/30 bg-red-500/10 p-4 text-red-200">
            <AlertCircle size={20} />
            {error}
          </div>
        )}

        {activePage === "search" && (
          <section>
            <div className="mb-6 rounded-2xl border border-slate-800 bg-slate-900/80 p-5 shadow-xl shadow-slate-950/30">
              <div className="relative">
                <Search
                  className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500"
                  size={22}
                />

                <input
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  placeholder="Nhập tên vật tư, ví dụ: máy in, bàn, camera..."
                  className="w-full rounded-2xl border border-slate-700 bg-slate-950 px-12 py-4 text-lg text-white outline-none transition focus:border-blue-500 focus:ring-4 focus:ring-blue-500/10"
                />

                {loading && (
                  <Loader2
                    className="absolute right-4 top-1/2 -translate-y-1/2 animate-spin text-blue-300"
                    size={22}
                  />
                )}
              </div>

              <div className="mt-4 flex flex-wrap gap-2">
                <span className="text-sm text-slate-400">Từ khóa thử:</span>

                {exampleQueries.map((item) => (
                  <button
                    key={item}
                    onClick={() => setQuery(item)}
                    className="rounded-lg bg-slate-800 px-3 py-1 text-sm text-slate-300 hover:bg-blue-500 hover:text-white"
                  >
                    {item}
                  </button>
                ))}
              </div>
            </div>

            {!loading && query && results.length === 0 && !error && (
              <div className="rounded-2xl border border-slate-800 bg-slate-900 p-8 text-center text-slate-300">
                Không tìm thấy trang vật tư phù hợp trong LLM Wiki.
              </div>
            )}

            {!query && (
              <div className="rounded-2xl border border-slate-800 bg-slate-900 p-8 text-center">
                <Database className="mx-auto mb-4 text-blue-300" size={42} />

                <h2 className="text-2xl font-bold text-white">
                  Bắt đầu demo LLM Wiki
                </h2>

                <p className="mt-3 text-slate-400">
                  Nhập từ khóa để tìm trong các trang entity vật tư được sinh từ
                  DatabaseExport.csv.
                </p>
              </div>
            )}

            <div className="grid gap-5">
              {results.map((item) => (
                <ProductCard
                  key={item.wiki_file}
                  item={item}
                  onViewGraph={handleViewGraphFromProduct}
                />
              ))}
            </div>
          </section>
        )}

        {activePage === "concepts" && (
          <section className="grid gap-5 md:grid-cols-2">
            {concepts.map((concept) => (
              <div
                key={concept.slug}
                className="rounded-2xl border border-slate-800 bg-slate-900/80 p-6 shadow-xl shadow-slate-950/30"
              >
                <div className="mb-3 flex items-center gap-3 text-blue-200">
                  <FileText size={22} />
                  <h3 className="text-xl font-bold text-white">
                    {concept.title}
                  </h3>
                </div>

                <p className="text-sm text-slate-500">{concept.file}</p>
                <p className="mt-4 leading-7 text-slate-300">
                  {concept.summary}
                </p>
              </div>
            ))}
          </section>
        )}

        {activePage === "graph" && (
          <GraphPage
            graphName={selectedGraphName}
            graphData={visualGraph}
            graphLoading={graphLoading}
            selectedGraphItem={selectedGraphItem}
            setSelectedGraphItem={setSelectedGraphItem}
            onBack={goBackToSearch}
            graphTotal={graph.total || status?.graph_edge_count}
          />
        )}

        <footer className="mt-10 text-center text-sm text-slate-500">
          © 2026 AI Application. Demo riêng LLM Wiki / Second Brain, dùng cùng
          style frontend với nhóm.
        </footer>
      </section>
    </main>
  );
}

export default App;
