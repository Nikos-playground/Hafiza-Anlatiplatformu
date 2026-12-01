"""Hafıza servis API'sini LAN üzerinden erişilebilir başlatır (0.0.0.0:8001).

Kullanım: python -B backend/start_api.py
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("api.main:app", host="0.0.0.0", port=8001, log_level="info")
