// Sesli dinleme denetimleri: oynat / duraklat / devam / durdur, hız ayarı
// ve mobilde tek seferlik paket indirme bildirimi. Chatterbox yereldir;
// uzun makalelerde modelin konum gömme sınırı aşıldığı için doğrudan
// Web Speech API kullanılır (kelime sınırı olayı cümle vurgusunu da besler).
// Hız ayarı oynatmaya uygulanır; WAV ve Perth watermark değiştirilmez.
import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  getTtsStatus,
  prepareTtsPackage,
  synthesizeSpeech,
} from "../lib/tts";

const RATES = [
  { value: 0.75, label: "0,75×" },
  { value: 1, label: "1×" },
];

// Chatterbox'un öğrenilen konum gömme tablosu sınırlıdır; yaklaşık 2 bin
// karakterin üzerinde model "index out of range" hatası veriyor. Makale
// panelleri 50 cümle taşıdığından bu eşikten sonra tarayıcı sesine geçilir.
const LOCAL_TTS_MAX_CHARS = 800;

// Okuma cümle cümle kurulur; yalnızca çok uzun cümleler kelime sınırından
// bölünür. Parça sayısını az tutmak önemli: iOS/WebKit kuyruklar arasında
// kısa sessizlikler üretebiliyor. Vurgu için onboundary gerekmez; parçanın
// cümle numarası bellidir.
const BROWSER_CHUNK_CHARS = 240;

// Mobil tarayıcılarda periyodik pause/resume sesi kesip yeniden başlatıyor;
// bu yüzden nabız yok. Donma sayacı yalnızca 30 saniyelik gerçek ilerleme
// yokluğunda devreye girer. Eşik testlerde window.__ttsTiming ile kısaltılır.
function timing(name, fallback) {
  if (typeof window !== "undefined" && window.__ttsTiming && window.__ttsTiming[name]) {
    return window.__ttsTiming[name];
  }
  return fallback;
}

function splitSentence(value, maxChars = BROWSER_CHUNK_CHARS) {
  const text = String(value || "").trim();
  if (!text) return [];
  if (text.length <= maxChars) return [text];
  const parts = [];
  let rest = text;
  while (rest.length > maxChars) {
    let cut = rest.lastIndexOf(" ", maxChars);
    if (cut <= 0) cut = maxChars;
    parts.push(rest.slice(0, cut).trim());
    rest = rest.slice(cut).trim();
  }
  if (rest) parts.push(rest);
  return parts.filter(Boolean);
}

function buildSpeechQueue(value, sentences) {
  const list = (Array.isArray(sentences) ? sentences : [])
    .filter(Boolean)
    .map((item) => String(item).trim().replace(/\s+/g, " "))
    .filter(Boolean);

  const source = list.length
    ? list
    : String(value || "")
        .split(/(?<=[.!?])\s+/)
        .map((item) => item.trim())
        .filter(Boolean);

  const queue = [];
  source.forEach((sentence, index) => {
    const spoken = /[.!?]$/.test(sentence) ? sentence : `${sentence}.`;
    splitSentence(spoken).forEach((part) => {
      queue.push({ text: part, sentenceIndex: index });
    });
  });
  return queue;
}

function indexFromTime(list, ratio) {
  if (!list.length) return -1;
  const weights = list.map((value) => Math.max(8, value.length));
  const total = weights.reduce((sum, weight) => sum + weight, 0);
  let cursor = 0;
  for (let index = 0; index < weights.length; index += 1) {
    cursor += weights[index];
    if (ratio * total <= cursor) return index;
  }
  return weights.length - 1;
}

