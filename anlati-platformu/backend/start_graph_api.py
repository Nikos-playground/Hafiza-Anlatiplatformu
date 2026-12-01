"""Graf API'sini LAN üzerinden erişilebilir başlatır (0.0.0.0:8000).

Kullanım: python -B backend/start_graph_api.py
"""

import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND))

from timeline.graph_api import run_server  # noqa: E402

if __name__ == "__main__":
    run_server(host="0.0.0.0", port=8000)
