import React from "react";
import Link from "next/link";

// Yerel arama sonuçları. `reason` alanı eşleşmenin nedenini açıklar;
// sıralama tamamen cihazda yapılmıştır.
export default function SearchResults({
  results = [],
  onClear = () => {},
  emptyMessage = "Bu cihazdaki arşivde eşleşen kayıt bulunamadı.",
}) {
  if (!results.length) {
    return (
      <div className="search-empty" id="archive-search-results" aria-live="polite">
        <p>{emptyMessage}</p>
        <button type="button" className="search-clear" onClick={onClear}>
          Aramayı temizle
        </button>
      </div>
    );
  }
  return (
    <ol className="search-results" id="archive-search-results" aria-live="polite">
      {results.slice(0, 40).map((result) => (
        <li key={result.id} className="search-result">
          <Link href={`/event/${encodeURIComponent(result.id)}`} className="search-result__link">
            <span className="search-result__top">
              <strong className="search-result__title">{result.title}</strong>
              <span className="search-result__score">{result.score} puan</span>
            </span>
            <span className="search-result__reason">{result.reason}</span>
            <span className="search-result__meta">
              <span>{result.year || "Tarihsiz"}</span>
              <span>{result.disciplineLabel}</span>
            </span>
          </Link>
        </li>
      ))}
    </ol>
  );
}
