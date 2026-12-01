import React, { useEffect, useId, useMemo, useState } from "react";
import Link from "next/link";
import { DISCIPLINE_META, eventYearValue, yearLabel } from "./ArchiveExplorer";

// Kullanıcının tanımladığı disiplin sırası. "Tümü" bu listenin dışında,
// seçimi sıfırlamak için eklenir.
const ORDER = [
  "tarih",
  "antropoloji",
  "felsefe",
  "mantik",
  "edebiyat",
  "sosyoloji",
  "bilim",
  "din",
];
const RESULT_LIMIT = 48;
const LINK_LIMIT = 12;

function disciplineOf(node) {
  return DISCIPLINE_META[node.discipline] ? node.discipline : "tarih";
}

function formatYear(value) {
  return value < 0 ? `MÖ ${Math.abs(value)}` : String(value);
}

function lastViewedId() {
  if (typeof window === "undefined") return null;
  try {
    const list = JSON.parse(window.localStorage.getItem("hafiza_viewed") || "[]");
    return Array.isArray(list) && list.length ? String(list[0]) : null;
  } catch (error) {
    return null;
  }
}

/**
 * Bağlam haritası: 1000 düğümlü SVG grafik yerine, okunan kaydın
 * komşularını disiplin ve yıl aralığıyla süzülen kartlar halinde gösterir.
 * Kenar çizimi yoktur; bağlantılar seçilen kaydın listesinde görünür.
 */
