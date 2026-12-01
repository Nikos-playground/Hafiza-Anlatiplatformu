import React from "react";

// Tasarım kuralı: metin parçaları 250-400 karakter, mobilde 200-300.
const DESKTOP_CHUNK = 350;
const MOBILE_CHUNK = 250;
const MOBILE_BREAKPOINT = 600;

export function chunkText(text, { mobile = false } = {}) {
  const size = mobile ? MOBILE_CHUNK : DESKTOP_CHUNK;
  const source = String(text || "");
  if (source.length <= size) return [source];

  const parts = [];
  let rest = source;
  while (rest.length > size) {
    let cut = rest.lastIndexOf(" ", size);
    if (cut < size / 2) cut = size;
    parts.push(rest.slice(0, cut).trim());
    rest = rest.slice(cut).trim();
  }
  if (rest) parts.push(rest);
  return parts;
}

export default function CoreSentence({
  text = "",
  expanded = false,
  onToggle = () => {},
  id = "detail-panel",
  active = false,
}) {
  const parts = chunkText(text);

  return (
    <section className="core-sentence-block" aria-label="Çekirdek cümle">
      <span className="core-sentence-block__hint">Özet</span>
      <p className="core-sentence">
        {parts.map((part, index) => (
          <React.Fragment key={index}>
            {index > 0 ? " " : ""}
            <span className={`tts-sentence${active ? " is-active" : ""}`}>{part}</span>
          </React.Fragment>
        ))}
      </p>
      <button
        type="button"
        className="detail-toggle"
        aria-expanded={expanded}
        aria-controls={id}
        onClick={onToggle}
      >
        <span>{expanded ? "Detayı Kapat" : "Devamını Oku"}</span>
        <span className="detail-toggle__chevron" aria-hidden="true" />
      </button>
    </section>
  );
}