export default function TtsControls({
  text = "",
  variant = "reader",
  sentences = [],
  onActiveSentence = null,
}) {
  const [state, setState] = useState("idle"); // idle | loading | playing | paused | error
  const [rate, setRate] = useState(1);
  const [message, setMessage] = useState("");
  const [packageInfo, setPackageInfo] = useState(null);

  const textRef = useRef(text);
  const rateRef = useRef(1);
  const audioRef = useRef(null);
  const urlRef = useRef(null);
  const utteranceRef = useRef(null);
  const pulseRef = useRef(0);
  const stallRef = useRef(0);
  const resumeTimerRef = useRef(0);
  const queueRef = useRef([]);
  const indexRef = useRef(0);
  const lastProgressRef = useRef(0);
  const userPausedRef = useRef(false);
  const engineRef = useRef(null); // chatterbox | browser
  const tokenRef = useRef(0);
  const sentenceRef = useRef([]);
  const onActiveRef = useRef(onActiveSentence);

  const reportActive = useCallback((index) => {
    const callback = onActiveRef.current;
    if (typeof callback === "function") callback(index);
  }, []);

  useEffect(() => {
    onActiveRef.current = onActiveSentence;
  }, [onActiveSentence]);

  useEffect(() => {
    textRef.current = text;
    // Kapak okuyucuda özet metin biraz sonra yüklenir; oynatma sürerken
    // metin değişimi vurguyu sıfırlamamalı.
    if (state === "idle") reportActive(-1);
  }, [text, reportActive, state]);

  useEffect(() => {
    sentenceRef.current = (Array.isArray(sentences) ? sentences : [])
      .filter(Boolean)
      .map(String);
  }, [sentences]);

  useEffect(() => {
    let alive = true;
    getTtsStatus()
      .then((info) => {
        if (alive) setPackageInfo(info);
      })
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, []);

  const releaseAudio = useCallback(() => {
    const audio = audioRef.current;
    if (audio) {
      audio.pause();
      audio.onended = null;
      audio.onerror = null;
      audio.ontimeupdate = null;
      audioRef.current = null;
    }
    if (urlRef.current) {
      URL.revokeObjectURL(urlRef.current);
      urlRef.current = null;
    }
  }, []);

  const clearBrowserTimers = useCallback(() => {
    window.clearInterval(pulseRef.current);
    pulseRef.current = 0;
    window.clearInterval(stallRef.current);
    stallRef.current = 0;
    window.clearTimeout(resumeTimerRef.current);
    resumeTimerRef.current = 0;
  }, []);

  const finishBrowser = useCallback(() => {
    clearBrowserTimers();
    utteranceRef.current = null;
    engineRef.current = null;
    reportActive(-1);
    setState("idle");
    setMessage("");
  }, [clearBrowserTimers, reportActive]);

  const stop = useCallback(() => {
    tokenRef.current += 1;
    userPausedRef.current = false;
    clearBrowserTimers();
    releaseAudio();
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    utteranceRef.current = null;
    engineRef.current = null;
    setState("idle");
    setMessage("");
    reportActive(-1);
  }, [clearBrowserTimers, releaseAudio, reportActive]);

  // Parçalar tarayıcının kendi kuyruğuna verilir. Tarayıcı sırayı ve
  // onend olaylarını yönetir; böylece zamanlayıcıya dayalı elle ilerletme
  // yüzünden atlama olmaz. Vurgu her parçanın onstart olayında işaretlenir.
  const enqueueFrom = useCallback(
    function enqueue(token, queue, from, playbackRate) {
      if (token !== tokenRef.current) return;
      if (from >= queue.length) {
        finishBrowser();
        return;
      }
      queueRef.current = queue;
      indexRef.current = from;
      lastProgressRef.current = Date.now();
      const synth = window.speechSynthesis;

      for (let i = from; i < queue.length; i += 1) {
        const item = queue[i];
        const utterance = new SpeechSynthesisUtterance(item.text);
        utterance.lang = "tr-TR";
        utterance.rate = Number((0.95 * playbackRate).toFixed(2));
        utterance.onstart = () => {
          if (token !== tokenRef.current) return;
          indexRef.current = i;
          lastProgressRef.current = Date.now();
          reportActive(item.sentenceIndex);
        };
        utterance.onend = () => {
          if (token !== tokenRef.current) return;
          lastProgressRef.current = Date.now();
          if (i === queue.length - 1) finishBrowser();
        };
        utterance.onerror = (event) => {
          if (token !== tokenRef.current) return;
          const error = event && event.error ? String(event.error) : "";
          if (error === "interrupted" || error === "canceled") return;
          // Gerçek bir hata varsa kalan cümleleri kuyruğa yeniden al; atlanmaz.
          synth.cancel();
          window.clearTimeout(resumeTimerRef.current);
          resumeTimerRef.current = window.setTimeout(() => {
            if (token === tokenRef.current) enqueue(token, queue, i + 1, playbackRate);
          }, 300);
        };
        utteranceRef.current = utterance;
        synth.speak(utterance);
      }
    },
    [finishBrowser, reportActive],
  );

  const browserSpeak = useCallback(
    (value, playbackRate, token = ++tokenRef.current) => {
      if (typeof window === "undefined" || !("speechSynthesis" in window)) {
        setState("error");
        setMessage("Tarayıcınız sesli okumayı desteklemiyor.");
        return;
      }
      userPausedRef.current = false;
      clearBrowserTimers();
      const queue = buildSpeechQueue(value, sentenceRef.current);
      if (!queue.length) {
        setState("idle");
        setMessage("Okunacak metin bulunamadı.");
        return;
      }
      engineRef.current = "browser";
      setState("playing");
      setMessage("");
      window.speechSynthesis.cancel();
      enqueueFrom(token, queue, 0, playbackRate);

      // Asıl kural: kuyruğa hiç karışma. Ne periyodik pause/resume ne de kısa
      // zaman aşımı var: iOS/Android'ta "8 kelime oku, sus, yeniden başla"
      // döngüsünü bunlar üretiyordu. Yalnızca 30 saniye boyunca hiçbir
      // onstart/onend olayı gelmezse (gerçek donma) kaldığı cümleyi yeniden
      // kuyruğa alırız; atlama olmaz.
      stallRef.current = window.setInterval(() => {
        if (token !== tokenRef.current || userPausedRef.current) return;
        const synth = window.speechSynthesis;
        if (synth.speaking) return;
        // iOS bazen speaking=false, pending=true döndürür; bu yüzden pending
        // durumu yeniden başlatmak için engel değil. Eşik 30 saniye: kuyruk
        // arasındaki kısa WebKit sessizlikleri yanlış algılanmasın.
        if (Date.now() - lastProgressRef.current < timing("stall", 30000)) return;
        const current = indexRef.current;
        clearBrowserTimers();
        synth.cancel();
        if (current >= queueRef.current.length - 1) {
          finishBrowser();
          return;
        }
        window.clearTimeout(resumeTimerRef.current);
        resumeTimerRef.current = window.setTimeout(() => {
          if (token === tokenRef.current) {
            enqueueFrom(token, queueRef.current, current, rateRef.current);
          }
        }, 300);
      }, 2000);
    },
    [clearBrowserTimers, enqueueFrom, finishBrowser],
  );

  const start = useCallback(
    async (value) => {
      const token = ++tokenRef.current;
      userPausedRef.current = false;
      reportActive(-1);
      if (value.length > LOCAL_TTS_MAX_CHARS) {
        browserSpeak(value, rateRef.current, token);
        setMessage("Uzun metinler tarayıcı sesiyle okunur.");
        return;
      }
      setState("loading");
      setMessage("Ses hazırlanıyor…");
      let blob = null;
      try {
        blob = await synthesizeSpeech(value);
      } catch (e) {
        blob = null;
      }
      if (token !== tokenRef.current) return;
      if (blob) {
        try {
          const url = URL.createObjectURL(blob);
          const audio = new Audio(url);
          audio.playbackRate = rateRef.current;
          audio.onended = () => {
            releaseAudio();
            engineRef.current = null;
            reportActive(-1);
            setState("idle");
            setMessage("");
          };
          audio.onerror = () => {
            releaseAudio();
            browserSpeak(value, rateRef.current, token);
          };
          // Chatterbox tek WAV üretir; cümle sınırı yoktur. Süre oranından
          // karakter ağırlıklı tahminle okunan cümleyi izleriz.
          audio.ontimeupdate = () => {
            const duration = audio.duration;
            if (!duration || !Number.isFinite(duration)) return;
            reportActive(indexFromTime(sentenceRef.current, audio.currentTime / duration));
          };
          audioRef.current = audio;
          urlRef.current = url;
          engineRef.current = "chatterbox";
          await audio.play();
          if (token !== tokenRef.current) {
            releaseAudio();
            return;
          }
          setState("playing");
          setMessage("");
          return;
        } catch (e) {
          releaseAudio();
        }
      }
      browserSpeak(value, rateRef.current);
    },
    [browserSpeak, releaseAudio, reportActive],
  );

  const pause = useCallback(() => {
    userPausedRef.current = true;
    if (audioRef.current && !audioRef.current.paused) {
      audioRef.current.pause();
      setState("paused");
      setMessage("Duraklatıldı.");
      return;
    }
    if (
      engineRef.current === "browser" &&
      typeof window !== "undefined" &&
      "speechSynthesis" in window
    ) {
      window.speechSynthesis.pause();
      setState("paused");
      setMessage("Duraklatıldı.");
    }
  }, []);

  const resume = useCallback(async () => {
    userPausedRef.current = false;
    // Duraklatılan süre donma sayacına sayılmasın.
    lastProgressRef.current = Date.now();
    if (audioRef.current && audioRef.current.paused) {
      try {
        await audioRef.current.play();
        setState("playing");
        setMessage("");
        return;
      } catch (e) {
        // Tarayıcı izin vermezse Web Speech API'ye geç.
      }
    }
    if (
      engineRef.current === "browser" &&
      typeof window !== "undefined" &&
      "speechSynthesis" in window
    ) {
      window.speechSynthesis.resume();
      setState("playing");
      setMessage("");
    }
  }, []);

  const toggle = useCallback(() => {
    if (state === "playing") return pause();
    if (state === "paused") return resume();
    if (state === "loading") return;
    const value = String(textRef.current || "").trim();
    if (!value) {
      setMessage("Özet yükleniyor…");
      return;
    }
    start(value);
  }, [pause, resume, start, state]);

  const changeRate = useCallback(
    (value) => {
      rateRef.current = value;
      setRate(value);
      if (audioRef.current) audioRef.current.playbackRate = value;
      if (
        engineRef.current === "browser" &&
        state !== "idle" &&
        typeof window !== "undefined" &&
        "speechSynthesis" in window
      ) {
        // Web Speech API'de hız değiştirilemediği için okuma yeni hızla başlar.
        const token = ++tokenRef.current;
        browserSpeak(textRef.current, value, token);
      }
    },
    [browserSpeak, state],
  );

  async function downloadPackage() {
    setPackageInfo((old) => (old ? { ...old, preparing: true } : old));
    try {
      const info = await prepareTtsPackage();
      setPackageInfo(info);
      if (info.cached || info.package_ready) {
        setMessage("Sesli dinleme paketi hazır; yeniden indirme gerekmez.");
      }
    } catch (e) {
      setPackageInfo((old) =>
        old
          ? {
              ...old,
              preparing: false,
              package_error: String((e && e.message) || e),
            }
          : old,
      );
    }
  }

  useEffect(
    () => () => {
      tokenRef.current += 1;
      clearBrowserTimers();
      releaseAudio();
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    },
    [clearBrowserTimers, releaseAudio],
  );

  const playing = state === "playing";
  const paused = state === "paused";
  const label =
    state === "idle"
      ? "Sesli dinle"
      : paused
        ? "Devam et"
        : playing
          ? "Duraklat"
          : state === "loading"
            ? "Hazırlanıyor"
            : "Tekrar dene";
  const glyph = playing ? "❚❚" : paused ? "▶" : state === "loading" ? "…" : "▶";
  const showStop = playing || paused || state === "error";

  return (
    <div className={`tts-controls tts-controls--${variant}`}>
      <div className="tts-controls__row">
        <button
          type="button"
          className="tts-play"
          onClick={toggle}
          disabled={state === "loading"}
          aria-label={label}
          title={label}
        >
          <span aria-hidden="true">{glyph}</span>
          <span>{label}</span>
        </button>
        {showStop ? (
          <button
            type="button"
            className="tts-stop"
            onClick={stop}
            aria-label="Sesli dinlemeyi durdur"
            title="Sesli dinlemeyi durdur"
          >
            Durdur
          </button>
        ) : null}
        <div
          className="tts-rate"
          role="group"
          aria-label="Ses hızı"
          title="Hız yalnızca oynatmayı etkiler; ses dosyası ve Perth watermark değişmez."
        >
          <span className="tts-rate__label">Hız</span>
          {RATES.map((option) => (
            <button
              key={option.value}
              type="button"
              className={`tts-rate__btn${rate === option.value ? " is-selected" : ""}`}
              aria-pressed={rate === option.value}
              aria-label={`Ses hızı ${option.label}`}
              onClick={() => changeRate(option.value)}
            >
              {option.label}
            </button>
          ))}
        </div>
      </div>

      {message ? (
        <p className="tts-message" role="status">
          {message}
        </p>
      ) : null}

      {packageInfo && packageInfo.download_required ? (
        <div className="tts-package-notice mobile-only" role="status">
          <span>
            Sesli dinleme paketi bu cihazda henüz yok (yaklaşık 1–2 GB). İndirme
            tek seferde tamamlanır; metin dışarı gönderilmez.
          </span>
          <button
            type="button"
            className="tts-package-notice__btn"
            onClick={downloadPackage}
            disabled={Boolean(packageInfo.preparing)}
          >
            {packageInfo.preparing ? "Paket indiriliyor…" : "Paketi indir"}
          </button>
          {packageInfo.package_error ? (
            <span className="tts-package-notice__error">
              İndirme başarısız: {packageInfo.package_error}
            </span>
          ) : null}
        </div>
      ) : null}

      <p className="tts-license-note">
        Yerel Chatterbox · klonlama kapalı · Perth watermark açık
      </p>
    </div>
  );
}
