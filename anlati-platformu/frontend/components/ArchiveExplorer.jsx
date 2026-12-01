import React, { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { usePagedScroll } from "../lib/usePagedScroll";

export const DISCIPLINE_META = {
  tarih: { label: "Tarih", short: "Tarih", tone: "history" },
  antropoloji: { label: "Antropoloji", short: "Antropoloji", tone: "anthro" },
  felsefe: { label: "Felsefe", short: "Felsefe", tone: "philosophy" },
  mantik: { label: "Mantık", short: "Mantık", tone: "logic" },
  edebiyat: { label: "Edebiyat", short: "Edebiyat", tone: "literature" },
  sosyoloji: { label: "Sosyoloji", short: "Sosyoloji", tone: "society" },
  bilim: { label: "Bilim", short: "Bilim", tone: "science" },
  din: { label: "Din", short: "Din", tone: "religion" },
};

const ORDER = Object.keys(DISCIPLINE_META);

export function eventYearValue(span) {
  const raw = String((span && span.begin) || "");
  const match = raw.match(/(-?\d{1,4})/);
  if (!match) return Number.POSITIVE_INFINITY;
  const value = Number(match[1]);
  return /MÖ/i.test(raw) ? -value : value;
}

export function yearLabel(node) {
  const raw = String((node.time_span && node.time_span.begin) || "");
  if (!raw || raw === "bilinmiyor") return "Tarihsiz";
  return raw;
}

function disciplineOf(node) {
  return DISCIPLINE_META[node.discipline] ? node.discipline : "tarih";
}

/* ---------- İlgi sıralaması ----------
   Derece merkeziyeti (kaç kayıtla bağlantılı) + disiplinler arası köprü sayısı.
   Aynı çift iki yönde de referans edilmiş olsa bile tek komşu sayılır.
   Ek sinyaller: yerel okuma geçmişi, anonim popülerlik ve yakın dönem yeniliği.
   Bunların hiçbiri kullanıcı sorgusunu cihaz dışına göndermez. */
export function interestScores(nodes = [], edges = [], options = {}) {
  const { popularity = {}, viewedIds = [], topDiscipline: givenTop = null } = options;
  const byId = Object.fromEntries(nodes.map((node) => [node.id, node]));
  const neighbours = Object.fromEntries(nodes.map((node) => [node.id, new Set()]));
  edges.forEach((edge) => {
    if (!neighbours[edge.from] || !neighbours[edge.to]) return;
    neighbours[edge.from].add(edge.to);
    neighbours[edge.to].add(edge.from);
  });
  const years = nodes.map((node) => eventYearValue(node.time_span)).filter(Number.isFinite);
  const maxYear = years.length ? Math.max(...years) : null;
  const counts = {};
  (Array.isArray(viewedIds) ? viewedIds : []).forEach((id) => {
    const node = byId[id];
    if (node && node.discipline) counts[node.discipline] = (counts[node.discipline] || 0) + 1;
  });
  const topDiscipline =
    givenTop ||
    Object.entries(counts).sort((a, b) => b[1] - a[1])[0]?.[0] ||
    null;

  return Object.fromEntries(
    nodes.map((node) => {
      const list = [...neighbours[node.id]];
      const degree = list.length;
      const bridges = new Set(
        list
          .map((id) => byId[id] && byId[id].discipline)
          .filter((value) => value && value !== node.discipline),
      ).size;
      const base = degree * 2 + bridges * 3;
      const popular = Object.values(popularity[node.id] || {}).reduce((sum, value) => sum + Number(value || 0), 0);
      const popularBonus = Math.min(6, popular);
      const personal = topDiscipline && node.discipline === topDiscipline ? 8 : 0;
      const seen = viewedIds.includes(node.id) ? -3 : 0;
      const year = eventYearValue(node.time_span);
      const novel = Number.isFinite(year) && maxYear !== null && maxYear - year <= 50 ? 2 : 0;
      return [
        node.id,
        {
          score: base + popularBonus + personal + seen + novel,
          base,
          degree,
          bridges,
          popular,
          personal,
          novel,
        },
      ];
    }),
  );
}

export function rankByInterest(nodes = [], edges = [], options = {}) {
  const scores = interestScores(nodes, edges, options);
  return [...nodes].sort(
    (a, b) =>
      scores[b.id].score - scores[a.id].score ||
      scores[b.id].degree - scores[a.id].degree ||
      eventYearValue(a.time_span) - eventYearValue(b.time_span),
  );
}

function reasonFor(info) {
  const parts = [`${info.degree} bağlantı`, `${info.bridges} disiplin köprüsü`];
  if (info.personal) parts.push("ilgi alanınız");
  if (info.popular) parts.push("anonim popülerlik");
  if (info.novel) parts.push("yakın dönem");
  return parts.join(" · ");
}

/* ---------- İlginizi çekecekler ---------- */

export function InterestSection({ nodes = [], edges = [], limit = 15, popularity = {}, viewedIds = [] }) {
  const scores = useMemo(
    () => interestScores(nodes, edges, { popularity, viewedIds }),
    [nodes, edges, popularity, viewedIds],
  );
  const ranked = useMemo(
    () => rankByInterest(nodes, edges, { popularity, viewedIds }).slice(0, limit),
    [nodes, edges, popularity, viewedIds, limit],
  );

  if (!ranked.length) return null;

  return (
    <ol className="interest-grid">
      {ranked.map((node, index) => {
        const meta = DISCIPLINE_META[disciplineOf(node)];
        const info = scores[node.id];
        return (
          <li key={node.id} className="interest-item">
            <Link
              href={`/event/${encodeURIComponent(node.id)}`}
              className={`interest-card interest-card--${meta.tone}`}
            >
              <span className="interest-card__top">
                <span className="interest-card__rank">{String(index + 1).padStart(2, "0")}</span>
                <span className="interest-card__score">{info.score} puan</span>
              </span>
              <strong className="interest-card__title">{node.title}</strong>
              <span className="interest-card__reason" title="Bu kayıt neden önerildi?">
                Neden: {reasonFor(info)}
              </span>
              <span className="interest-card__foot">
                <span>{yearLabel(node)}</span>
                <span>{meta.label}</span>
              </span>
            </Link>
          </li>
        );
      })}
    </ol>
  );
}

/* ---------- Dergi kapakları + filtre ---------- */

export function CoverGrid({
  nodes = [],
  edges = [],
  filter = "all",
  onFilter = () => {},
  onCoverOpen = () => {},
  popularity = {},
  viewedIds = [],
}) {
  const PAGE_SIZE = 50;
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);
  const [isMobile, setIsMobile] = useState(false);
  const gridRef = useRef(null);
  usePagedScroll(gridRef, ".cover-card");

  useEffect(() => {
    setVisibleCount(PAGE_SIZE);
  }, [filter, nodes.length]);

  // Mobilde kapak bağlantısı yerine okuyucu açılır; masaüstü davranışı değişmez.
  useEffect(() => {
    if (typeof window === "undefined" || !window.matchMedia) return undefined;
    const query = window.matchMedia("(max-width: 600px)");
    const update = () => setIsMobile(query.matches);
    update();
    query.addEventListener("change", update);
    return () => query.removeEventListener("change", update);
  }, []);

  const counts = useMemo(() => {
    const result = { all: nodes.length };
    ORDER.forEach((key) => {
      result[key] = nodes.filter((node) => disciplineOf(node) === key).length;
    });
    return result;
  }, [nodes]);

  const visible = useMemo(
    () => (filter === "all" ? nodes : nodes.filter((node) => disciplineOf(node) === filter)),
    [filter, nodes],
  );

  const rankedOptions = useMemo(() => ({ popularity, viewedIds }), [popularity, viewedIds]);
  const scores = useMemo(
    () => interestScores(visible, edges, rankedOptions),
    [visible, edges, rankedOptions],
  );
  const sorted = useMemo(() => rankByInterest(visible, edges, rankedOptions), [visible, edges, rankedOptions]);
  const rankMap = useMemo(
    () => Object.fromEntries(sorted.map((node, index) => [node.id, index + 1])),
    [sorted],
  );

  const shown = sorted.slice(0, visibleCount);
  const hasMore = visibleCount < sorted.length;

  return (
    <>
      <div className="filter-bar" role="group" aria-label="Disiplin filtresi">
        <button
          type="button"
          className={`filter-chip${filter === "all" ? " is-selected" : ""}`}
          aria-pressed={filter === "all"}
          onClick={() => onFilter("all")}
        >
          Tümü <span>{counts.all}</span>
        </button>
        {ORDER.filter((key) => counts[key] > 0).map((key) => (
          <button
            key={key}
            type="button"
            className={`filter-chip filter-chip--${DISCIPLINE_META[key].tone}${
              filter === key ? " is-selected" : ""
            }`}
            aria-pressed={filter === key}
            onClick={() => onFilter(key)}
          >
            {DISCIPLINE_META[key].label} <span>{counts[key]}</span>
          </button>
        ))}
      </div>

      <p className="reels-hint" aria-hidden="true">
        Aşağı kaydırarak kapakları çevir <span>↓</span>
      </p>
      <p className="reader-hint" aria-hidden="true">
        Bir kapağa dokunup içinde gezin; alttan okuyun veya sesli dinleyin.
      </p>

      <div className="cover-grid" ref={gridRef}>
        {shown.map((node, cardIndex) => {
          const meta = DISCIPLINE_META[disciplineOf(node)];
          const rank = rankMap[node.id];
          return (
            <Link
              key={node.id}
              href={`/event/${encodeURIComponent(node.id)}`}
              className={`cover-card cover-card--${meta.tone} rise-in`}
              onClick={(event) => {
                if (!isMobile) return;
                event.preventDefault();
                onCoverOpen(cardIndex, shown);
              }}
            >
              <span className="cover-card__kicker">Hafıza · {meta.label}</span>
              <span className="cover-card__index" aria-hidden="true">
                {String(rank).padStart(2, "0")} / {String(shown.length).padStart(2, "0")}
              </span>
              {rank <= 5 ? (
                <span className="cover-card__interest" aria-hidden="true">
                  ★ {scores[node.id].score}
                </span>
              ) : null}
              <span className="cover-card__year" aria-hidden="true">
                {yearLabel(node)}
              </span>
              <span className="cover-card__rule" aria-hidden="true" />
              <span className="cover-card__title">{node.title}</span>
              <span className="cover-card__foot">
                <span>{yearLabel(node)}</span>
                <span>Onaylı kayıt ↗</span>
              </span>
            </Link>
          );
        })}
      </div>

      {hasMore ? (
        <div className="load-more-wrap">
          <button
            type="button"
            className="load-more-btn"
            onClick={() => setVisibleCount((value) => value + PAGE_SIZE)}
          >
            Daha fazla kapak göster ({Math.min(PAGE_SIZE, sorted.length - visibleCount)} kaldı)
          </button>
          <span className="load-more-info">
            {shown.length} / {sorted.length} kapak
          </span>
        </div>
      ) : null}
    </>
  );
}
