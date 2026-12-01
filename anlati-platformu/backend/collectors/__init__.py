"""Dış kaynak toplayıcıları.

Tüm toplayıcılar BaseCollector'dan tüner ve --confirm bayrağı olmadan
veri çekmez. Belirsiz lisanslar approval-queue/, Türkçe olmayan kaynaklar
approval-queue/tr-disi/ altına yönlendirilir.
"""

from .base_collector import BaseCollector

__all__ = ["BaseCollector"]
