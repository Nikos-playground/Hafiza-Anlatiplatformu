import React from "react";
import Link from "next/link";

const SIMILAR_LABEL = "Benzer Olaylar";
const RELATED_LABEL = "İlgili Kavramlar";
const PENDING_LABEL = "Onay Bekliyor";

export function Attribution({ text = "" }) {
  const value = String(text || "");
  const match = value.match(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/);
  const content = match ? (
    <>
      {value.slice(0, match.index)}
      <a href={match[2]} target="_blank" rel="noopener noreferrer">
        {match[1]}
      </a>
      {value.slice(match.index + match[0].length)}
    </>
  ) : (
    value
  );

  return (
    <div className="attribution">
      <span className="detail-panel__label">Kaynak</span>
      <span className="attribution-text">{content}</span>
    </div>
  );
}

function isEventReference(item) {
  return (
    item &&
    (item.type === "E5_Event" ||
      (typeof item.id === "string" && !item.id.startsWith("concept-") && !item.id.startsWith("concept")))
  );
}

function ReferenceItem({ item, keyPrefix }) {
  const pending = item.status === "pending" || item.pending === true;
  const className = `reference-item${pending ? " reference-pending" : ""}`;
  const title = item.title || item.id || "Başlıksız referans";
  const titleNode = isEventReference(item) && item.id ? (
    <Link href={`/event/${encodeURIComponent(item.id)}`} className="reference-link">
      {title}
    </Link>
  ) : (
    title
  );

  return (
    <li className={className} key={item.id || keyPrefix}>
      {titleNode}
      {pending ? <span className="badge badge-pending">{PENDING_LABEL}</span> : null}
      {item.attribution_text ? <Attribution text={item.attribution_text} /> : null}
    </li>
  );
}

export default function ReferenceList({ references = {} }) {
  const similar = references[SIMILAR_LABEL] || references.similarEvents || [];
  const related = references[RELATED_LABEL] || references.relatedConcepts || [];

  return (
    <nav className="reference-list" aria-label="Referanslar">
      <section className="reference-group">
        <h2>{SIMILAR_LABEL}</h2>
        {similar.length ? (
          <ul>
            {similar.map((item, index) => (
              <ReferenceItem key={`${item.id || index}`} item={item} keyPrefix={`s-${index}`} />
            ))}
          </ul>
        ) : (
          <p className="reference-empty">Benzer olay bulunamadı.</p>
        )}
      </section>

      <section className="reference-group">
        <h2>{RELATED_LABEL}</h2>
        {related.length ? (
          <ul>
            {related.map((item, index) => (
              <ReferenceItem key={`${item.id || index}`} item={item} keyPrefix={`r-${index}`} />
            ))}
          </ul>
        ) : (
          <p className="reference-empty">İlgili kavram bulunamadı.</p>
        )}
      </section>
    </nav>
  );
}