export default function ContextMap({ nodes = [], edges = [], filter = "all", onFilter = () => {} }) {
  const byId = useMemo(() => Object.fromEntries(nodes.map((node) => [node.id, node])), [nodes]);
  const neighbours = useMemo(() => {
    const map = Object.fromEntries(nodes.map((node) => [node.id, new Set()]));
    edges.forEach((edge) => {
      if (!map[edge.from] || !map[edge.to]) return;
      map[edge.from].add(edge.to);
      map[edge.to].add(edge.from);
    });
    return map;
  }, [nodes, edges]);

  const minId = useId();
  const maxId = useId();
  const [viewed, setViewed] = useState(null);
  const [contextOn, setContextOn] = useState(true);
  const [discipline, setDiscipline] = useState(filter);
  const [range, setRange] = useState(null);
  const [selected, setSelected] = useState(null);
  const [limit, setLimit] = useState(RESULT_LIMIT);

  // localStorage yalnızca tarayıcıda okunur; SSR ile eşleşmesi için effect.
  useEffect(() => {
    setViewed(lastViewedId());
  }, [nodes.length]);

  useEffect(() => {
    setDiscipline(filter);
  }, [filter]);

  const contextNode = contextOn && viewed ? byId[viewed] : null;
  const contextIds = useMemo(() => {
    if (!contextNode) return null;
    return new Set([contextNode.id, ...(neighbours[contextNode.id] || [])]);
  }, [contextNode, neighbours]);

  const baseNodes = useMemo(
    () => (contextIds ? nodes.filter((node) => contextIds.has(node.id)) : nodes),
    [nodes, contextIds],
  );

  const bounds = useMemo(() => {
    const values = baseNodes
      .map((node) => eventYearValue(node.time_span))
      .filter((value) => Number.isFinite(value));
    if (!values.length) return { min: 0, max: 0 };
    return { min: Math.floor(Math.min(...values)), max: Math.ceil(Math.max(...values)) };
  }, [baseNodes]);

  // Bağlam veya veri değişince aralığı sıfırla; kullanıcı elle değiştirdiyse
  // bounds aynı kaldığı için üzerine yazılmaz.
  useEffect(() => {
    setRange((previous) =>
      previous && previous.min === bounds.min && previous.max === bounds.max
        ? previous
        : { ...bounds },
    );
  }, [bounds.min, bounds.max]);

  useEffect(() => {
    setLimit(RESULT_LIMIT);
    setSelected(null);
  }, [discipline, contextNode && contextNode.id]);

  const counts = useMemo(() => {
    const result = { all: baseNodes.length };
    ORDER.forEach((key) => {
      result[key] = baseNodes.filter((node) => disciplineOf(node) === key).length;
    });
    return result;
  }, [baseNodes]);

  const visible = useMemo(() => {
    const low = range ? range.min : bounds.min;
    const high = range ? range.max : bounds.max;
    return baseNodes
      .filter((node) => {
        const value = eventYearValue(node.time_span);
        // Tarihi belirtilmeyen kavramsal kayıtlar yıl süzgecinden etkilenmez;
        // aksi halde arşivin önemli bir bölümü haritada görünmez olurdu.
        if (Number.isFinite(value) && (value < low || value > high)) return false;
        return discipline === "all" || disciplineOf(node) === discipline;
      })
      .sort((a, b) => eventYearValue(a.time_span) - eventYearValue(b.time_span));
  }, [baseNodes, discipline, range, bounds.min, bounds.max]);

  const active = selected ? byId[selected] : null;
  const linked = useMemo(() => {
    if (!active) return [];
    return [...(neighbours[active.id] || [])]
      .map((id) => byId[id])
      .filter(Boolean)
      .sort((a, b) => eventYearValue(a.time_span) - eventYearValue(b.time_span));
  }, [active, neighbours, byId]);

  function chooseDiscipline(key) {
    setDiscipline(key);
    if (typeof onFilter === "function") onFilter(key);
  }

  function changeBound(which, value) {
    setRange((previous) => {
      const current = previous || bounds;
      const next = Number(value);
      if (which === "min") return { min: Math.min(next, current.max), max: current.max };
      return { min: current.min, max: Math.max(next, current.min) };
    });
  }

  return (
    <div className="context-map">
      <div className="context-map__top">
        <div className="context-map__context">
          <label className="context-toggle">
            <input
              type="checkbox"
              checked={contextOn}
              onChange={(event) => setContextOn(event.target.checked)}
            />
            <span>Okunan kayda göre</span>
          </label>
          <p className="context-map__note">
            {contextNode
              ? `Son okunan: ${contextNode.title} · ${(neighbours[contextNode.id] || new Set()).size} bağlantı`
              : "Henüz okunan kayıt yok; tüm arşiv gösteriliyor."}
          </p>
        </div>
        <p className="context-summary" aria-live="polite">
          <strong>{visible.length}</strong> kayıt · {formatYear(range ? range.min : bounds.min)} —{" "}
          {formatYear(range ? range.max : bounds.max)}
        </p>
      </div>

      <div className="context-chips" role="group" aria-label="Bağlantı haritası disiplin seçimi">
        <button
          type="button"
          className={`context-chip${discipline === "all" ? " is-selected" : ""}`}
          aria-pressed={discipline === "all"}
          onClick={() => chooseDiscipline("all")}
        >
          <span className="context-chip__check" aria-hidden="true">{discipline === "all" ? "✓" : ""}</span>
          Tümü <span className="context-chip__count">{counts.all}</span>
        </button>
        {ORDER.filter((key) => counts[key] > 0).map((key) => (
          <button
            key={key}
            type="button"
            className={`context-chip context-chip--${DISCIPLINE_META[key].tone}${
              discipline === key ? " is-selected" : ""
            }`}
            aria-pressed={discipline === key}
            onClick={() => chooseDiscipline(key)}
          >
            <span className="context-chip__check" aria-hidden="true">{discipline === key ? "✓" : ""}</span>
            {DISCIPLINE_META[key].label} <span className="context-chip__count">{counts[key]}</span>
          </button>
        ))}
      </div>

      <div className="context-years">
        <div className="context-year-row">
          <label htmlFor={minId}>Başlangıç</label>
          <input
            id={minId}
            type="range"
            min={bounds.min}
            max={bounds.max}
            value={range ? range.min : bounds.min}
            onChange={(event) => changeBound("min", event.target.value)}
          />
          <output>{formatYear(range ? range.min : bounds.min)}</output>
        </div>
        <div className="context-year-row">
          <label htmlFor={maxId}>Bitiş</label>
          <input
            id={maxId}
            type="range"
            min={bounds.min}
            max={bounds.max}
            value={range ? range.max : bounds.max}
            onChange={(event) => changeBound("max", event.target.value)}
          />
          <output>{formatYear(range ? range.max : bounds.max)}</output>
        </div>
      </div>

      <div className="context-grid">
        {visible.slice(0, limit).map((node) => (
          <div
            key={node.id}
            className={`context-node context-node--${DISCIPLINE_META[disciplineOf(node)].tone}${
              selected === node.id ? " is-selected" : ""
            }`}
          >
            <Link href={`/event/${encodeURIComponent(node.id)}`} className="context-node__open">
              <span className="context-node__year">{yearLabel(node)}</span>
              <span className="context-node__title">{node.title}</span>
              <span className="context-node__disc">{DISCIPLINE_META[disciplineOf(node)].label}</span>
            </Link>
            <button
              type="button"
              className="context-node__related"
              aria-pressed={selected === node.id}
              onClick={() => setSelected((previous) => (previous === node.id ? null : node.id))}
            >
              {selected === node.id ? "Bağlı kayıtları gizle" : "Bağlı kayıtlar"}
            </button>
          </div>
        ))}
        {!visible.length ? <p className="context-empty">Bu filtrelerle kayıt bulunamadı.</p> : null}
      </div>
      {visible.length > limit ? (
        <button type="button" className="context-more" onClick={() => setLimit((value) => value + RESULT_LIMIT)}>
          Daha fazla göster ({visible.length - limit} kayıt)
        </button>
      ) : null}

      <div className="context-detail" aria-live="polite">
        {active ? (
          <>
            <div className="context-detail__head">
              <span className="context-detail__year">{yearLabel(active)}</span>
              <div>
                <strong>{active.title}</strong>
                <span>
                  {DISCIPLINE_META[disciplineOf(active)].label} · {(neighbours[active.id] || new Set()).size} bağlantı
                </span>
                <Link href={`/event/${encodeURIComponent(active.id)}`} className="context-detail__link">
                  Kaydı aç →
                </Link>
              </div>
            </div>
            <p className="context-detail__label">Bağlı kayıtlar</p>
            {linked.length ? (
              <ul className="context-detail__links">
                {linked.slice(0, LINK_LIMIT).map((node) => (
                  <li key={node.id}>
                    <Link href={`/event/${encodeURIComponent(node.id)}`}>
                      <span>{yearLabel(node)}</span>
                      {node.title}
                    </Link>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="context-empty">Bu kaydın henüz bağlantısı yok.</p>
            )}
          </>
        ) : (
          <p className="context-empty">Bir kayıt seçin; bağlı kayıtlar burada listelenir.</p>
        )}
      </div>
    </div>
  );
}
