"""Lisans doğrulama katmanı.

Kurallar rules.yaml dosyasındadır. Belirsiz/adil kullanım kayıtları onay
kuyruğuna yönlendirilir; otomatik yayın yapılmaz.
"""

from .scanner import scan_file
from .fsek_checker import check_fsek
from .queue_manager import list_records

__all__ = ["scan_file", "check_fsek", "list_records"]
