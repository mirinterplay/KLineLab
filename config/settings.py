"""Project settings for KLineLab.

Use environment variables first, then fallback defaults.
"""

from __future__ import annotations

import os


# KLineDB API base URL, e.g. "http://127.0.0.1:8000"
KLINE_DB_API_BASE_URL = os.getenv("KLINE_DB_API_BASE_URL", "http://127.0.0.1:8000")

# Optional token/bearer key.
KLINE_DB_API_TOKEN = os.getenv("KLINE_DB_API_TOKEN", "")

# HTTP timeout in seconds.
KLINE_DB_API_TIMEOUT = float(os.getenv("KLINE_DB_API_TIMEOUT", "10"))

# In-memory cache TTL (seconds).
KLINE_LAB_CACHE_TTL = int(os.getenv("KLINE_LAB_CACHE_TTL", "60"))
