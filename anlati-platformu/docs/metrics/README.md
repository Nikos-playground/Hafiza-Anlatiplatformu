# Geri bildirim metrikleri

GÖREV 9 kapsamında `POST /api/feedback` ile gelen anonim geri bildirimler burada raporlanır.

## Akış

1. React formu (`frontend/components/FeedbackForm.jsx`) → `POST http://localhost:8001/api/feedback`
2. Pydantic doğrulaması: `clarity` 1–5, `progressive_access` 1–5, açık rıza zorunlu.
3. `backend/api/storage.py`: `backend/api/data/feedback.jsonl` dosyasına ekleme yapılır.
4. `backend/api/metrics_report.py`: `latest.json` ve `<YYYY-MM>.md` raporu yeniden üretilir.

`GET /api/metrics` anlık özeti döndürür; `POST /api/metrics/report` raporları yeniden yazar.

## Gizlilik

- IP adresi, oturum kimliği, tarayıcı bilgisi veya ad/soyad **saklanmaz**.
- Açık uçlu yorumun ham metni rapora yazılmaz; yalnızca anahtar sözcük temelli tema sayımları tutulur.
- Yorum ve rıza kaydı yerel JSONL'de tutulur; saklama süresi için bkz. `docs/legal/` taslakları (uzman onayı gerekir).

## PostgreSQL adaptörü

`HAFIZA_PG_DSN` (veya `DATABASE_URL`) tanımlıysa ve `psycopg` kuruluysa aynı kayıt mevcut
`feedback` tablosuna da yazılır. DSN yoksa servis sorunsuz çalışmaya devam eder ve kayıt
`postgres.status = "devre-disi"` olarak işaretlenir.

> **Şema değişikliği onay gerektirir.** Adaptör tablo oluşturmaz (DDL çalıştırmaz).
> Aşağıdaki DDL yalnızca öneridir; uygulanması için ayrı onay gerekir:
>
> ```sql
> CREATE TABLE feedback (
>   id TEXT PRIMARY KEY,
>   created_at TIMESTAMPTZ NOT NULL,
>   clarity SMALLINT NOT NULL CHECK (clarity BETWEEN 1 AND 5),
>   progressive_access SMALLINT NOT NULL CHECK (progressive_access BETWEEN 1 AND 5),
>   comment TEXT NOT NULL DEFAULT '',
>   page TEXT NOT NULL DEFAULT '/'
> );
> ```

## Dosyalar

| Dosya | İçerik |
|---|---|
| `latest.json` | Tüm geri bildirimlerin güncel özeti |
| `<YYYY-MM>.md` | Aylık okunabilir rapor (ortalama, dağılım, tema sayımları) |
| `README.md` | Bu açıklama (rapor üretici tarafından üzerine yazılmaz) |
