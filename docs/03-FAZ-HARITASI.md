# Hafıza — Önerilen Faz Haritası

> Proje: **Hafıza**  
> Son güncelleme: **22.11.2026**  
> Durum: **Öneri — onaylanmadı.** Yalnızca FAZ 0 kapsam onayı alındı; FAZ 1 ve sonrası için geçiş onayı ayrıca gereklidir.  
> İşletim kuralları: [`../SKILL.md`](../SKILL.md) · Durum: [`00-DURUM.md`](00-DURUM.md)

---

## 1. Okuma Biçimi

Her faz şu alanlardan oluşur:

- **Giriş koşulu:** Önceki fazın kapanış onayı.
- **Çıktı:** Üretilecek belge/kod/karar.
- **Onay kapısı:** Geçiş için sorulacak soru.
- **Kritik adım:**
  - 🟡 veri çekme
  - 🔵 telif kararı
  - 🟣 yayınlama
  - 🟠 şema değişikliği
  - ⚪ kod yazma

Hiçbir faz, kendi onay kapısı geçilmeden sonraki faza aktarmaz.

---

## 2. Faz Tablosu

| Faz | Ad | Çıktı (öneri) | Kritik adım | Onay kapısı |
|---|---|---|---|---|
| **FAZ 0** | Yönetişim ve temel kurulum | `SKILL.md`, durum, vizyon/ilkeler, açık sorular, faz haritası | — | ✅ Kapsam onaylandı (22.11.2026) · **kapanış onayı bekleniyor** |
| **FAZ 1** | Veri modeli ve CIDOC CRM eşlemesi | Kavramsal model, sınıf/ilişki eşleme tablosu, zorunlu kaynak/lisans alanları, motor seçimi kararı (OpenAtlas / nodegoat) | 🟠 şema değişikliği | "CIDOC CRM eşlemesini ve motor seçimini onaylıyor musun?" |
| **FAZ 2** | Kaynak keşfi ve telif taraması | Kaynak kapsamı (tr.wikipedia.org + Commons), telif sınıflandırma kuralları, onay kuyruğu akışı, metin/medya lisansı ayrımı | 🟡 veri çekme · 🔵 telif kararı | "Kaynak kapsamını ve telif kurallarını onaylıyor musun? Veri çekmeye başlayabilir miyim?" |
| **FAZ 3** | İçerik işleme ve çekirdek cümle üretimi | Çekirdek cümle üretim ilkeleri, edebî anlatı ile disiplinler arası bağlamın birleştirilmesi, anonim koruma kuralları | — (veri çekme FAZ 2 onayıyla sınırlı kalır) | "Çekirdek cümle üretim ilkelerini onaylıyor musun?" |
| **FAZ 4** | Referans zinciri ve benzer olay eşleştirme | Kıyaslama ölçütleri, referans zinciri modeli, anonim kayıtlar için çıkarım yasağı uygulaması | 🟠 şema değişikliği olabilir | "Referans zinciri modelini onaylıyor musun?" |
| **FAZ 5** | Backend API | FastAPI katmanları, PostgreSQL + JSONB şeması, modüler test sınırı | ⚪ kod yazma · 🟠 şema değişikliği | "Backend mimarisini ve kodu yazmaya başlamayı onaylıyor musun?" |
| **FAZ 6** | Frontend — kademeli erişim | Next.js/React arayüzü; çekirdek cümle → tıklama → detay → referans zinciri akışı | ⚪ kod yazma | "Arayüz akışını ve kod yazmayı onaylıyor musun?" |
| **FAZ 7** | Atıf ve medya lisans doğrulama | Otomatik atıf şablonu, Commons medya lisansı kontrolü, kaynak/revizyon bilgisi gösterimi | 🔵 telif kararı · ⚪ kod yazma | "Atıf biçimini ve medya lisans akışını onaylıyor musun?" |
| **FAZ 8** | Test, güvenlik, yayın | Test planı, telif denetimi, modülerlik kontrolü, yayın ön kontrolü | 🟣 yayınlama | "Yayına alabilir miyim?" |

---

## 3. Onay Kapılarının İşletilmesi

1. Faz çıktıları kullanıcıya gösterilir.
2. `docs/00-DURUM.md` güncellenir.
3. Açık sorular varsa `docs/02-ACIK-SORULAR-VE-KARARLAR.md` üzerinden sorulur.
4. Kullanıcı açıkça onay verir; **"onay bekliyorum"** ifadesiyle durulur.
5. Onay gelmeden sonraki fazın dosyaları oluşturulmaz, kod yazılmaz, API çağrısı yapılmaz.

> **Önemli:** Bir faza onay vermek, o faz içindeki tüm kritik adımları da kapsamaz. Örneğin FAZ 2'ye geçiş onayı, ayrıca veri çekme onayı ve ayrıca telif kararı onayı gerektirir.

---

## 4. Yatay Kurallar (tüm fazlarda geçerli)

| Kural | Kaynak |
|---|---|
| Her dosya öncesi bildirim + yedek | `SKILL.md` §2.4, §2.5 |
| Türkçe önceliği; yabancı kaynak ayrı onay | `SKILL.md` §2.9 |
| Kaynak ve lisans alanları zorunlu | `SKILL.md` §2.11 |
| Metin ve medya lisansı ayrı kontrol | `SKILL.md` §2.8 |
| Anonim olan anonim kalır | `SKILL.md` §2.14 |
| Modüler, ayrı test edilebilir katmanlar | `SKILL.md` §2.12 |
| `tr.wikipedia.org` önceliği | `SKILL.md` §2.13 |

---

## 5. Bu Haritanın Değiştirilmesi

- Faz ekleme/çıkarma veya sıra değiştirme **şema değişikliği sayılmaz**, ancak kullanıcı onayı gerektirir.
- Değişiklik `✅ Onaylandı - [tarih]` ile bu dosyaya ve `00-DURUM.md`'ye işlenir.
- Onaysız değişiklik yapılmaz; mevcut harita korunur.
