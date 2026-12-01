"""Vikipedi wikitext'inden kaynak destekli cümleler ve güvenli üstveri çıkarır.

Metin yalnızca temizlenir; cümleler uydurulmaz. Lisans kararı revizyon
tarihine göre cihazda (yerelde) verilir: 2023-06-07 sonrası CC-BY-SA-4.0,
öncesi CC-BY-SA-3.0.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone
from typing import Any
from urllib.parse import quote

LICENSE_CUTOFF = datetime(2023, 6, 7, tzinfo=timezone.utc)
ABBREVIATIONS = (
    "örn", "örneğin", "vb", "vd", "vs", "dr", "prof", "no", "nr", "st",
    "m", "cm", "mm", "kg", "km", "sa", "dk", "s", "cd", "c", "bkz", "bk",
    "a.g.e", "age", "vs", "M.Ö", "M.S", "A.B.D", "B.D", "S.S.C.B",
)
ENTERTAINMENT_WORK = re.compile(
    r"\b(?:televizyon dizisi|sinema filmi|çizgi roman|video oyunu|"
    r"animasyon (?:dizi|film)|kurgusal karakter|Marvel|DC Comics|"
    r"romanıdır|romanı|öyküsüdür|şiiridir|filmdir)\b",
    re.I,
)
SKIP_PATTERNS = (
    re.compile(r"https?://|www\.|\b[\w-]+\.(?:net|com|org|info|edu|gov)\b", re.I),
    re.compile(r"\[\[|\]\]"),
    re.compile(r"ISBN|ISSN|DOI", re.I),
    re.compile(r"^\s*(?:[\d\s.,:()\-]+)\s*$"),
    re.compile(r"Vikipedi|Wikimedia|Wikidata|Commons", re.I),
    re.compile(r"kaynakça|dış bağlantı|ayrıca bakınız|bu madde|bu şablon", re.I),
    re.compile(r"^\s*\d{1,3}(?:\.\d{3})*(?:,\d+)?\s*$"),
)


def strip_templates(text: str) -> str:
    """İç içe {{...}} bloklarını dengeli olarak kaldırır."""
    out: list[str] = []
    i = 0
    while i < len(text):
        if text.startswith("{{", i):
            depth = 0
            j = i
            while j < len(text) - 1:
                if text.startswith("{{", j):
                    depth += 1
                    j += 2
                elif text.startswith("}}", j):
                    depth -= 1
                    j += 2
                    if depth == 0:
                        break
                else:
                    j += 1
            i = j
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


def clean_wikitext(raw: str) -> str:
    """Görünür düz metni korur; referans/şablon/tablo/wiki sözdizimini atar."""
    text = raw or ""
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"<ref\b[^>]*/>", " ", text, flags=re.I)
    text = re.sub(r"<ref\b[^>]*>.*?</ref>", " ", text, flags=re.S | re.I)
    text = strip_templates(text)
    text = re.sub(r"\{\|.*?\|\}", " ", text, flags=re.S)
    text = re.sub(r"\[\[(?:Kategori|Dosya|File|Image|Resim)\s*:[^\]]*\]\]", " ", text, flags=re.I)
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[https?://[^\s\]]+\s+([^\]]+)\]", r"\1", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"^=+\s*(.*?)\s*=+\s*$", r"\1.", text, flags=re.M)
    text = re.sub(r"^[#:*;]+\s*", "", text, flags=re.M)
    text = text.replace("'''''", "").replace("'''", "").replace("''", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def split_sentences(text: str) -> list[str]:
    """Türkçe kısaltmaları ve '19. yüzyıl' gibi sıra sayılarını korur."""
    text = re.sub(r"\s*\n\s*", " ", text)
    # "19. yüzyıl" bir cümle sonu değil; geçici ayırıcı ile korunur.
    text = re.sub(
        r"(?<!\d)(\d{1,4})\.\s+(?=[a-zçğıöşü])",
        lambda match: match.group(1) + "\ue000",
        text,
    )
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜa-zçğıöşü0-9\"“])", text)
    sentences: list[str] = []
    buffer = ""
    for part in parts:
        part = part.strip()
        if not part:
            continue
        # İç içe wiki bağlantılarından kalan parçaları at; gerçek cümle
        # genellikle son `]]` öğesinden sonra başlar.
        if "]]" in part:
            part = part.rsplit("]]", 1)[-1].strip()
        if buffer:
            part = f"{buffer} {part}"
            buffer = ""
        tail = re.search(r"([A-Za-zÇĞİÖŞÜçğıöşü]+)\.$", part)
        if tail and tail.group(1).casefold() in {a.casefold() for a in ABBREVIATIONS}:
            buffer = part
            continue
        sentences.append(part)
    if buffer:
        sentences.append(buffer)
    return [sentence.replace("\ue000", ". ") for sentence in sentences]


def is_usable(sentence: str) -> bool:
    sentence = sentence.strip()
    if not 35 <= len(sentence) <= 480:
        return False
    if len(sentence.split()) < 5:
        return False
    if any(pattern.search(sentence) for pattern in SKIP_PATTERNS):
        return False
    # Alt başlık/resim alt yazısı artığı olan küçük harfle başlayan parçalar
    # okuma akışında cümle gibi görünür; çekirdek cümle olarak kullanılmasın.
    if not (sentence[0].isupper() or sentence[0].isdigit()):
        return False
    letters = sum(ch.isalpha() for ch in sentence)
    return letters / max(len(sentence), 1) >= 0.55


def normalized_key(sentence: str) -> str:
    text = "".join(
        ch.casefold()
        for ch in unicodedata.normalize("NFKD", sentence)
        if ch.isalnum()
    )
    return text


def informative_score(sentence: str) -> float:
    score = 0.0
    if re.search(r"\b(?:19|20)\d{2}\b|\bMÖ\s*\d+", sentence):
        score += 2.0
    if re.search(r"\b\d+\b", sentence):
        score += 0.5
    if re.search(r"\b(?:çünkü|dolayısıyla|sonuçda|sonuçta|ardından|sonrasında|öncesinde)\b", sentence, re.I):
        score += 1.0
    if re.search(r"[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}", sentence):
        score += 0.5
    return score


def select_sentences(raw: str, limit: int = 50) -> tuple[list[str], str | None]:
    """Kaynak metinden en bilgi taşıyan benzersiz cümleleri seçer."""
    cleaned = clean_wikitext(raw)
    candidates: list[str] = []
    seen: set[str] = set()
    for sentence in split_sentences(cleaned):
        sentence = re.sub(r"\s+", " ", sentence).strip()
        if not is_usable(sentence):
            continue
        key = normalized_key(sentence)
        if not key or key in seen:
            continue
        seen.add(key)
        candidates.append(sentence)

    if not candidates:
        return [], "Kaynak metinde doğrulanabilir cümle bulunamadı."

    # Önce bilgi yoğunluğu, sonra metin içindeki sıra.
    ranked = sorted(
        enumerate(candidates),
        key=lambda item: (-informative_score(item[1]), item[0]),
    )
    chosen = [sentence for _, sentence in ranked[:limit]]
    # Çekirdek cümle okuma akışında ilk gelen cümle olsun.
    chosen.sort(key=lambda sentence: candidates.index(sentence))
    note = None
    if len(chosen) < limit:
        note = f"Kaynak metinde doğrulanabilir benzersiz cümle sayısı {limit}'nin altında."
    return chosen, note


def license_for(timestamp: str | None) -> str:
    """Revizyon zamanına göre metin lisansını yerelde belirler."""
    if not timestamp:
        return "belirsiz"
    try:
        when = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError:
        return "belirsiz"
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return "CC-BY-SA-4.0" if when >= LICENSE_CUTOFF else "CC-BY-SA-3.0"


def slugify(title: str) -> str:
    """Şema uyumlu, Türkçe karakterleri sadeleştiren kimlik parçası."""
    replacements = {
        "ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
        "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c",
    }
    text = "".join(replacements.get(ch, ch) for ch in title)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()
    return text or "kayit"


def infer_span(sentences: list[str]) -> dict[str, str]:
    """Cümlelerde geçen yıllardan muhafazakâr bir aralık çıkarır."""
    years: list[int] = []
    for sentence in sentences[:25]:
        for match in re.finditer(r"(MÖ\s*)?\b(\d{3,4})\b", sentence):
            year = int(match.group(2))
            if match.group(1) and year <= 4000:
                years.append(-year)
            elif 1000 <= year <= datetime.now(timezone.utc).year:
                years.append(year)
    if not years:
        return {"begin": "bilinmiyor", "end": "bilinmiyor"}
    begin, end = min(years), max(years)

    def fmt(year: int) -> str:
        return f"MÖ {abs(year)}" if year < 0 else str(year)

    return {"begin": fmt(begin), "end": fmt(end)}


_PLACES = (
    "Türkiye", "Ankara", "İstanbul", "İzmir", "Anadolu", "Osmanlı", "Yunanistan",
    "Roma", "Atina", "Mısır", "Irak", "İran", "Fransa", "İngiltere", "Almanya",
    "Amerika Birleşik Devletleri", "Çin", "Hindistan", "Japonya", "Rusya",
    "Paris", "Londra", "Berlin", "Kahire", "Babil", "Mezopotamya", "Arabistan",
)


def infer_place(sentences: list[str]) -> str:
    head = " ".join(sentences[:5])
    for place in _PLACES:
        if re.search(rf"\b{re.escape(place)}\b", head, re.I):
            return place
    return "belirtilmedi"


def permalink(title: str, oldid: int | str) -> str:
    return f"https://tr.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}?oldid={oldid}"


def build_record(
    *,
    title: str,
    oldid: int | str,
    timestamp: str,
    wikitext: str,
    discipline: str,
    redirected_from: str | None,
    sentence_limit: int = 50,
    min_sentences: int = 12,
) -> tuple[dict[str, Any] | None, str | None]:
    """Tek sayfadan şema uyumlu kayıt üretir; yetersizse None döner."""
    sentences, note = select_sentences(wikitext, limit=sentence_limit)
    if len(sentences) < min_sentences:
        return None, "yeterli doğrulanabilir cümle yok"

    # Kavramsal disiplinlere film/dizi/çizgi roman gibi eser maddelerinin
    # girmesi, kategori alt ağaçlarında sık görülen bir sapmadır.
    if discipline != "edebiyat":
        head = " ".join(sentences[:4])
        if ENTERTAINMENT_WORK.search(head):
            return None, "eğlence eseri; disiplinle uyuşmuyor"

    license_value = license_for(timestamp)
    if license_value not in {"CC-BY-SA-3.0", "CC-BY-SA-4.0"}:
        return None, f"lisans doğrulanamadı: {license_value}"

    url = permalink(title, oldid)
    core = sentences[0][:400]
    attribution = (
        f"Bu yazıdaki bazı bilgiler [Vikipedi - {title}]({url}) sayfasından alınmış olup, "
        f"{license_value} lisansı altında paylaşılmıştır. "
        "Bu içerik değiştirilerek kullanılmıştır"
    )
    record: dict[str, Any] = {
        "id": slugify(title),
        "type": "E5_Event",
        "title": title,
        "time_span": infer_span(sentences),
        "actors": [],
        "place": infer_place(sentences),
        "discipline": discipline,
        "core_sentence": core,
        "detail_sentences": sentences,
        "detail_sentence_note": note or "",
        "references": [],
        "source_url": url,
        "license": license_value,
        "license_verified": True,
        "anonymized": False,
        "collected_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "language": "tr",
        "attribution_text": attribution,
        "wikipedia": {
            "article": title,
            "oldid": int(oldid) if str(oldid).isdigit() else oldid,
            "revision_timestamp": timestamp,
            "permalink": url,
            "redirected_from": redirected_from or title,
            "text_modified": True,
            "sources": [
                {
                    "article": title,
                    "oldid": int(oldid) if str(oldid).isdigit() else oldid,
                    "permalink": url,
                }
            ],
        },
    }
    return record, note
