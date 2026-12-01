// Hafıza — mobil arşiv katmanı.
// Yalnızca küçük ekranlarda kullanılır; masaüstü bileşenleri değiştirmez.
import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { createPortal } from "react-dom";
import { getEvent } from "../lib/api";
import { recordEvent } from "../lib/popularity";
import { usePagedScroll } from "../lib/usePagedScroll";
import { DISCIPLINE_META, yearLabel } from "./ArchiveExplorer";
import TtsControls from "./TtsControls";

function toneOf(node) {
  return DISCIPLINE_META[node && node.discipline] ? node.discipline : "tarih";
}

// Sayfanın konteyner içindeki gerçek konumu. clientHeight ile çarpım, sayfa
// yükseklikleri içerikle değiştiğinde kayıyor ve hızlı kaydırmada titremeye
// yol açıyordu.
function pageTop(container, page) {
  if (!container || !page) return 0;
  return page.getBoundingClientRect().top - container.getBoundingClientRect().top + container.scrollTop;
}

/* ---------- Kapak okuyucu ----------
   Bir kapağa dokununca açılır; içeride kaydırınca diğer olaylara geçilir.
   Altta "okumak için tıklayınız" bağlantısı ve yerel sesli dinleme düğmesi vardır. */
export function CoverReader({ items = [], index = 0, onClose = () => {}, onIndexChange = () => {} }) {
  const pagesRef = useRef(null);
  usePagedScroll(pagesRef, ".cover-reader__page");
  const closeRef = useRef(null);
  const scrollFrameRef = useRef(0);
  const currentRef = useRef(index);
  const [current, setCurrent] = useState(index);
  const [details, setDetails] = useState({});
  const [activeSentence, setActiveSentence] = useState(-1);

  const total = items.length;
  const active = items[Math.min(current, Math.max(0, total - 1))];
  const activeId = active ? active.id : null;
  // Okunan cümle dizisi ekrandaki sırayla birebir aynıdır; vurgu buna göre eşleşir.
  const spokenSentences = [
    active && active.title,
    active && yearLabel(active),
    active && details[active.id] && details[active.id].core_sentence,
  ]
    .filter(Boolean)
    // Ayırıcı her zaman ". " olsun; sonu zaten noktalı cümleler charIndex
    // eşlemesini kaydırmasın.
    .map((value) => String(value).trim().replace(/[.\s]+$/, ""));
  const audioText = spokenSentences.join(". ");
  const sentenceClass = (position, sentenceIndex) =>
    `tts-sentence${
      position === current && activeSentence === sentenceIndex ? " is-active" : ""
    }`;

  useEffect(() => {
    currentRef.current = index;
    setCurrent(index);
    setActiveSentence(-1);
  }, [index]);

  useEffect(() => {
    setActiveSentence(-1);
  }, [current]);

  useEffect(() => {
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    // Okuyucu ayrı bir katmandır: alt gezinme ve sekmelerle iç içe kalmaz.
    document.body.classList.add("reader-open");
    if (closeRef.current) closeRef.current.focus();
    return () => {
      if (scrollFrameRef.current) cancelAnimationFrame(scrollFrameRef.current);
      document.body.style.overflow = previous;
      document.body.classList.remove("reader-open");
    };
  }, []);

  useEffect(() => {
    const el = pagesRef.current;
    if (!el) return;
    const page = el.children[index];
    el.scrollTop = page ? pageTop(el, page) : index * el.clientHeight;
  }, [index]);

  useEffect(() => {
    if (activeId) recordEvent(activeId, "view");
  }, [activeId]);

  useEffect(() => {
    if (!active || details[active.id]) return;
    let cancelled = false;
    getEvent(active.id)
      .then((data) => {
        if (!cancelled) setDetails((old) => ({ ...old, [active.id]: data }));
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, [active, details]);

  function goTo(nextIndex) {
    const next = Math.max(0, Math.min(total - 1, nextIndex));
    const el = pagesRef.current;
    if (el) {
      const page = el.children[next];
      el.scrollTop = page ? pageTop(el, page) : next * el.clientHeight;
    }
    currentRef.current = next;
    setCurrent(next);
    onIndexChange(next);
  }

  // Kaydırma olayı saniyede onlarca kez gelir; cümle vurgusu ve üst sayfa
  // yalnızca gerçekten sayfa değiştiğinde güncellenir.
  function handleScroll(event) {
    const el = event.currentTarget;
    if (scrollFrameRef.current) return;
    scrollFrameRef.current = requestAnimationFrame(() => {
      scrollFrameRef.current = 0;
      const pages = Array.from(el.children);
      let next = 0;
      let distance = Number.POSITIVE_INFINITY;
      pages.forEach((page, index) => {
        const current = Math.abs(pageTop(el, page) - el.scrollTop);
        if (current < distance) {
          distance = current;
          next = index;
        }
      });
      if (next !== currentRef.current && next >= 0 && next < total) {
        currentRef.current = next;
        setCurrent(next);
        onIndexChange(next);
      }
    });
  }

  useEffect(() => {
    function onKey(event) {
      if (event.key === "Escape") onClose();
      if (event.key === "ArrowDown") goTo(current + 1);
      if (event.key === "ArrowUp") goTo(current - 1);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  if (!active) return null;

  const reader = (
    <div className="cover-reader" role="dialog" aria-modal="true" aria-label="Arşiv okuyucu">
      <div className="cover-reader__bar">
        <button
          ref={closeRef}
          type="button"
          className="cover-reader__close"
          onClick={onClose}
          aria-label="Okuyucuyu kapat"
        >
          ✕ Kapat
        </button>
        <span className="cover-reader__count">
          {String(current + 1).padStart(2, "0")} / {String(total).padStart(2, "0")}
        </span>
        <span className="cover-reader__hint">İçeride kaydırarak gezin</span>
      </div>

      <div className="cover-reader__pages" ref={pagesRef} onScroll={handleScroll}>
        {items.map((node, position) => {
          const meta = DISCIPLINE_META[toneOf(node)];
          return (
            <article
              key={node.id}
              className={`cover-reader__page cover-reader__page--${meta.tone}`}
              aria-label={`${position + 1}. olay: ${node.title}`}
            >
              <span className="cover-reader__eyebrow">Hafıza · {meta.label}</span>
              <span className="cover-reader__year">
                <span className={sentenceClass(position, 1)}>{yearLabel(node)}</span>
              </span>
              <h2>
                <span className={sentenceClass(position, 0)}>{node.title}</span>
              </h2>
              <p>
                <span className={sentenceClass(position, 2)}>
                  {(details[node.id] && details[node.id].core_sentence) ||
                    "Kayıt özeti yükleniyor…"}
                </span>
              </p>
              <span className="cover-reader__page-no">
                {String(position + 1).padStart(2, "0")}
              </span>
            </article>
          );
        })}
      </div>

      <div className="cover-reader__actions">
        <Link
          className="cover-reader__read"
          href={`/event/${encodeURIComponent(active.id)}`}
        >
          Okumak için tıklayınız
        </Link>
        <TtsControls
          text={audioText}
          variant="reader"
          sentences={spokenSentences}
          onActiveSentence={setActiveSentence}
        />
      </div>
    </div>
  );

  // Okuyucu, sayfa ve alt gezinme katmanlarının içine gömülmez; body üzerine
  // ayrı bir katman olarak açılır.
  return typeof document === "undefined" ? reader : createPortal(reader, document.body);
}

/* ---------- Mobil alt gezinme ---------- */

export const MOBILE_TABS = [
  { id: "discover", label: "Keşfet", icon: "◈" },
  { id: "connections", label: "Bağlantılar", icon: "⇄" },
  { id: "index", label: "Dizin", icon: "≡" },
  { id: "feedback", label: "Geri bildirim", icon: "✎" },
  { id: "legal", label: "Hukuki", icon: "§" },
];

export function MobileBottomNav({ active = "discover", onChange = () => {} }) {
  return (
    <nav className="mobile-bottom-nav" aria-label="Mobil alt gezinme">
      {MOBILE_TABS.map((tab) => (
        <button
          key={tab.id}
          type="button"
          className={`mobile-tab-btn${active === tab.id ? " is-active" : ""}`}
          aria-current={active === tab.id ? "page" : undefined}
          onClick={() => onChange(tab.id)}
        >
          <span className="mobile-tab-btn__icon" aria-hidden="true">{tab.icon}</span>
          <span>{tab.label}</span>
        </button>
      ))}
    </nav>
  );
}
