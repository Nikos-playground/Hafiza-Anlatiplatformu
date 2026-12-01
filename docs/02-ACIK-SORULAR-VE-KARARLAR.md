# Hafıza — Açık Sorular ve Karar Kaydı

> Proje: **Hafıza**  
> Son güncelleme: **22.11.2026**  
> Durum: Açık sorular ⏳ Onay Bekliyor · Alınan kararlar ✅ Onaylandı  
> İşletim kuralları: [`../SKILL.md`](../SKILL.md)

---

## 1. Alınmış Kararlar

| # | Karar | Tarih | Durum | Kaynak |
|---|---|---|---|---|
| K1 | FAZ 0 kapsamı olarak önerilen plan ("plan 1") uygulanacak | 22.11.2026 | ✅ Onaylandı | Kullanıcı onayı |
| K2 | Proje adı **Hafıza** | 22.11.2026 | ✅ Onaylandı | Kullanıcı onayı |
| K3 | Sıfırdan kurulum; mevcut `niko` projesine dokunulmayacak | 22.11.2026 | ✅ Onaylandı | Kullanıcı onayı |
| K4 | Farklı bir klasör kullanılacak: `C:\Users\Emre\Documents\Hafıza` | 22.11.2026 | ✅ Onaylandı | Kullanıcı onayı |
| K5 | Her dosya işlemi öncesi zaman damgalı yedek klasörü oluşturulacak | 22.11.2026 | ✅ Onaylandı | Kullanıcı onayı |
| K6 | Yedekler benzersiz adlandırılacak, üzerine yazılmayacak, silinmeyecek | 22.11.2026 | ✅ Onaylandı | `SKILL.md` §2.5 |
| K7 | `SKILL.md` her görevde okunup uygulanacak | 22.11.2026 | ✅ Onaylandı | Kullanıcı brief'i + FAZ 0 onayı |

---

## 2. Açık Sorular

Hiçbiri karara bağlanmadı. Yanıtlar gelene kadar ilgili faz başlatılmaz veya ilgili varsayım kullanılmaz.

| # | Soru | Neden kritik | Önerilen varsayılan (karar değil) | Onay kapısı |
|---|---|---|---|---|
| S1 | CIDOC CRM motoru **OpenAtlas** mı, **nodegoat** mı? | Veri modeli, arayüz ve lisanslama farklıdır; FAZ 1 bloke olur. | Karar verilmedi; karşılaştırma tablosu FAZ 1'de sunulacak. | FAZ 1 |
| S2 | Metin lisansları için otomatik işlemeye izin verilen küme tam olarak nedir? (kamu malı + hangi CC variantları?) | Telif güvenliği ilkesinin somut uygulaması. | Yalnızca kamu malı ve CC lisansları; kapsam FAZ 2'de netleştirilecek. | FAZ 2 |
| S3 | "Adil kullanım" iddialı içerikler nasıl değerlendirilecek? | Otomatik işlenmemeli; onay kuyruğu akışı tanımlanmalı. | Her kayıt onay kuyruğuna düşer; karar kullanıcıya sorulur. | FAZ 2 |
| S4 | Yabancı kaynak kullanımında onay nasıl alınacak? (kaynak başına mı, toplu mu?) | Türkçe önceliği ilkesinin istisnası yönetilemeli. | Varsayılan: kaynak başına onay. | FAZ 2 |
| S5 | Türkçeleştirme (çeviri) telif açısından nasıl ele alınacak? | Çeviri de türevi eserdir; lisans zinciri etkilenir. | Türkçeleştirilmiş metnin lisansı ayrı kaydedilir; FAZ 2'de karar. | FAZ 2 |
| S6 | Medya lisansı doğrulama akışı metinden tamamen ayrı mı yürüyecek? | Brief metin ve medya lisanslarının ayrı kontrolünü zorunlu kılıyor. | Evet; ayrı alan, ayrı kontrol, ayrı onay kuyruğu. | FAZ 7 |
| S7 | Atıf şablonunun biçimi ne olacak? (footnote mu, madde/revizyon mu, URL mi?) | Otomatik üretim yapılacak ama biçim onaylanmadı. | FAZ 7'de örneklerle sunulacak. | FAZ 7 |
| S8 | Anonim kayıtlar için "anonimlik seviyesi" tanımı nedir? | Anonim olanın anonim kalması ilkesi somut kural ister. | Hiçbir kimlik çıkarımı yapılmaz; detaylandırma FAZ 3/4. | FAZ 3–4 |
| S9 | Benzer olay eşleştirmesi hangi ölçütlerle yapılacak? | Referans zincirinin kalitesini belirler. | Ölçütler FAZ 4'te önerilecek. | FAZ 4 |
| S10 | Backend/veritabanı/frontend seçimleri onaylanacak mı? | Brief teknoloji listesi veriyor ama kesin karar değil. | FAZ 5–6'da ayrı onay kapısı. | FAZ 5–6 |
| S11 | Veri çekme hangi kaynaklarla sınırlı olacak? (tr.wikipedia.org dışında?) | Veri çekme kritik adımdır; kapsam önceden belirlenmeli. | Varsayılan: yalnızca `tr.wikipedia.org` + Commons; genişletme ayrı onay. | FAZ 2 |
| S12 | Onay kuyruğu arayüzü mi, dosya tabanlı kayıt mı olacak? | Belirsiz içeriklerin bekletilme biçimi. | FAZ 2'de önerilecek. | FAZ 2 |

---

## 3. Onay Kuyruğu — Kavramsal Akış (karar değil)

```text
Kaynak adayı
    │
    ├─ Kangren: metin kamu malı mı / CC mi? ── EVET → otomatik işlem adayı*
    │                                      └─ HAYIR/BELİRSİZ → ONAY KUYUĞU
    │
    ├─ Kangren: medya lisansı açık mı? ────── EVET → otomatik işlem adayı*
    │                                      └─ HAYIR/BELİRSİZ → ONAY KUYUĞU
    │
    └─ Kangren: kaynak Türkçe mi / Türkçeleştirilmiş mi?
                                           └─ HAYIR → ONAY KUYUĞU (ayrı onay)

* "Aday" ifadesi bile otomatik yayın anlamına gelmez; yayın ayrı onay kapısıdır.
```

> Bu şema yalnızca kavramsal çerçevedir. Somut sınıflandırma kuralları, alan adları ve kuyruk mekanizması **FAZ 2'de** önerilip onaya sunulacaktır. Bu dosya hiçbir içerik için telif kararı vermez.

---

## 4. Karar Verirken Uygulanacak Kural

Bir soru yanıtlandığında:

1. Karar bu dosyaya `✅ Onaylandı - [tarih]` ile işlenir.
2. `docs/00-DURUM.md` onay kayıtları güncellenir.
3. Karar bir şema değişikliği gerektiriyorsa **ayrıca** şema onay kapısı açılır; tek onay iki kapıyı kapatmaz.
4. Karar FAZ 0 dışındaysa ilgili fazın onayı ayrıca alınır.
