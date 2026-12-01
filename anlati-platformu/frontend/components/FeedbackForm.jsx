import React, { useState } from "react";
import { serviceRequest } from "../lib/api";

// GÖREV 9: anonim geri bildirim formu. IP/kimlik alanı yoktur; açık rıza zorunludur.
const SCALES = [
  {
    key: "clarity",
    legend: "Anlaşılırlık",
    hint: "Çekirdek cümleyi ne kadar net anladınız?",
  },
  {
    key: "progressive_access",
    legend: "Kademeli erişim",
    hint: "Önce özü, isterseniz detayı okumak nasıldı?",
  },
];

const POINT_LABELS = ["1 — Hiç", "2 — Zayıf", "3 — Orta", "4 — İyi", "5 — Çok iyi"];

export default function FeedbackForm({ page = "/" }) {
  const [values, setValues] = useState({ clarity: 0, progressive_access: 0 });
  const [comment, setComment] = useState("");
  const [consent, setConsent] = useState(false);
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    if (!values.clarity || !values.progressive_access || !consent) {
      setStatus("error");
      setMessage("Lütfen iki ölçeği de işaretleyin ve anonim kayıt için rıza verin.");
      return;
    }
    setStatus("sending");
    try {
      const result = await serviceRequest("/api/feedback", {
        method: "POST",
        body: JSON.stringify({ ...values, comment, consent: true, page }),
      });
      setStatus("ok");
      setMessage(`Teşekkürler; geri bildiriminiz kaydedildi. Rapor: docs/metrics/${result.report}`);
      setValues({ clarity: 0, progressive_access: 0 });
      setComment("");
      setConsent(false);
    } catch (error) {
      setStatus("error");
      setMessage(error && error.message ? error.message : "Geri bildirim kaydedilemedi.");
    }
  }

  return (
    <form className="feedback-form" onSubmit={handleSubmit}>
      <div className="feedback-scales">
        {SCALES.map((scale) => (
          <fieldset key={scale.key} className="feedback-scale">
            <legend>{scale.legend}</legend>
            <p className="feedback-scale__hint">{scale.hint}</p>
            <div className="feedback-scale__options">
              {POINT_LABELS.map((label, index) => {
                const point = index + 1;
                return (
                  <label key={point} className="feedback-option">
                    <input
                      type="radio"
                      name={`feedback-${scale.key}`}
                      value={point}
                      checked={values[scale.key] === point}
                      onChange={() => setValues((current) => ({ ...current, [scale.key]: point }))}
                    />
                    <span>{label}</span>
                  </label>
                );
              })}
            </div>
          </fieldset>
        ))}
      </div>

      <label className="feedback-comment">
        <span>Açık uçlu yorum</span>
        <textarea
          rows={4}
          maxLength={2000}
          value={comment}
          placeholder="Deneyiminizi kısaca yazın (isteğe bağlı)"
          onChange={(event) => setComment(event.target.value)}
        />
      </label>

      <label className="feedback-consent">
        <input
          type="checkbox"
          checked={consent}
          onChange={(event) => setConsent(event.target.checked)}
        />
        <span>
          Geri bildirimimin IP veya kimlik bilgisi eklenmeden anonim olarak saklanmasını kabul
          ediyorum.
        </span>
      </label>

      <div className="feedback-actions">
        <button type="submit" className="feedback-submit" disabled={status === "sending"}>
          {status === "sending" ? "Gönderiliyor…" : "Geri bildirim gönder"}
        </button>
        <p className={`form-status form-status--${status}`} role="status">
          {message}
        </p>
      </div>
    </form>
  );
}
