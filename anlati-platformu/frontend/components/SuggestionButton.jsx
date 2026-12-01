import React, { useState } from "react";
import { serviceRequest } from "../lib/api";

// GÖREV 11: öneriler onay kuyruğuna düşer; yayın/karar vermez.
const TYPES = [
  ["duzeltme", "Düzeltme"],
  ["yeni-kayit", "Yeni kayıt önerisi"],
  ["kaynak", "Kaynak/atıf"],
  ["erisimlilik", "Erişilebilirlik"],
  ["diger", "Diğer"],
];

const ROLES = [
  ["katkici", "Katkıcı"],
  ["editor", "Editör"],
  ["denetci", "Denetçi"],
];

export default function SuggestionButton({ relatedRecordId = "", page = "/" }) {
  const [open, setOpen] = useState(false);
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");
  const [form, setForm] = useState({
    title: "",
    suggestion_type: "duzeltme",
    summary: "",
    role: "katkici",
    consent: false,
  });

  function update(key, value) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    if (!form.title.trim() || !form.summary.trim() || !form.consent) {
      setStatus("error");
      setMessage("Başlık, açıklama ve açık rıza zorunludur.");
      return;
    }
    setStatus("sending");
    try {
      const result = await serviceRequest("/api/suggestions", {
        method: "POST",
        body: JSON.stringify({
          ...form,
          related_record_id: relatedRecordId || null,
          page,
          consent: true,
        }),
      });
      setStatus("ok");
      setMessage(`Öneriniz kuyruğa alındı: ${result.queue_path}`);
      setForm({ title: "", suggestion_type: "duzeltme", summary: "", role: "katkici", consent: false });
    } catch (error) {
      setStatus("error");
      setMessage(error && error.message ? error.message : "Öneri gönderilemedi.");
    }
  }

  return (
    <div className="suggestion-box">
      <button type="button" className="suggestion-toggle" onClick={() => setOpen((value) => !value)}>
        {open ? "Öneri formunu kapat" : "Öneri Gönder"}
      </button>
      {open ? (
        <form className="suggestion-form" onSubmit={handleSubmit}>
          <label>
            <span>Başlık</span>
            <input value={form.title} maxLength={120} onChange={(e) => update("title", e.target.value)} />
          </label>
          <div className="suggestion-form__row">
            <label>
              <span>Tür</span>
              <select value={form.suggestion_type} onChange={(e) => update("suggestion_type", e.target.value)}>
                {TYPES.map(([value, label]) => (
                  <option key={value} value={value}>{label}</option>
                ))}
              </select>
            </label>
            <label>
              <span>Rol</span>
              <select value={form.role} onChange={(e) => update("role", e.target.value)}>
                {ROLES.map(([value, label]) => (
                  <option key={value} value={value}>{label}</option>
                ))}
              </select>
            </label>
          </div>
          <label>
            <span>Açıklama</span>
            <textarea rows={4} maxLength={3000} value={form.summary} onChange={(e) => update("summary", e.target.value)} />
          </label>
          <label className="feedback-consent">
            <input type="checkbox" checked={form.consent} onChange={(e) => update("consent", e.target.checked)} />
            <span>Önerimin kimlik bilgisi eklenmeden onay kuyruğuna yazılmasını kabul ediyorum.</span>
          </label>
          <div className="feedback-actions">
            <button type="submit" className="feedback-submit" disabled={status === "sending"}>
              {status === "sending" ? "Gönderiliyor…" : "Kuyruğa gönder"}
            </button>
            <p className={`form-status form-status--${status}`} role="status">{message}</p>
          </div>
        </form>
      ) : null}
    </div>
  );
}
