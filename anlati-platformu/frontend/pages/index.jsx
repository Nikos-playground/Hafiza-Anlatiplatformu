import React, { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { getGraph } from "../lib/api";
import { scrollToTop } from "../lib/scroll";
import ProgressIndicator from "../components/ProgressIndicator";
import AnonymizedBadge from "../components/AnonymizedBadge";
import FeedbackForm from "../components/FeedbackForm";
import SuggestionButton from "../components/SuggestionButton";
import CopyrightComplaintForm from "../components/CopyrightComplaintForm";
import {
  CoverGrid,
  InterestSection,
  DISCIPLINE_META,
  eventYearValue,
  yearLabel,
} from "../components/ArchiveExplorer";
import ContextMap from "../components/ContextMap";
import SearchResults from "../components/SearchResults";
import { CoverReader, MobileBottomNav } from "../components/MobileArchive";
import { buildLocalIndex, searchLocal, tokenize } from "../lib/localSearch";
import { getPopularity, isOptedIn, setOptIn as setPopularityOptIn } from "../lib/popularity";

export default function HomePage() {
  const [graph, setGraph] = useState({ nodes: [], edges: [] });
  const [filter, setFilter] = useState("all");
  const [error, setError] = useState("");
  const [indexVisible, setIndexVisible] = useState(50);
  const [showFeedback, setShowFeedback] = useState(false);
  const [showLegal, setShowLegal] = useState(false);
  const [mobileTab, setMobileTab] = useState("discover");
  const [reader, setReader] = useState(null);
  const [query, setQuery] = useState("");
  const [popularity, setPopularity] = useState({});
  const [viewedIds, setViewedIds] = useState([]);
  const [consent, setConsentState] = useState(false);

  const goHome = useCallback(() => {
    setMobileTab("discover");
    setReader(null);
    scrollToTop();
  }, []);

  const changeMobileTab = useCallback((tab) => {
    setMobileTab(tab);
    if (tab === "discover") scrollToTop();
  }, []);

  useEffect(() => {
    getGraph()
      .then((data) => setGraph({ nodes: data.nodes || [], edges: data.edges || [] }))
      .catch((err) => setError(String(err && err.message ? err.message : err)));
  }, []);

  useEffect(() => {
    if (!consent) {
      setPopularity({});
      return undefined;
    }
    let active = true;
    getPopularity()
      .then((data) => {
        if (active) setPopularity(data.counts || {});
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [consent]);

  useEffect(() => {
    if (typeof window === "undefined") return;
    try {
      const list = JSON.parse(window.localStorage.getItem("hafiza_viewed") || "[]");
      setViewedIds(Array.isArray(list) ? list : []);
    } catch (e) {
      setViewedIds([]);
    }
    setConsentState(isOptedIn());
  }, []);

  const nodes = graph.nodes || [];
  const edges = graph.edges || [];
  const localIndex = useMemo(() => buildLocalIndex(nodes), [nodes]);
  // Yalnızca stopword/noktalama yazıldığında arşiv boşalmasın: gerçek bir
  // arama sözcüğü yoksa tüm kayıtlar görünür kalır ve açıklama gösterilir.
  const queryTokens = useMemo(() => tokenize(query), [query]);
  const hasQuery = queryTokens.length > 0;
  const hasStopwordOnly = query.trim().length > 0 && !hasQuery;
  const searchResults = useMemo(
    () => (hasQuery ? searchLocal(localIndex, query) : []),
    [hasQuery, localIndex, query],
  );
  const baseNodes = hasQuery ? searchResults.map((result) => result.node) : nodes;
  const rankOptions = useMemo(() => ({ popularity, viewedIds }), [popularity, viewedIds]);

  useEffect(() => {
    setIndexVisible(50);
  }, [baseNodes.length]);

  const sorted = useMemo(
    () => [...baseNodes].sort((a, b) => eventYearValue(a.time_span) - eventYearValue(b.time_span)),
    [baseNodes],
  );
  const disciplines = useMemo(
    () => new Set(nodes.map((node) => Object.keys(DISCIPLINE_META).includes(node.discipline) ? node.discipline : "tarih")).size,
    [nodes],
  );
  const span = sorted.length
    ? `${yearLabel(sorted[0])} — ${yearLabel(sorted[sorted.length - 1])}`
    : "—";

  return (
    <main className={`page-home mobile-tab-${mobileTab}`}>
      <header className="masthead">
        <span className="masthead__eyebrow">Kolektif hafıza · koyu arşiv</span>
        <h1>Hafıza</h1>
        <p>
          Onaylanmış kayıtlar arasındaki bağlantıları keşfedin. Disiplin ve yıl aralığı seçin,
          önce özü okuyun; isterseniz detaya inin.
        </p>
        <div className="masthead__stats">
          <span><strong>{nodes.length}</strong> kayıt</span>
          <span><strong>{disciplines}</strong> disiplin</span>
          <span><strong>{edges.length}</strong> bağlantı</span>
          <span><strong>{span}</strong></span>
        </div>
      </header>

      <ProgressIndicator
        current={nodes.length}
        total={nodes.length}
        items={["Ana Sayfa", "Keşfet"]}
        onHomeClick={goHome}
      />

      {error ? <p className="error-message">{error}</p> : null}

      <section className="archive-section search-section" role="search" aria-labelledby="search-heading">
        <div className="section-heading">
          <span className="section-label">00 / Arama</span>
          <h2 id="search-heading">Cihaz içi arama</h2>
          <p id="search-privacy">
            Yazdığınız sorgu yalnızca bu cihazda işlenir; sunucuya, üçüncü taraf arama
            servisine veya LLM’e gönderilmez. Türkçe kök ve eş anlamlı eşleşmeleri de cihazda
            hesaplanır.
          </p>
        </div>
        <div className="search-controls">
          <label className="sr-only" htmlFor="archive-search">Arşivde ara</label>
          <input
            id="archive-search"
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Örn. muharebe, paradoks, 1789"
            aria-describedby="search-privacy"
            aria-controls="archive-search-results"
            autoComplete="off"
            enterKeyHint="search"
          />
          <button
            type="button"
            className="search-clear"
            onClick={() => setQuery("")}
            disabled={!query}
          >
            Temizle
          </button>
        </div>
        {hasQuery ? (
          <>
            <p className="search-summary" aria-live="polite">
              {searchResults.length} eşleşen kayıt · ilk {Math.min(40, searchResults.length)} gösteriliyor · sonuçlar cihazda sıralandı
            </p>
            <SearchResults results={searchResults} onClear={() => setQuery("")} />
          </>
        ) : hasStopwordOnly ? (
          <SearchResults
            results={[]}
            onClear={() => setQuery("")}
            emptyMessage="Aramaya değer bir sözcük bulunamadı; tüm kayıtlar gösteriliyor."
          />
        ) : null}
      </section>

      <section className="archive-section" aria-labelledby="network-heading">
        <div className="section-heading">
          <span className="section-label">01 / İlişkiler</span>
          <h2 id="network-heading">Bağlantı haritası</h2>
          <p>
            Disiplin ve yıl aralığı seçin; son okunan kaydın bağlamında kalan kayıtlar listelenir.
            Karta dokununca makale açılır; “Bağlı kayıtlar” düğmesi komşuları altta gösterir.
          </p>
        </div>
        <ContextMap nodes={baseNodes} edges={edges} filter={filter} onFilter={setFilter} />
      </section>

      <section className="archive-section mobile-panel mobile-only network-panel" aria-labelledby="mobile-network-heading">
        <button type="button" className="panel-back" onClick={goHome}>
          ← Keşfe dön
        </button>
        <div className="section-heading">
          <span className="section-label">01 / İlişkiler</span>
          <h2 id="mobile-network-heading">Bağlantı haritası</h2>
          <p>Disiplin seçin, yıl aralığını ayarlayın, son okunan kaydın bağlamını izleyin.</p>
        </div>
        <ContextMap nodes={baseNodes} edges={edges} filter={filter} onFilter={setFilter} />
      </section>

      <section className="archive-section" aria-labelledby="interest-heading">
        <div className="section-heading">
          <span className="section-label">02 / Keşif</span>
          <h2 id="interest-heading">İlginizi Çekecekler</h2>
          <p>
            En çok bağlantı kuran ve disiplinler arası köprü olan kayıtlar öne çıkar. Puan,
            bağlantı sayısı ile farklı disiplinlerden komşuları birlikte değerlendirir.
          </p>
        </div>
        <InterestSection
          nodes={nodes}
          edges={edges}
          popularity={popularity}
          viewedIds={viewedIds}
        />
      </section>

      <section className="archive-section" aria-labelledby="covers-heading">
        <div className="section-heading">
          <span className="section-label">03 / Kapaklar</span>
          <h2 id="covers-heading">Arşiv kapakları</h2>
          <p>
            Dergi kapakları gibi düzenlenmiş kayıtlar; ilgi sırasına göre dizilir, disipline göre
            süzülür. Mobilde aşağı kaydırarak akış halinde gezilebilir.
          </p>
        </div>
        <CoverGrid
          nodes={baseNodes}
          edges={edges}
          filter={filter}
          onFilter={setFilter}
          onCoverOpen={(index, items) => setReader({ index, items })}
          popularity={popularity}
          viewedIds={viewedIds}
        />
      </section>

      <section className="archive-section mobile-panel index-panel" aria-labelledby="index-heading">
        <button type="button" className="panel-back" onClick={goHome}>
          ← Keşfe dön
        </button>
        <div className="section-heading">
          <span className="section-label">04 / Dizin</span>
          <h2 id="index-heading">Kayıt dizini</h2>
        </div>
        <p className="section-label">{sorted.length} kayıt · Yıla göre sıralı</p>
        <ol className="event-list rise-in">
          {sorted.slice(0, indexVisible).map((event) => (
            <li key={event.id} className="event-list-item">
              <span className="event-year">{yearLabel(event)}</span>
              {event.anonymized ? <AnonymizedBadge /> : null}
              <Link href={`/event/${encodeURIComponent(event.id)}`}>{event.title}</Link>
            </li>
          ))}
        </ol>
        {indexVisible < sorted.length ? (
          <div className="load-more-wrap">
            <button
              type="button"
              className="load-more-btn"
              onClick={() => setIndexVisible((value) => value + 50)}
            >
              Daha fazla kayıt göster ({Math.min(50, sorted.length - indexVisible)} kaldı)
            </button>
            <span className="load-more-info">
              {Math.min(indexVisible, sorted.length)} / {sorted.length} kayıt
            </span>
          </div>
        ) : null}
      </section>

      <section className="archive-section mobile-panel feedback-panel" aria-labelledby="feedback-heading">
        <button type="button" className="panel-back" onClick={goHome}>
          ← Keşfe dön
        </button>
        <div className="section-heading">
          <span className="section-label">05 / Geri bildirim</span>
          <h2 id="feedback-heading">Deneyiminizi paylaşın</h2>
          <p>
            Anlaşılırlık ve kademeli erişim deneyiminizi 1–5 arası değerlendirin. Geri bildiriminiz
            anonim kaydedilir; IP veya kimlik bilgisi toplanmaz.
          </p>
        </div>
        <div className="collapsible-actions">
          <button
            type="button"
            className="collapsible-toggle"
            aria-expanded={showFeedback}
            onClick={() => setShowFeedback((value) => !value)}
          >
            {showFeedback ? "Geri bildirim formunu kapat" : "Geri bildirim formunu aç"}
          </button>
          <SuggestionButton page="/" />
        </div>
        {showFeedback ? <FeedbackForm page="/" /> : null}
      </section>

      <section className="archive-section mobile-panel legal-panel" aria-labelledby="legal-heading">
        <button type="button" className="panel-back" onClick={goHome}>
          ← Keşfe dön
        </button>
        <div className="section-heading">
          <span className="section-label">06 / Hukuki</span>
          <h2 id="legal-heading">Telif şikayeti</h2>
          <p>Şikayetler inceleme kuyruğuna alınır; bu form hukuki karar vermez. Taslak metinler uzman onayı gerektirir.</p>
        </div>
        <div className="privacy-toggle">
          <label htmlFor="popularity-opt-in">
            <input
              id="popularity-opt-in"
              type="checkbox"
              checked={consent}
              onChange={(event) => {
                const value = event.target.checked;
                setConsentState(value);
                setPopularityOptIn(value);
              }}
            />
            Anonim popülerlik ölçümünü aç (opt-in)
          </label>
          <p>
            Varsayılan olarak kapalıdır; siz açmadan hiçbir GET/POST isteği yapılmaz. Açtığınızda
            yalnızca kayıt kimliği, olay türü, rastgele kurulum kimliği ve saat hassasiyetinde
            zaman dilimi gönderilir. Arama metni, IP, kimlik, cihaz adı ve konum gönderilmez;
            rızanızı geri çektiğinizde akış yeniden durur.
          </p>
        </div>
        <button
          type="button"
          className="collapsible-toggle"
          aria-expanded={showLegal}
          onClick={() => setShowLegal((value) => !value)}
        >
          {showLegal ? "Şikayet formunu kapat" : "Şikayet formunu aç"}
        </button>
        {showLegal ? <CopyrightComplaintForm target="/" /> : null}
      </section>

      <MobileBottomNav active={mobileTab} onChange={changeMobileTab} />

      {reader ? (
        <CoverReader
          items={reader.items}
          index={reader.index}
          onClose={() => setReader(null)}
          onIndexChange={(index) => setReader((old) => (old ? { ...old, index } : old))}
        />
      ) : null}

      <footer className="site-footer">
        <span>Hafıza · Anlati Platformu</span>
        <span>Yerel önizleme · yayın onayı yok</span>
      </footer>
    </main>
  );
}
