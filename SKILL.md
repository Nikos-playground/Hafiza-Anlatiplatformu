# Proje Çalışma Prensipleri

## Onay Gerektiren Eylemler
- Herhangi bir dış kaynaktan otomatik veri çekme başlatmak
- Telif durumu "belirsiz" veya "adil kullanım" çıkan içeriği yayına almak
- Yeni bir veri kaynağı entegre etmek
- Veri modelinde şema değişikliği yapmak
- Üretim (production) ortamına dağıtım yapmak
- Yabancı dilden Türkçeye çeviri yapmak

## Otomatik Yapılabilecek Eylemler
- Kod dosyası oluşturma/düzenleme (onaylı görev kapsamında)
- Test çalıştırma
- Yerel geliştirme ortamında lint/format
- Belgeleme (README, yorum satırları) yazma

## Zorunlu Veri Alanları (her kayıt için)
- source_url
- license (public-domain | CC0 | CC-BY | CC-BY-SA-3.0 | CC-BY-SA-4.0 | fair-use | belirsiz)
- license_verified (true/false)
- anonymized (true/false)
- collected_at (ISO 8601)
- language ("tr" | "other")
- attribution_text (Wikipedia kaynaklıysa zorunlu)

## İçerik Derinliği (yeni ve mevcut tüm kayıtlar)
- Her kaydın `detail_sentences` alanı mümkünse **50 cümle** olur; kaynakta yeterli doğrulanabilir bilgi yoksa daha az kalınabilir ve gerekçe kayıt altına alınır.
- Cümleler kaynak metne sadık, birbirini tekrar etmeyen ve konunun önemli noktalarını öne çıkaran Türkçe cümleler olur.
- Kaynak metinden seçilen veya düzenlenen cümleler için `oldid`’li kalıcı bağlantı ve “Bu içerik değiştirilerek kullanılmıştır” ibaresi korunur.
- “Olay ... temelini attı” gibi jenerik ve tekrarlayan cümleler tek başına yeterli sayılmaz; somut tarih, kişi, mekân, sebep-sonuç ve etki bilgisi tercih edilir.
- Yeni kayıt üretiminde bu hedef kontrol listesine eklenir; mevcut kayıtlar güncellenirken de aynı hedef uygulanır.

## Telif Kuralları
- Kamu malı ve CC0/CC-BY/CC-BY-SA → otomatik işlenebilir
- "belirsiz" veya "fair-use" → onay kuyruğuna alınır, yayına alınmaz
- Türkiye için FSEK: eser sahibinin ölümünden 70 yıl sonra kamu malı
- Wikipedia metni: 2023-06-07 sonrası CC-BY-SA-4.0, öncesi CC-BY-SA-3.0
- Wikipedia medya: Commons lisansına göre ayrıca değerlendirilir
- Wikipedia atıf şablonu:
  "Bu yazıdaki bazı bilgiler [Vikipedi - {Madde Adı}]({Kalıcı Bağlantı})   
  sayfasından alınmış olup, {Lisans} lisansı altında paylaşılmıştır."
- Değiştirilmiş Wikipedia içeriği için "Bu içerik değiştirilerek kullanılmıştır" ibaresi zorunludur.

## Dil Politikası
- Tüm kaynaklar Türkçe olmalı veya Türkçeleştirilmiş olmalıdır.
- Yabancı dildeki kaynak kullanılacaksa kullanıcıdan açık onay istenir.
- Çeviri sonrası metin "değiştirilmiş eser" olarak işaretlenir.
