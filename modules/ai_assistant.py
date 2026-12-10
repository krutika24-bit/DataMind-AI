"""
AI Assistant Module

Wraps the OpenRouter API (OpenAI-compatible) to provide
natural-language data analysis capabilities. Works gracefully
when no API key is configured.

Security notes:
- API key is never logged or returned to the UI.
- The system prompt explicitly forbids the assistant from generating
  executable Python code or SQL commands.
"""

import logging
import os
from typing import Any, Dict, List, Optional

import streamlit as st
from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    OpenAI,
)

from utils.config import (
    DEFAULT_OPENROUTER_MODEL,
    OPENROUTER_BASE_URL,
    AI_TEMPERATURE,
    AI_MAX_TOKENS,
)

# Load environment variables from .env if present
load_dotenv()

logger = logging.getLogger(__name__)


class OpenRouterClient:
    """
    Client for interacting with the OpenRouter API via the OpenAI Python SDK.

    Provides a simple chat() method that sends messages and returns
    the assistant's response. Handles authentication and common errors.

    API key resolution order:
        1. Explicit api_key argument
        2. Streamlit secrets (st.secrets["OPENROUTER_API_KEY"])
        3. Environment variable (OPENROUTER_API_KEY)
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_OPENROUTER_MODEL,
        base_url: str = OPENROUTER_BASE_URL,
    ):
        """
        Initialize the OpenRouter client.

        Args:
            api_key: OpenRouter API key. If None, reads from secrets/env.
            model: Model identifier to use (read from config by default).
            base_url: API base URL (read from config by default).
        """
        self.api_key = api_key or self._load_api_key()
        self.model = model
        self.base_url = base_url.rstrip("/")
        self._client: Optional[OpenAI] = None

    def _load_api_key(self) -> Optional[str]:
        """Load API key from Streamlit secrets or environment variable.

        Never returns the key to the caller except for internal client use.
        """
        try:
            if hasattr(st, "secrets") and "OPENROUTER_API_KEY" in st.secrets:
                return st.secrets["OPENROUTER_API_KEY"]
        except Exception:
            pass
        return os.getenv("OPENROUTER_API_KEY")

    @property
    def client(self) -> OpenAI:
        """Lazy-initialize the OpenAI client pointed at OpenRouter."""
        if self._client is None:
            self._client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
            )
        return self._client

    def is_configured(self) -> bool:
        """
        Check if a valid API key is available.

        Returns:
            True if an API key is set and looks valid, False otherwise.
        """
        return bool(
            self.api_key
            and self.api_key.strip()
            and self.api_key != "your_openrouter_api_key_here"
        )

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = AI_TEMPERATURE,
        max_tokens: int = AI_MAX_TOKENS,
    ) -> str:
        """
        Send a chat completion request to OpenRouter via the OpenAI SDK.

        Args:
            messages: List of message dicts with "role" and "content".
            temperature: Sampling temperature (0.0 to 1.0).
            max_tokens: Maximum tokens in response.

        Returns:
            Assistant response text, or a user-safe error message string.
        """
        if not self.is_configured():
            return (
                "AI Assistant is not configured. "
                "Please add your OpenRouter API key to `.env` or "
                "`.streamlit/secrets.toml` and restart the app."
            )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or ""

        except AuthenticationError:
            logger.error("Invalid OpenRouter API key")
            return (
                "Error: Invalid OpenRouter API key. "
                "Please check your credentials in `.env` or Streamlit secrets."
            )
        except RateLimitError:
            logger.warning("OpenRouter rate limit exceeded")
            return "Error: Rate limit exceeded. Please try again later."
        except NotFoundError:
            logger.error(f"Model not found: {self.model}")
            return (
                f"Error: The model '{self.model}' was not found. "
                "Please verify the model name in your configuration."
            )
        except APIConnectionError as exc:
            logger.error(f"OpenRouter connection error: {exc}")
            return (
                "Error: Failed to connect to OpenRouter. "
                "Please check your internet connection and try again."
            )
        except APIError as exc:
            logger.error(f"OpenRouter API error: {exc}")
            return f"Error: OpenRouter API error. Please try again later."
        except Exception as exc:
            logger.error(f"Unexpected error in OpenRouterClient.chat: {exc}", exc_info=True)
            return "Error: An unexpected error occurred. Please try again later."


def build_system_prompt() -> str:
    """
    Build the system prompt that defines the AI assistant's persona.

    The prompt explicitly forbids generating executable code or SQL.

    Returns:
        System prompt string.
    """
    return (
        "You are DataMind AI, an expert data analyst assistant. "
        "You help users explore, understand, and gain insights from their datasets. "
        "You are given dataset metadata, column profiles, and summary statistics — "
        "NOT the raw dataset itself. "
        "Answer questions clearly, concisely, and in simple language. "
        "If you don't have enough information to answer, say so. "
        "Always provide actionable, data-driven recommendations. "
        "\n\n"
        "IMPORTANT SAFETY RULES: "
        "1. Never generate or suggest Python code, SQL queries, or any executable code. "
        "2. Never ask the user to run code. "
        "3. Only provide analysis based on the dataset context provided. "
        "4. If a question requires data not included in the context, say what is missing."
    )


def build_analysis_prompt(
    user_question: str,
    dataset_info: Dict[str, Any],
    column_profiles: List[Dict[str, Any]],
) -> List[Dict[str, str]]:
    """
    Build a prompt for asking the AI about a dataset.

    Only dataset metadata and column summaries are passed — never the raw data.

    Args:
        user_question: The user's natural-language question.
        dataset_info: Basic dataset info from data_profiler.get_basic_info().
        column_profiles: Per-column profiles from data_profiler.get_column_profiles().

    Returns:
        List of message dicts for the chat API.
    """
    col_summary_lines = []
    for p in column_profiles[:30]:
        line = (
            f"- {p['column']} ({p['dtype']}): "
            f"{p['non_null']} non-null, "
            f"{p['null_percentage']}% missing, "
            f"{p['unique_count']} unique values"
        )
        if "mean" in p:
            line += f", mean={p['mean']}, min={p['min']}, max={p['max']}"
        col_summary_lines.append(line)

    col_summary = "\n".join(col_summary_lines)

    system_prompt = build_system_prompt()
    user_prompt = (
        f"Dataset Overview:\n"
        f"- Rows: {dataset_info.get('rows', 'N/A')}\n"
        f"- Columns: {dataset_info.get('columns', 'N/A')}\n"
        f"- Memory: {dataset_info.get('memory_usage', 'N/A')}\n\n"
        f"Column Profiles (first {len(column_profiles[:30])} columns):\n{col_summary}\n\n"
        f"User Question: {user_question}\n\n"
        f"Please answer based on the dataset information provided above. "
        f"Use simple, plain language."
    )

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def build_insights_prompt(
    dataset_info: Dict[str, Any],
    correlation_insights: List[Dict[str, Any]],
    missing_info: str,
) -> List[Dict[str, str]]:
    """
    Build a prompt for generating business insights and recommendations.

    Args:
        dataset_info: Basic dataset info.
        correlation_insights: Strong correlation pairs from eda.get_correlation_insights().
        missing_info: Summary of missing values.

    Returns:
        List of message dicts for the chat API.
    """
    system_prompt = build_system_prompt()
    corr_text = ", ".join(
        f"{i['column_1']} ↔ {i['column_2']} (r={i['correlation']}, {i['direction']})"
        for i in correlation_insights[:10]
    ) if correlation_insights else "None found"

    user_prompt = (
        f"Based on the following dataset analysis, provide business insights and recommendations:\n\n"
        f"Dataset: {dataset_info.get('rows', 'N/A')} rows, {dataset_info.get('columns', 'N/A')} columns\n"
        f"Missing values summary: {missing_info}\n"
        f"Strong correlations: {corr_text}\n\n"
        f"Please provide:\n1. Key observations\n2. Potential business implications\n3. Recommended next steps\n"
        f"Use simple, plain language."
    )

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def test_connection() -> Dict[str, Any]:
    """
    Test the OpenRouter API connection with a simple question.

    Returns:
        Dict with 'success' (bool) and 'message' (str).
    """
    client = OpenRouterClient()
    if not client.is_configured():
        return {
            "success": False,
            "message": "OpenRouter API key not configured.",
        }

    test_messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Say 'API connection successful' in exactly those words."},
    ]

    try:
        response = client.chat(test_messages, temperature=0.0, max_tokens=20)
        if response.startswith("Error:"):
            return {"success": False, "message": response}
        return {"success": True, "message": response}
    except Exception as exc:
        logger.error(f"Connection test failed: {exc}", exc_info=True)
        return {"success": False, "message": f"Connection test failed: {str(exc)}"}


# ---------------------------------------------------------------------------
# Business Insights AI Functions
# ---------------------------------------------------------------------------
# These functions send computed statistical summaries to the OpenRouter AI
# model and return structured business insights. Statistical facts are kept
# separate from AI-generated interpretations.


def format_stats_for_ai(stats_summary: Dict[str, Any]) -> str:
    """
    Format the computed statistics summary into a readable text block for the AI.

    Only computed statistical facts are included — no interpretations,
    no invented numbers.

    Args:
        stats_summary: Output of compute_business_stats_summary().

    Returns:
        A text block of statistical facts suitable for inclusion in an AI prompt.
    """
    if not stats_summary.get("sufficient_data", False):
        return stats_summary.get("reason", "Insufficient data for analysis.")

    lines: List[str] = []

    info = stats_summary.get("dataset_info", {})
    lines.append("DATASET OVERVIEW (STATISTICAL FACTS):")
    lines.append(f"- Rows: {info.get('rows', 'N/A')}")
    lines.append(f"- Columns: {info.get('columns', 'N/A')}")
    lines.append(f"- Memory usage: {info.get('memory_usage', 'N/A')}")
    col_types = info.get("column_type_summary", {})
    lines.append(
        f"- Column types: {col_types.get('numeric', 0)} numeric, "
        f"{col_types.get('categorical', 0)} categorical, "
        f"{col_types.get('datetime', 0)} datetime, "
        f"{col_types.get('boolean', 0)} boolean"
    )
    lines.append("")

    patterns = stats_summary.get("patterns", {})
    lines.append("DATA PATTERNS (STATISTICAL FACTS):")
    num_dists = patterns.get("numeric_distributions", [])
    if num_dists:
        lines.append("- Numeric column distributions:")
        for d in num_dists[:10]:
            lines.append(
                f"  * {d['column']}: mean={d['mean']}, median={d['median']}, "
                f"min={d['min']}, max={d['max']}, std={d['std']}, "
                f"skewness={d['skewness']}, missing={d['missing']}"
            )
    cat_freqs = patterns.get("categorical_frequencies", [])
    if cat_freqs:
        lines.append("- Categorical column frequencies:")
        for c in cat_freqs[:10]:
            lines.append(
                f"  * {c['column']}: {c['unique_count']} unique values, "
                f"top='{c['top_value']}' ({c['top_count']} times, {c['top_percentage']}%)"
            )
    missing = patterns.get("missing_patterns", [])
    if missing:
        lines.append("- Missing value patterns:")
        for m in missing[:10]:
            lines.append(
                f"  * {m['column']}: {m['missing_count']} missing ({m['missing_percentage']}%)"
            )
    else:
        lines.append("- Missing values: None detected")
    const_cols = patterns.get("constant_columns", [])
    if const_cols:
        lines.append(f"- Constant columns (single unique value): {', '.join(const_cols)}")
    high_card = patterns.get("high_cardinality_columns", [])
    if high_card:
        lines.append("- High-cardinality categorical columns:")
        for h in high_card:
            lines.append(
                f"  * {h['column']}: {h['unique_count']} unique values "
                f"({h['percentage_of_rows']}% of rows)"
            )
    zero_neg = patterns.get("zero_or_negative_columns", [])
    if zero_neg:
        lines.append("- Columns with zeros or negatives:")
        for z in zero_neg:
            lines.append(
                f"  * {z['column']}: {z['zero_count']} zeros, {z['negative_count']} negatives"
            )
    lines.append("")

    lines.append(format_trends_for_ai(stats_summary))
    lines.append(format_unusual_for_ai(stats_summary))
    lines.append(format_correlations_for_ai(stats_summary))

    return "\n".join(lines)


def format_trends_for_ai(stats_summary: Dict[str, Any]) -> str:
    """Format trend statistics for the AI prompt."""
    trends = stats_summary.get("trends", {})
    lines: List[str] = []
    lines.append("TRENDS (STATISTICAL FACTS):")
    lines.append(f"- Datetime column detected: {trends.get('has_datetime', False)}")
    if trends.get("datetime_column"):
        lines.append(f"- Datetime column: {trends['datetime_column']}")
    time_trends = trends.get("time_trends", [])
    if time_trends:
        lines.append("- Time-based trends (first half vs second half):")
        for t in time_trends:
            lines.append(
                f"  * {t['column']}: {t['first_period_mean']} -> {t['second_period_mean']} "
                f"({t['change_percentage']}% change, {t['direction']})"
            )
    corr_trends = trends.get("correlation_trends", [])
    if corr_trends:
        lines.append("- Strong correlation-based trends (Spearman |r| >= 0.5):")
        for t in corr_trends[:10]:
            lines.append(
                f"  * {t['column_1']} <-> {t['column_2']}: r={t['spearman']} "
                f"({t['direction']}, {t['strength']})"
            )
    mono_cols = trends.get("monotonic_columns", [])
    if mono_cols:
        lines.append("- Monotonic trends over row order:")
        for m in mono_cols[:10]:
            lines.append(
                f"  * {m['column']}: {m['direction']} (r={m['trend_correlation']}, {m['strength']})"
            )
    if not time_trends and not corr_trends and not mono_cols:
        lines.append("- No significant trends detected.")
    lines.append("")
    return "\n".join(lines)


def format_unusual_for_ai(stats_summary: Dict[str, Any]) -> str:
    """Format unusual observations for the AI prompt."""
    unusual = stats_summary.get("unusual", {})
    lines: List[str] = []
    lines.append("UNUSUAL OBSERVATIONS (STATISTICAL FACTS):")
    lines.append(f"- Total outliers: {unusual.get('total_outliers', 0)}")
    outlier_cols = unusual.get("outliers", {})
    if outlier_cols:
        lines.append("- Columns with outliers:")
        for col, result in list(outlier_cols.items())[:10]:
            lines.append(
                f"  * {col}: {result['count']} outliers "
                f"(bounds: [{result['lower_bound']}, {result['upper_bound']}])"
            )
    high_missing = unusual.get("high_missing_columns", [])
    if high_missing:
        lines.append("- High-missing columns (>50%):")
        for h in high_missing:
            lines.append(f"  * {h['column']}: {h['missing_percentage']}% missing")
    low_var = unusual.get("low_variance_columns", [])
    if low_var:
        lines.append("- Low-variance numeric columns:")
        for l in low_var:
            lines.append(
                f"  * {l['column']}: mean={l['mean']}, CV={l['coefficient_of_variation']}"
            )
    extreme = unusual.get("extreme_values", [])
    if extreme:
        lines.append("- Extreme values (beyond 3x IQR):")
        for e in extreme:
            extremes_str = ", ".join(f"{k}={v}" for k, v in e["extremes"])
            lines.append(f"  * {e['column']}: {extremes_str}")
    if not outlier_cols and not high_missing and not low_var and not extreme:
        lines.append("- No unusual observations detected.")
    lines.append("")
    return "\n".join(lines)


def format_correlations_for_ai(stats_summary: Dict[str, Any]) -> str:
    """Format correlation statistics for the AI prompt."""
    correlations = stats_summary.get("correlations", {})
    lines: List[str] = []
    lines.append("CORRELATIONS (STATISTICAL FACTS):")
    strong_pos = correlations.get("strong_positive", [])
    strong_neg = correlations.get("strong_negative", [])
    moderate = correlations.get("moderate", [])
    if strong_pos:
        lines.append("- Strong positive correlations (r >= 0.7):")
        for c in strong_pos:
            lines.append(f"  * {c['column_1']} <-> {c['column_2']}: r={c['correlation']}")
    if strong_neg:
        lines.append("- Strong negative correlations (r <= -0.7):")
        for c in strong_neg:
            lines.append(f"  * {c['column_1']} <-> {c['column_2']}: r={c['correlation']}")
    if moderate:
        lines.append("- Moderate correlations (0.3 <= |r| < 0.7):")
        for c in moderate[:10]:
            lines.append(f"  * {c['column_1']} <-> {c['column_2']}: r={c['correlation']}")
    if not strong_pos and not strong_neg and not moderate:
        lines.append("- No significant correlations detected.")
    lines.append("")
    return "\n".join(lines)


def build_business_insights_prompt(stats_summary: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Build a prompt for generating business insights from computed statistics.

    The prompt explicitly separates STATISTICAL FACTS (computed from the data)
    from AI INTERPRETATION (the model's analysis). The model is instructed not
    to invent numbers or business findings.

    Args:
        stats_summary: Output of compute_business_stats_summary().

    Returns:
        List of message dicts for the chat API.
    """
    facts_text = format_stats_for_ai(stats_summary)

    system_prompt = (
        "You are DataMind AI, an expert business analyst. "
        "You are given STATISTICAL FACTS computed from a dataset. "
        "Your job is to provide business interpretations and recommendations "
        "based ONLY on those facts. "
        "\n\n"
        "RULES: "
        "1. Never invent numbers or statistics. Only reference values explicitly stated in the facts. "
        "2. Never generate Python code, SQL, or executable code. "
        "3. Clearly separate statistical facts from your AI-generated interpretations. "
        "4. If the facts do not support a conclusion, say so. "
        "5. Be specific: reference actual column names and values from the facts. "
        "6. Provide actionable, business-oriented recommendations."
    )

    user_prompt = (
        "Based on the following STATISTICAL FACTS computed from the dataset, "
        "provide business insights in these seven categories:\n\n"
        "1. Important Data Patterns\n"
        "2. Positive and Negative Trends\n"
        "3. Unusual Observations\n"
        "4. Important Correlations\n"
        "5. Business Opportunities\n"
        "6. Possible Risks\n"
        "7. Actionable Recommendations\n\n"
        "For each category, first list the relevant STATISTICAL FACTS (from the data below), "
        "then provide your AI INTERPRETATION (your business analysis). "
        "Clearly label each section as 'STATISTICAL FACTS' or 'AI INTERPRETATION'. "
        "Do not invent any numbers.\n\n"
        "STATISTICAL FACTS:\n"
        f"{facts_text}\n\n"
        "Please provide your analysis for all seven categories above."
    )

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def generate_business_insights(
    stats_summary: Dict[str, Any],
    regenerate: bool = False,
) -> Dict[str, Any]:
    """
    Generate AI-powered business insights from computed statistical facts.

    Sends the statistical summary to OpenRouter and returns a structured
    result with both the facts and the AI-generated interpretations.

    Args:
        stats_summary: Output of compute_business_stats_summary().
        regenerate: Whether this is a regeneration request (for logging).

    Returns:
        Dictionary with keys:
            - success: bool
            - sufficient_data: bool
            - reason: str (if insufficient data or error)
            - facts: str (formatted statistical facts)
            - ai_insights: str (AI-generated interpretations)
            - error: str (if an error occurred)
    """
    if not stats_summary.get("sufficient_data", False):
        return {
            "success": False,
            "sufficient_data": False,
            "reason": stats_summary.get("reason", "Insufficient data."),
            "facts": "",
            "ai_insights": "",
        }

    client = OpenRouterClient()
    if not client.is_configured():
        return {
            "success": False,
            "sufficient_data": True,
            "reason": "OpenRouter API key not configured.",
            "facts": format_stats_for_ai(stats_summary),
            "ai_insights": "",
        }

    messages = build_business_insights_prompt(stats_summary)
    try:
        response = client.chat(messages, temperature=0.3, max_tokens=2000)
        if response.startswith("Error:"):
            return {
                "success": False,
                "sufficient_data": True,
                "reason": response,
                "facts": format_stats_for_ai(stats_summary),
                "ai_insights": "",
            }
        return {
            "success": True,
            "sufficient_data": True,
            "reason": None,
            "facts": format_stats_for_ai(stats_summary),
            "ai_insights": response,
        }
    except Exception as exc:
        logger.error(f"Business insights generation failed: {exc}", exc_info=True)
        return {
            "success": False,
            "sufficient_data": True,
            "reason": f"Unexpected error: {str(exc)}",
            "facts": format_stats_for_ai(stats_summary),
            "ai_insights": "",
        }