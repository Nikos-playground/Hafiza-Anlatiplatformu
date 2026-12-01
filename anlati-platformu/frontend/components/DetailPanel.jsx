import React, { useState } from "react";
import AnonymizedBadge from "./AnonymizedBadge";
import ReferenceList, { Attribution } from "./ReferenceList";
import TtsControls from "./TtsControls";

export default function DetailPanel({
  id = "detail-panel",
  detailSentences = [],
  anonymized = false,
  attributionText = "",
  references = {},
  sourceUrl = "",
  coreSentence = "",
  onActiveSentenceChange = null,
}) {
  const [activeSentence, setActiveSentence] = useState(-1);
  const updateActive = (index) => {
    setActiveSentence(index);
    if (typeof onActiveSentenceChange === "function") onActiveSentenceChange(index);
  };
  const sentences = Array.isArray(detailSentences) ? detailSentences : [];
  // Konuşma metninde ayırıcı her zaman ". " olsun; charIndex eşlemesi kaymasın.
  const spoken = [coreSentence, ...sentences]
    .filter(Boolean)
    .map((value) => String(value).trim().replace(/[.\s]+$/, ""));
  const coreOffset = coreSentence ? 1 : 0;
  const fullText = spoken.join(". ");

  return (
    <section
      id={id}
      className="detail-panel fade-in"
      aria-label="Olay detayı"
      role="region"
    >
      <div className="detail-panel__header">
        <span className="detail-panel__label">Ayrıntılar</span>
        {anonymized ? <AnonymizedBadge /> : null}
      </div>

      {sentences.length > 0 ? (
        <div className="detail-sentences">
          {sentences.map((sentence, index) => (
            <p key={index}>
              <span
                className={`tts-sentence${
                  activeSentence === index + coreOffset ? " is-active" : ""
                }`}
              >
                {sentence}
              </span>
            </p>
          ))}
        </div>
      ) : (
        <p className="detail-empty">Detay metni bulunmuyor.</p>
      )}

      {attributionText ? <Attribution text={attributionText} /> : null}

      <div className="detail-actions">
        <TtsControls
          text={fullText}
          variant="panel"
          sentences={spoken}
          onActiveSentence={updateActive}
        />
        {sourceUrl ? (
          <a
            href={sourceUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="detail-action-btn detail-action-btn--link"
          >
            Yazının devamını okumak istiyorsanız →
          </a>
        ) : null}
      </div>

      <ReferenceList references={references} />
    </section>
  );
}
