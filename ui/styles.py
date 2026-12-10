"""Centralized DataMind AI theme and Streamlit component styling."""

import streamlit as st


CUSTOM_CSS = """
<style>
html, body, [class*="css"] {
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont,
                 "Segoe UI", sans-serif;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: var(--dm-bg);
    color: var(--dm-text);
}

[data-testid="stMainBlockContainer"] {
    max-width: 1440px;
    padding: 3.5rem clamp(1rem, 3vw, 2.75rem) 3rem;
}

header[data-testid="stHeader"] {
    background: color-mix(in srgb, var(--dm-bg) 94%, transparent);
    border-bottom: 1px solid var(--dm-border);
}

h1, h2, h3, h4 {
    color: var(--dm-text);
    letter-spacing: -0.025em;
}

h1 {
    font-size: clamp(1.7rem, 3vw, 2.15rem);
    line-height: 1.2;
    margin: 0.15rem 0 0.25rem;
}

h2, h3 {
    font-size: 1.1rem;
    font-weight: 650;
}

p, label, [data-testid="stMarkdownContainer"] {
    color: var(--dm-text);
}

[data-testid="stCaptionContainer"],
.stMarkdown small {
    color: var(--dm-muted);
}

section[data-testid="stSidebar"] {
    background: var(--dm-sidebar);
    border-right: 1px solid var(--dm-border);
    color: var(--dm-text);
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.1rem;
}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: var(--dm-muted);
}

[data-testid="stSidebarNav"] {
    padding: 0.4rem 0.55rem 0.8rem;
}

[data-testid="stSidebarNav"] a {
    min-height: 2.75rem;
    border-radius: 0.65rem;
    color: var(--dm-muted);
    transition: background-color 160ms ease, color 160ms ease, transform 160ms ease;
}

[data-testid="stSidebarNav"] a:hover {
    background: var(--dm-hover);
    color: var(--dm-text);
}

[data-testid="stSidebarNav"] a[aria-current="page"] {
    background: color-mix(in srgb, var(--dm-accent) 15%, transparent);
    color: var(--dm-text);
    border-left: 3px solid var(--dm-accent);
    font-weight: 650;
}

[data-testid="stSidebarNav"] a:focus-visible,
button:focus-visible,
a:focus-visible,
input:focus-visible,
textarea:focus-visible,
[role="combobox"]:focus-visible {
    outline: 2px solid var(--dm-teal) !important;
    outline-offset: 2px !important;
}

[data-testid="stMetric"] {
    height: 100%;
    background: var(--dm-card);
    border: 1px solid var(--dm-border);
    border-radius: 0.95rem;
    padding: 1.05rem 1.15rem;
    box-shadow: 0 8px 24px rgba(2, 8, 23, 0.12);
    transition: border-color 160ms ease, transform 160ms ease;
}

[data-testid="stMetric"]:hover {
    border-color: color-mix(in srgb, var(--dm-accent) 45%, var(--dm-border));
    transform: translateY(-2px);
}

[data-testid="stMetricLabel"] {
    color: var(--dm-muted);
    font-size: 0.82rem;
}

[data-testid="stMetricValue"] {
    color: var(--dm-text);
    font-size: clamp(1.35rem, 2.4vw, 1.9rem);
    font-weight: 650;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--dm-border);
    border-radius: 0.95rem;
    background: var(--dm-card);
}

.stButton > button,
.stDownloadButton > button {
    min-height: 2.55rem;
    border-radius: 0.65rem;
    border: 1px solid var(--dm-border);
    font-weight: 600;
    transition: background-color 160ms ease, border-color 160ms ease, transform 160ms ease;
}

.stButton > button[kind="primary"],
.stDownloadButton > button[kind="primary"] {
    background: var(--dm-accent);
    border-color: var(--dm-accent);
    color: #04221f;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: var(--dm-accent);
    color: #fff;
}

input, textarea, [data-baseweb="select"] > div {
    background-color: var(--dm-input);
    border-color: var(--dm-border);
}

[data-testid="stFileUploader"] section {
    background: color-mix(in srgb, var(--dm-accent) 5%, var(--dm-card));
    border: 1px dashed color-mix(in srgb, var(--dm-accent) 55%, var(--dm-border));
    border-radius: 0.95rem;
    padding: 1.2rem;
    transition: border-color 160ms ease, background-color 160ms ease;
}

[data-testid="stFileUploader"] section:hover {
    border-color: var(--dm-accent);
    background: color-mix(in srgb, var(--dm-accent) 9%, var(--dm-card));
}

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    border: 1px solid var(--dm-border);
    border-radius: 0.7rem;
    overflow: hidden;
}

[data-testid="stAlert"] {
    border-radius: 0.65rem;
}

[data-baseweb="tab-list"] {
    gap: 0.35rem;
    border-bottom: 1px solid var(--dm-border);
}

[data-baseweb="tab"] {
    color: var(--dm-muted);
}

[data-baseweb="tab"][aria-selected="true"] {
    color: var(--dm-text);
    border-bottom-color: var(--dm-accent);
}

[data-testid="stChatMessage"] {
    background: var(--dm-card);
    border: 1px solid var(--dm-border);
    border-radius: 0.8rem;
}

hr {
    border-color: var(--dm-border);
}

div[data-testid="stMarkdownContainer"] a {
    color: var(--dm-sky);
}

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding: 3.5rem 1rem 2rem;
    }

    [data-testid="stMetric"] {
        padding: 0.8rem;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        scroll-behavior: auto !important;
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
    }
}
</style>
"""


_THEMES = {
    "dark": {
        "color-scheme": "dark",
        "--dm-bg": "#0B1220",
        "--dm-sidebar": "#101827",
        "--dm-card": "#111C2E",
        "--dm-input": "#101827",
        "--dm-hover": "#1A2940",
        "--dm-accent": "#14B8A6",
        "--dm-sky": "#38BDF8",
        "--dm-violet": "#A78BFA",
        "--dm-teal": "#14B8A6",
        "--dm-text": "#F1F5F9",
        "--dm-muted": "#94A3B8",
        "--dm-border": "#263449",
    },
    "light": {
        "color-scheme": "light",
        "--dm-bg": "#F4F7FB",
        "--dm-sidebar": "#FFFFFF",
        "--dm-card": "#FFFFFF",
        "--dm-input": "#FFFFFF",
        "--dm-hover": "#EEF4F8",
        "--dm-accent": "#0F9F91",
        "--dm-sky": "#0284C7",
        "--dm-violet": "#7C3AED",
        "--dm-teal": "#0F9F91",
        "--dm-text": "#142033",
        "--dm-muted": "#64748B",
        "--dm-border": "#D8E2EF",
    },
}


def inject_custom_css(theme: str = "dark") -> None:
    """Apply the shared theme without interpolating user-controlled content."""
    variables = _THEMES.get(theme, _THEMES["dark"])
    theme_css = ":root {" + ";".join(
        f"{name}: {value}" for name, value in variables.items()
    ) + ";}"
    st.markdown(f"<style>{theme_css}</style>{CUSTOM_CSS}", unsafe_allow_html=True)
