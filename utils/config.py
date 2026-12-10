"""
Configuration module for DataMind AI.

Centralizes all application constants, paths, and default settings.
This makes it easy to modify behavior in one place without hunting
through the codebase.
"""

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent  # DataMind-AI root
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"

# Ensure required directories exist
DATA_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# File upload settings
# ---------------------------------------------------------------------------
SUPPORTED_EXTENSIONS = [".csv", ".xlsx", ".xls"]
MAX_FILE_SIZE_MB = 200
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

# ---------------------------------------------------------------------------
# Chart / visualization defaults
# ---------------------------------------------------------------------------
CHART_TEMPLATE = "plotly_dark"
CHART_HEIGHT = 420
CHART_COLOR_PALETTE = [
    "#14B8A6", "#38BDF8", "#A78BFA", "#F59E0B", "#F87171",
    "#22D3EE", "#C084FC", "#34D399", "#FB7185", "#FBBF24",
]

# ---------------------------------------------------------------------------
# EDA thresholds
# ---------------------------------------------------------------------------
MISSING_VALUE_THRESHOLD = 0.5  # Columns with >50% missing are flagged
CORRELATION_STRONG_THRESHOLD = 0.7
OUTLIER_IQR_MULTIPLIER = 1.5

# ---------------------------------------------------------------------------
# OpenRouter / AI settings
# ---------------------------------------------------------------------------
DEFAULT_OPENROUTER_MODEL = "openai/gpt-4o-mini"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
AI_TEMPERATURE = 0.3
AI_MAX_TOKENS = 1000