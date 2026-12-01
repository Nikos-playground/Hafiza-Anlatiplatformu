"""Vikipedi atıf metni üretimi.

Şablon (SKILL.md):
    "Bu yazıdaki bazı bilgiler [Vikipedi - {Madde Adı}]({Kalıcı Bağlantı})
     sayfasından alınmış olup, {Lisans} lisansı altında paylaşılmıştır."

Değiştirilmiş içerikte zorunlu ek ibare:
    "Bu içerik değiştirilerek kullanılmıştır"
"""

from __future__ import annotations

from urllib.parse import quote

ATTRIBUTION_TEMPLATE = (
    "Bu yazıdaki bazı bilgiler [Vikipedi - {article}]({permalink}) "
    "sayfasından alınmış olup, {license} lisansı altında paylaşılmıştır."
)
MODIFIED_NOTICE = "Bu içerik değiştirilerek kullanılmıştır"


def build_permalink(article: str, oldid: int | str, lang: str = "tr") -> str:
    """Kalıcı bağlantı (permalink) URL'si üretir."""
    slug = quote(article.replace(" ", "_"), safe="()_'")
    return f"https://{lang}.wikipedia.org/wiki/{slug}?oldid={oldid}"


def build_attribution(
    article: str,
    permalink_url: str,
    license_value: str,
    modified: bool = False,
) -> str:
    """Atıf şablonunu doldurur; değiştirildiyse ibareyi ekler."""
    if not article:
        raise ValueError("article zorunlu")
    if not permalink_url:
        raise ValueError("permalink_url zorunlu — geçici bağlantı kullanılamaz")
    if not license_value:
        raise ValueError("license zorunlu")

    text = ATTRIBUTION_TEMPLATE.format(
        article=article,
        permalink=permalink_url,
        license=license_value,
    )
    if modified:
        text = f"{text} {MODIFIED_NOTICE}"
    return text


def attribution_from_revision(
    article: str,
    oldid: int | str,
    license_value: str,
    lang: str = "tr",
    modified: bool = False,
) -> str:
    """Revision kimliğinden kalıcı bağlantı üretip atıf metnini döndürür."""
    permalink_url = build_permalink(article, oldid, lang)
    return build_attribution(article, permalink_url, license_value, modified)


def attach_to_record(record: dict, attribution_text: str) -> dict:
    """Üretilen atıfı kaydın zorunlu attribution_text alanına yazar."""
    updated = dict(record)
    updated["attribution_text"] = attribution_text
    return updated
