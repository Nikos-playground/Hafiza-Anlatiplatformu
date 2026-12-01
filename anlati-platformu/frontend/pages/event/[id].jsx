import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/router";
import CoreSentence from "../../components/CoreSentence";
import DetailPanel from "../../components/DetailPanel";
import ProgressIndicator from "../../components/ProgressIndicator";
import { yearLabel } from "../../components/ArchiveExplorer";
import SuggestionButton from "../../components/SuggestionButton";
import { getEvent, getEventReferences, getGraph } from "../../lib/api";
import { recordEvent } from "../../lib/popularity";
import { scrollToTop } from "../../lib/scroll";

const DETAIL_ID = "detail-panel";

function beginYear(event) {
  const raw = event && event.time_span && event.time_span.begin;
  const match = String(raw || "").match(/(-?\d{1,4})/);
  return match ? match[1] : "—";
}

export default function EventPage() {
  const router = useRouter();
  const { id } = router.query;
  const [event, setEvent] = useState(null);
  const [references, setReferences] = useState({});
  const [graph, setGraph] = useState({ nodes: [], edges: [] });
  const [expanded, setExpanded] = useState(false);
  const [ttsActive, setTtsActive] = useState(-1);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id) return;
    scrollToTop();
    getEvent(id)
      .then((data) => {
        setEvent(data);
        setExpanded(false);
        // Kullanıcı ilgi profili için görüntülenen kaydı kaydet.
        try {
          const raw = window.localStorage.getItem("hafiza_viewed") || "[]";
          const list = JSON.parse(raw);
          if (!list.includes(String(id))) list.unshift(String(id));
          window.localStorage.setItem("hafiza_viewed", JSON.stringify(list.slice(0, 40)));
        } catch (e) {}
        // Açık rıza varsa yalnızca kayıt kimliği ve kaba zaman gönderilir.
        recordEvent(String(id), "view");
        return getEventReferences(id);
      })
      .then(setReferences)
      .catch((err) => setError(String(err && err.message ? err.message : err)));
  }, [id]);

  useEffect(() => {
    getGraph()
      .then(setGraph)
      .catch(() => setGraph({ nodes: [], edges: [] }));
  }, []);

  if (error) {
    return (
      <main className="page-event">
        <p className="error-message">{error}</p>
      </main>
    );
  }
  if (!event) {
    return (
      <main className="page-event">
        <p className="detail-empty">Yükleniyor…</p>
      </main>
    );
  }

  const year = beginYear(event);
  const actors = Array.isArray(event.actors) ? event.actors : [];
  const nodeById = Object.fromEntries((graph.nodes || []).map((node) => [node.id, node]));
  const neighbors = new Map();
  (graph.edges || []).forEach((edge) => {
    const otherId = edge.from === id ? edge.to : edge.to === id ? edge.from : null;
    const node = otherId ? nodeById[otherId] : null;
    if (node) neighbors.set(otherId, node);
  });

  return (
    <main className="page-event">
      <Link href="/" className="back-link" onClick={scrollToTop}>
        Ana sayfaya dön
      </Link>

      <ProgressIndicator
        current={1}
        total={1}
        items={["Ana Sayfa", event.title || "Olay"]}
        homeHref="/"
        onHomeClick={scrollToTop}
      />

      <header className="event-hero rise-in">
        <span className="event-hero__year" aria-hidden="true">
          {year}
        </span>
        <span className="masthead__eyebrow">Tarihsel olay · CIDOC CRM E5</span>
        <h1>{event.title}</h1>
        <div className="event-meta">
          <span className="meta-chip meta-chip--accent">{year}</span>
          {event.place ? <span className="meta-chip">{event.place}</span> : null}
          {event.discipline ? (
            <span className="meta-chip">{event.discipline}</span>
          ) : null}
          {actors.length ? (
            <span className="meta-chip">{actors.join(" · ")}</span>
          ) : null}
        </div>
      </header>

      <CoreSentence
        text={event.core_sentence || ""}
        expanded={expanded}
        onToggle={() => {
          if (!expanded) recordEvent(String(id), "open");
          setExpanded((value) => !value);
        }}
        id={DETAIL_ID}
        active={ttsActive === 0}
      />

      {expanded ? (
        <DetailPanel
          id={DETAIL_ID}
          detailSentences={event.detail_sentences || []}
          coreSentence={event.core_sentence || ""}
          onActiveSentenceChange={setTtsActive}
          anonymized={event.anonymized === true}
          attributionText={event.attribution_text || ""}
          sourceUrl={event.source_url || ""}
          references={references}
        />
      ) : null}

      <section className="archive-section" aria-labelledby="suggest-heading">
        <div className="section-heading">
          <span className="section-label">Katkı</span>
          <h2 id="suggest-heading">Bu kayıt için öneriniz var mı?</h2>
          <p>Öneriler yayınlanmaz; onay kuyruğuna düşer ve editör/denetçi incelemesinden geçer.</p>
        </div>
        <SuggestionButton relatedRecordId={String(id)} page={`/event/${String(id)}`} />
      </section>

      {neighbors.size ? (
        <section
          className={`archive-section connection-section${expanded ? "" : " is-collapsed"}`}
          aria-labelledby="connections-heading"
        >
          <div className="section-heading">
            <span className="section-label">Bağlantı ağı</span>
            <h2 id="connections-heading">Bu kayda bağlı kayıtlar</h2>
          </div>
          <ul className="connection-list">
            {[...neighbors.values()].map((node) => (
              <li key={node.id}>
                <Link href={`/event/${encodeURIComponent(node.id)}`}>
                  <span>{yearLabel(node)}</span>
                  {node.title}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ) : null}

      <footer className="site-footer">
        <span>Hafıza · Anlati Platformu</span>
        <span>Yerel önizleme</span>
      </footer>
    </main>
  );
}
