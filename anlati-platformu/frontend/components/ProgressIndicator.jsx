import React from "react";
import Link from "next/link";

export default function ProgressIndicator({
  current = 0,
  total = 0,
  items = [],
  homeHref = null,
  onHomeClick = null,
}) {
  const percent = total > 0 ? Math.min(100, Math.max(0, (current / total) * 100)) : 0;

  return (
    <div className="progress-indicator">
      <nav aria-label="Breadcrumb" className="breadcrumb">
        {items.map((item, index) => {
          const isHome = index === 0 && (homeHref || onHomeClick);
          let content;
          if (isHome && homeHref) {
            content = (
              <Link
                href={homeHref}
                className="breadcrumb__home"
                onClick={onHomeClick || undefined}
              >
                {item}
              </Link>
            );
          } else if (isHome) {
            content = (
              <button
                type="button"
                className="breadcrumb__home"
                onClick={onHomeClick}
              >
                {item}
              </button>
            );
          } else {
            content = (
              <span aria-current={index === items.length - 1 ? "page" : undefined}>
                {item}
              </span>
            );
          }
          return (
            <React.Fragment key={index}>
              {index > 0 ? (
                <span className="breadcrumb__sep" aria-hidden="true"> / </span>
              ) : null}
              {content}
            </React.Fragment>
          );
        })}
      </nav>
      <div
        className="progress-track"
        role="progressbar"
        aria-label="Okuma ilerlemesi"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(percent)}
      >
        <div className="progress-fill" style={{ width: `${percent}%` }} />
      </div>
    </div>
  );
}
