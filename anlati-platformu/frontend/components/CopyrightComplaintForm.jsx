import React, { useState } from "react";
import { serviceRequest } from "../lib/api";

// GÖREV 12: telif şikayeti kuyruğa düşer; hukuki karar/verme yoktur.
const TYPES = [
  ["telif", "Telif ihlali"],
  ["atif-eksik", "Atıf eksik/hatalı"],
  ["lisans-uyumsuzlugu", "Lisans uyumsuzluğu"],
  ["diger", "Diğer"],
];

export default function CopyrightComplaintForm({ target = "" }) {
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");
  const [form, setForm] = useState({
    complainant_name: "",
    complainant_email: "",
    relation: "hak-sahibi",
    target,
    complaint_type: "telif",
    description: "",
    original_work_url: "",
    good_faith: false,
    authority: false,
    consent: false,
  });

  function update(key, value) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    if (!form.complainant_name || !form.complainant_email || !form.target || !form.description) {
      setStatus("error");
      setMessage("Ad, e-posta, hedef ve açıklama zorunludur.");
      return;
    }
    if (!form.good_faith || !form.authority || !form.consent) {
      setStatus("error");
      setMessage("İyi niyet, yetki ve rıza beyanları zorunludur.");
      return;
    }
    setStatus("sending");
    try {
      const result = await serviceRequest("/api/complaints", {
        method: "POST",
        body: JSON.stringify({ ...form, original_work_url: form.original_work_url || null }),
      });
      setStatus("ok");
      setMessage(`Şikayet kuyruğa alındı: ${result.queue_path}`);
      setForm((current) => ({ ...current, description: "", original_work_url: "", good_faith: false, authority: false, consent: false }));
    } catch (error) {
      setStatus("error");
      setMessage(error && error.message ? error.message : "Şikayet gönderilemedi.");
    }
  }

  return (
    <form className="suggestion-form" onSubmit={handleSubmit}>
      <p className="feedback-scale__hint">Bu form hukuki karar vermez; başvurular inceleme kuyruğuna alınır. Taslak metinler uzman onayı gerektirir.</p>
      <div className="suggestion-form__row">
        <label><span>Ad / Unvan</span><input value={form.complainant_name} onChange={(e) => update("complainant_name", e.target.value)} /></label>
        <label><span>E-posta</span><input type="email" value={form.complainant_email} onChange={(e) => update("complainant_email", e.target.value)} /></label>
      </div>
      <div className="suggestion-form__row">
        <label><span>Hedef kayıt/URL</span><input value={form.target} onChange={(e) => update("target", e.target.value)} /></label>
        <label><span>Tür</span>
          <select value={form.complaint_type} onChange={(e) => update("complaint_type", e.target.value)}>
            {TYPES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </label>
      </div>
      <label><span>Özgün eser URL'si (isteğe bağlı)</span><input value={form.original_work_url} onChange={(e) => update("original_work_url", e.target.value)} /></label>
      <label><span>Açıklama</span><textarea rows={4} value={form.description} onChange={(e) => update("description", e.target.value)} /></label>
      <label className="feedback-consent"><input type="checkbox" checked={form.good_faith} onChange={(e) => update("good_faith", e.target.checked)} /><span>Bilgilerin doğru olduğuna iyi niyetle inanıyorum.</span></label>
      <label className="feedback-consent"><input type="checkbox" checked={form.authority} onChange={(e) => update("authority", e.target.checked)} /><span>Hak sahibi/vekil olarak başvuru yapmaya yetkiliyim.</span></label>
      <label className="feedback-consent"><input type="checkbox" checked={form.consent} onChange={(e) => update("consent", e.target.checked)} /><span>Bu başvurunun inceleme kuyruğuna kaydedilmesini kabul ediyorum.</span></label>
      <div className="feedback-actions">
        <button type="submit" className="feedback-submit" disabled={status === "sending"}>{status === "sending" ? "Gönderiliyor…" : "Şikayeti gönder"}</button>
        <p className={`form-status form-status--${status}`} role="status">{message}</p>
      </div>
    </form>
  );
}
