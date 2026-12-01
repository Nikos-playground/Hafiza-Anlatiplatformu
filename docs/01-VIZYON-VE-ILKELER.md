# Hafıza — Vizyon, İlkeler ve Terimler

> Proje: **Hafıza**  
> Son güncelleme: **22.11.2026**  
> Durum: ⏳ Onay Bekliyor (brief'in standardize edilmiş hali; yorum içermez)  
> Kaynak: Kullanıcı brief'i (22.11.2026). İşletim kuralları: [`../SKILL.md`](../SKILL.md).

---

## 1. Proje Vizyonu

Tarih, felsefe, sosyoloji, mantık ve antropoloji disiplinlerini **edebiyatla** harmanlayan; olayları birbiriyle kıyaslayan, benzer olayları referanslayan, anonim olanları **anonim olarak koruyan**; kullanıcıya **"önce kısa hikâye, tıklayınca tam metin"** deneyimi sunan interaktif bir platform.

Amaçlanan okuma akışı: bir olay önce kısa ve edebî bir anlatıyla karşılanır; kullanıcı isterse detaya iner, oradan referans zincirini takip eder.

---

## 2. Temel İlkeler (kaynak metinden birebir standardize edilmiştir)

| # | İlke | Kısa açılım |
|---|---|---|
| 1 | **Sormadan hareket etme** | Her kritik adım — veri çekme, telif kararı, yayınlama, şema değişikliği — kullanıcı onayı gerektirir. |
| 2 | **Telif güvenliği** | Yalnızca kamu malı ve CC lisanslı içerikler otomatik işlenir; belirsiz ve adil kullanım olanlar onay kuyruğuna düşer. |
| 3 | **Türkçe önceliği** | Kaynakların tamamı Türkçe olmalı veya Türkçeleştirilmiş olmalıdır; yabancı kaynak için ayrıca onay istenir. |
| 4 | **Kademeli erişim** | Çekirdek cümle → tıklama → detay → referans zinciri. |
| 5 | **Standart veri modeli** | CIDOC CRM tabanlı; kaynak ve lisans alanları zorunlu. |
| 6 | **Modülerlik** | Her katman ayrı test edilebilir ve değiştirilebilir olmalı. |
| 7 | **Wikipedia entegrasyonu** | `tr.wikipedia.org` öncelikli; metin ve medya lisansları ayrı ayrı kontrol edilir; atıf şablonu otomatik üretilir. |

> Kullanıcı tarafından FAZ 0 onayıyla eklenen çalışma kuralı: **her dosya işlemi öncesi yedek alma** (bkz. `SKILL.md` §2.5 ve §5). Bu kural yukarıdaki 7 ilkeye dahil değildir; projenin işletim kuralıdır.

---

## 3. Kademeli Erişim — Akış Modeli

```text
[1] Çekirdek cümle / kısa hikâye
        │  kullanıcı tıklar
        ▼
[2] Detay metni (tam metin, Türkçe veya Türkçeleştirilmiş)
        │  kaynak/lisans bilgisi ayrı gösterilir
        ▼
[3] Referans zinciri
        │  benzer/kıyaslanabilir olaylar
        ▼
[4] Disiplinler arası bağlam
    (tarih · felsefe · sosyoloji · mantık · antropoloji · edebiyat)
```

**Kurallar:**

- [1] adım atlanıp doğrudan [2]'ye girilmez.
- Her içerik kaydında **kaynak** ve **lisans** alanları boş bırakılamaz.
- Telif durumu belirsiz içerik [2]'ye alınmadan önce onay kuyruğuna gider.
- Anonim kayıtların kimliği [3] veya [4] aşamalarında çıkarılamaz.

---

## 4. Terimler Sözlüğü

| Terim | Tanım (bu proje içindeki kullanımı) |
|---|---|
| **Çekirdek cümle** | Bir olayı/kavramı özetleyen, edebî nitelikte kısa anlatı; kullanıcının ilk gördüğü katman. |
| **Tam metin** | Çekirdek cümleye tıklandıktan sonra açılan ayrıntılı içerik; kaynak ve lisans bilgisiyle birlikte sunulur. |
| **Referans zinciri** | Bir olayın benzeri, öncüsü veya karşılaştırılabilir örneği olan diğer kayıtlara uzanan bağlantılar. |
| **Onay kuyruğu** | Telif durumu belirsiz, adil kullanım iddialı veya yabancı kaynaklı içeriklerin bekletildiği alan; otomatik işlenmez. |
| **Anonim koruma** | Kaynağı anonim olan kaydın anonimliğini koruma; ad, tarih veya bağlamdan kimlik çıkarımı yapmama. |
| **Kaynak alanı** | İçeriğin nereden geldiğini belirten zorunlu alan (ör. tr.wikipedia.org madde/revizyon bilgisi). |
| **Lisans alanı** | İçeriğin kullanım koşullarını belirten zorunlu alan; metin ve medya için ayrı tutulur. |
| **Metin lisansı** | Yazılı içeriğin lisansı (kamu malı, CC BY-SA vb.). |
| **Medya lisansı** | Görsel/ses/video içeriğin lisansı; metin lisansından bağımsız doğrulanır. |
| **CIDOC CRM** | Kültürel miras verisi için uluslararası kavramsal referans modeli; veri modelinin temeli. |
| **Kıyaslama** | İki veya daha fazla olayın disiplinler arası ölçütlerle yan yana getirilmesi. |

---

## 5. Teknik Yığın (brief'ten — öneri düzeyinde, karar değil)

| Katman | Brief'te belirtilen seçenek | Karar durumu |
|---|---|---|
| Backend | Python — FastAPI | ⏳ Onay Bekliyor |
| Veritabanı | PostgreSQL + JSONB | ⏳ Onay Bekliyor |
| CIDOC CRM motoru | OpenAtlas **veya** nodegoat | ⏳ Seçim yapılmadı |
| Frontend | Next.js / React | ⏳ Onay Bekliyor |
| Telif tarama | ScanCode Toolkit, Licensecheck, Openverse API | ⏳ Onay Bekliyor |
| Wikipedia | MediaWiki API + Wikimedia Commons API | ⏳ Onay Bekliyor |

> Hiçbir teknoloji seçimi FAZ 0'da kesinleştirilmedi. Seçimler ilgili fazlarda ayrı onay kapısına sunulur.

---

## 6. Bu Dosyanın Kapsam Dışı

- CIDOC CRM sınıflarının eşlemesi (FAZ 1),
- hangi kaynaklardan veri çekileceği (FAZ 2 + onay),
- telif sınıflandırma kurallarının somut listesi (FAZ 2 + onay),
- atıf şablonunun biçimi (FAZ 7 + onay),
- kod ve altyapı (FAZ 5+).
