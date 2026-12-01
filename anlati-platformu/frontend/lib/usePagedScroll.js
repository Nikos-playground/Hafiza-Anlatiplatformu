import { useEffect, useRef } from "react";

// Mobildeki kapak akışı ve kapak okuyucu "sayfa sayfa" ilerler. Tarayıcının
// proximity snap davranışı tek tekerlek/touch hareketini 2-3 karta
// yayabiliyor; bu hook yerel kaydırmayı devralıp hareket başına tam bir kart
// ilerletir. Hedefler ölçülmüş offsetTop değerlerinden alınır; clientHeight
// tahmini kart aralıklarıyla kaydığında boş/beyaz kareler oluşuyordu.
export function usePagedScroll(containerRef, itemSelector) {
  const lockRef = useRef(false);
  const timerRef = useRef(0);
  const wheelAccumRef = useRef(0);
  const touchStartRef = useRef(0);
  const touchMovedRef = useRef(false);

  useEffect(() => {
    const el = containerRef.current;
    if (!el || typeof window === "undefined") return undefined;

    const isPaged = () => {
      const style = window.getComputedStyle(el);
      return (
        style.display !== "none" &&
        (style.overflowY === "auto" || style.overflowY === "scroll")
      );
    };

    const items = () => Array.from(el.querySelectorAll(itemSelector));

    const itemTop = (item) =>
      item.getBoundingClientRect().top - el.getBoundingClientRect().top + el.scrollTop;

    const nearestIndex = (cards) => {
      let best = 0;
      let distance = Number.POSITIVE_INFINITY;
      cards.forEach((card, index) => {
        const current = Math.abs(itemTop(card) - el.scrollTop);
        if (current < distance) {
          distance = current;
          best = index;
        }
      });
      return best;
    };

    const release = () => {
      if (!lockRef.current) return;
      lockRef.current = false;
      // Programlı kaydırma sırasında snap geçici olarak kapatıldı; geri kur.
      if (el.style.scrollSnapType === "none") el.style.scrollSnapType = "";
    };
    const onScrollEnd = () => release();

    const step = (direction) => {
      if (!isPaged() || lockRef.current) return;
      const cards = items();
      if (!cards.length) return;
      const current = nearestIndex(cards);
      const next = Math.max(0, Math.min(cards.length - 1, current + direction));
      if (next === current) return;

      const style = window.getComputedStyle(el);
      const pad = parseFloat(style.scrollPaddingTop || "0") || 0;
      const snap = style.scrollSnapType;
      if (snap && snap !== "none") el.style.scrollSnapType = "none";

      lockRef.current = true;
      // Anında kaydırma: smooth animasyonun ara kareleri beyazlık olarak görünüyordu.
      el.scrollTop = Math.max(0, itemTop(cards[next]) - pad);

      window.clearTimeout(timerRef.current);
      timerRef.current = window.setTimeout(release, 180);
    };

    const onWheel = (event) => {
      if (!isPaged()) return;
      event.preventDefault();
      const delta = wheelAccumRef.current + event.deltaY;
      if (Math.abs(delta) < 8) {
        wheelAccumRef.current = delta;
        return;
      }
      wheelAccumRef.current = 0;
      step(delta > 0 ? 1 : -1);
    };

    const onTouchStart = (event) => {
      if (!isPaged() || !event.touches.length) return;
      touchStartRef.current = event.touches[0].clientY;
      touchMovedRef.current = false;
      wheelAccumRef.current = 0;
    };

    const onTouchMove = (event) => {
      if (!isPaged() || !event.touches.length) return;
      const delta = touchStartRef.current - event.touches[0].clientY;
      if (Math.abs(delta) >= 8) touchMovedRef.current = true;
    };

    const onTouchEnd = (event) => {
      if (!isPaged() || !event.changedTouches.length) return;
      if (!touchMovedRef.current) return;
      const delta = touchStartRef.current - event.changedTouches[0].clientY;
      touchMovedRef.current = false;
      if (Math.abs(delta) < 12) return;
      // touch-action: pan-x sayesinde dikey kaydırmayı tarayıcı yapmıyor;
      // preventDefault gerekmediği için kart tıklaması korunur.
      step(delta > 0 ? 1 : -1);
    };

    el.addEventListener("wheel", onWheel, { passive: false });
    el.addEventListener("touchstart", onTouchStart, { passive: true });
    el.addEventListener("touchmove", onTouchMove, { passive: true });
    el.addEventListener("touchend", onTouchEnd, { passive: true });
    el.addEventListener("scrollend", onScrollEnd);

    return () => {
      el.removeEventListener("wheel", onWheel);
      el.removeEventListener("touchstart", onTouchStart);
      el.removeEventListener("touchmove", onTouchMove);
      el.removeEventListener("touchend", onTouchEnd);
      el.removeEventListener("scrollend", onScrollEnd);
      window.clearTimeout(timerRef.current);
      wheelAccumRef.current = 0;
      lockRef.current = false;
      if (el.style.scrollSnapType === "none") el.style.scrollSnapType = "";
    };
  }, [containerRef, itemSelector]);
}
