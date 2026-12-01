"""Servis katmanı istek/yanıt şemaları.

Giriş doğrulaması Pydantic ile yapılır. IP adresi, kullanıcı adı gibi
kimliklendirici alanlar şemada yer almaz (KVKK: veri minimizasyonu).
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator

SUGGESTION_TYPES = ("duzeltme", "yeni-kayit", "kaynak", "erisimlilik", "diger")
ROLES = ("katkici", "editor", "denetci")
COMPLAINT_TYPES = ("telif", "atif-eksik", "lisans-uyumsuzlugu", "diger")
POPULARITY_EVENTS = ("view", "open", "listen")


class FeedbackIn(BaseModel):
    """Anonim geri bildirim. 1–5 ölçekleri ve açık rıza zorunludur."""

    model_config = ConfigDict(extra="forbid")

    clarity: int = Field(ge=1, le=5, description="Anlaşılırlık derecesi (1-5)")
    progressive_access: int = Field(ge=1, le=5, description="Kademeli erişim deneyimi (1-5)")
    comment: str = Field(default="", max_length=2000, description="Açık uçlu yorum")
    consent: bool = Field(description="Anonim kayıt için açık rıza")
    page: str = Field(default="/", max_length=120, description="Geri bildirimin verildiği sayfa")

    @field_validator("comment")
    @classmethod
    def clean_comment(cls, value: str) -> str:
        return value.strip()

    @field_validator("page")
    @classmethod
    def clean_page(cls, value: str) -> str:
        return value.strip() or "/"

    @field_validator("consent")
    @classmethod
    def consent_must_be_true(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError("Anonim kayıt için açık rıza zorunludur")
        return value


class FeedbackOut(BaseModel):
    """Geri bildirim kaydının karşılığı (oluşturulan rapor yolu dahil)."""

    id: str
    status: str
    report: str


class SuggestionIn(BaseModel):
    """Onay kuyruğuna düşen anonim katkı önerisi."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=3, max_length=120)
    suggestion_type: str = Field(default="diger")
    summary: str = Field(min_length=10, max_length=3000)
    related_record_id: str | None = Field(default=None, max_length=120)
    role: str = Field(default="katkici")
    consent: bool = Field(description="Anonim saklama rızası")
    page: str = Field(default="/", max_length=120)

    @field_validator("title", "summary", "page")
    @classmethod
    def clean_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("related_record_id")
    @classmethod
    def clean_optional(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("suggestion_type")
    @classmethod
    def check_type(cls, value: str) -> str:
        candidate = value.strip().lower()
        if candidate not in SUGGESTION_TYPES:
            raise ValueError(f"suggestion_type şunlardan biri olmalı: {', '.join(SUGGESTION_TYPES)}")
        return candidate

    @field_validator("role")
    @classmethod
    def check_role(cls, value: str) -> str:
        candidate = value.strip().lower()
        if candidate not in ROLES:
            raise ValueError(f"role şunlardan biri olmalı: {', '.join(ROLES)}")
        return candidate

    @field_validator("consent")
    @classmethod
    def consent_true(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError("Anonim kayıt için açık rıza zorunludur")
        return value


class SuggestionOut(BaseModel):
    id: str
    status: str
    queue_path: str


class ComplaintIn(BaseModel):
    """Telif/atıf şikayeti; onay kuyruğuna düşer, otomatik karar vermez."""

    model_config = ConfigDict(extra="forbid")

    complainant_name: str = Field(min_length=2, max_length=120)
    complainant_email: str = Field(min_length=5, max_length=200)
    relation: str = Field(default="hak-sahibi", max_length=80)
    target: str = Field(min_length=3, max_length=300, description="Kayıt ID veya URL")
    complaint_type: str = Field(default="telif")
    description: str = Field(min_length=20, max_length=4000)
    original_work_url: str | None = Field(default=None, max_length=500)
    good_faith: bool
    authority: bool
    consent: bool

    @field_validator("complainant_name", "complainant_email", "relation", "target", "description")
    @classmethod
    def clean_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("original_work_url")
    @classmethod
    def clean_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("complaint_type")
    @classmethod
    def check_type(cls, value: str) -> str:
        candidate = value.strip().lower()
        if candidate not in COMPLAINT_TYPES:
            raise ValueError(f"complaint_type şunlardan biri olmalı: {', '.join(COMPLAINT_TYPES)}")
        return candidate

    @field_validator("good_faith", "authority", "consent")
    @classmethod
    def must_be_true(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError("Bu beyan zorunludur")
        return value


class ComplaintOut(BaseModel):
    id: str
    status: str
    queue_path: str


class PopularityIn(BaseModel):
    """Anonim popülerlik olayı.

    Veri minimizasyonu: yalnızca kayıt kimliği, olay türü, rastgele kurulum
    kimliği ve saat hassasiyetinde zaman dilimi kabul edilir. Arama metni,
    IP, kullanıcı/kimlik/canlı konum alanları şemada yer almaz; `extra=forbid`
    ile fazla alanlar reddedilir.
    """

    model_config = ConfigDict(extra="forbid")

    record_id: str = Field(pattern=r"^[a-z0-9-]{1,120}$")
    event: str
    installation_id: str = Field(
        pattern=r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$"
    )
    time_bucket: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}T\d{2}$")

    @field_validator("event")
    @classmethod
    def check_event(cls, value: str) -> str:
        candidate = value.strip().lower()
        if candidate not in POPULARITY_EVENTS:
            raise ValueError(f"event şunlardan biri olmalı: {', '.join(POPULARITY_EVENTS)}")
        return candidate

    @field_validator("time_bucket")
    @classmethod
    def check_bucket(cls, value: str) -> str:
        from datetime import datetime

        try:
            datetime.strptime(value, "%Y-%m-%dT%H")
        except ValueError as exc:
            raise ValueError("time_bucket YYYY-AA-GGTSS biçiminde olmalı") from exc
        return value


class PopularityOut(BaseModel):
    status: str
    recorded: bool


class TTSIn(BaseModel):
    """Sesli okuma isteği. Metin boş olamaz; uzun metinler kısaltılır."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=20000)
    page: str = Field(default="/", max_length=120)

    @field_validator("text", "page")
    @classmethod
    def clean(cls, value: str) -> str:
        return value.strip()
