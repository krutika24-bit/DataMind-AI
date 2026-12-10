"""DataMind AI Streamlit application entry point."""

import importlib
from pathlib import Path

import streamlit as st

from ui.components import init_ui


_APP_DIR = Path(__file__).resolve().parent
_LOGO_PATH = str(_APP_DIR / "ui" / "logo.svg")
_FAVICON_PATH = str(_APP_DIR / "ui" / "favicon.svg")

st.set_page_config(
    page_title="DataMind AI",
    page_icon=_FAVICON_PATH,
    layout="wide",
    initial_sidebar_state="expanded",
)

_SESSION_DEFAULTS = {
    "df": None,
    "df_cleaned": None,
    "dataset_info": None,
    "active_page": "0_Home",
    "chat_history": [],
    "ai_chat_history": [],
    "uploaded_file_name": None,
    "light_mode": False,
}
for key, default in _SESSION_DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = default

init_ui("light" if st.session_state.light_mode else "dark")


def _page_renderer(module_name: str):
    def render_page() -> None:
        st.session_state.active_page = module_name
        module = importlib.import_module(f"pages.{module_name}")
        module.render()

    return render_page


_PAGE_DEFINITIONS = [
    ("0_Home", "Overview", ":material/dashboard:"),
    ("1_Dataset_Overview", "Dataset Explorer", ":material/table_view:"),
    ("2_Data_Cleaning", "Data Cleaning", ":material/cleaning_services:"),
    ("3_Exploratory_Analysis", "Exploratory Analysis", ":material/query_stats:"),
    ("4_AI_Data_Assistant", "AI Data Assistant", ":material/assistant:"),
    ("6_Business_Insights", "Auto Insights", ":material/insights:"),
    ("7_Predictive_Analytics", "Predictive Analytics", ":material/model_training:"),
    ("5_Insights_Report", "Reports & Export", ":material/description:"),
]
PAGE_OBJECTS = {
    module_name: st.Page(
        _page_renderer(module_name),
        title=title,
        icon=icon,
        url_path=title.lower().replace(" ", "-"),
        default=module_name == "0_Home",
    )
    for module_name, title, icon in _PAGE_DEFINITIONS
}

st.logo(_LOGO_PATH, icon_image=_LOGO_PATH, size="large")

page_groups = {
    "WORKSPACE": [
        PAGE_OBJECTS["0_Home"],
        PAGE_OBJECTS["1_Dataset_Overview"],
        PAGE_OBJECTS["2_Data_Cleaning"],
        PAGE_OBJECTS["3_Exploratory_Analysis"],
    ],
    "AI INTELLIGENCE": [
        PAGE_OBJECTS["4_AI_Data_Assistant"],
        PAGE_OBJECTS["6_Business_Insights"],
        PAGE_OBJECTS["7_Predictive_Analytics"],
    ],
    "REPORTING": [PAGE_OBJECTS["5_Insights_Report"]],
}
page = st.navigation(page_groups, position="sidebar")
page.run()

st.sidebar.markdown("---")
st.sidebar.toggle("Light mode", key="light_mode")
st.sidebar.markdown("---")
if st.session_state.df is not None:
    st.sidebar.markdown("**Dataset connected**")
    st.sidebar.caption(
        f"{st.session_state.df.shape[0]:,} rows · "
        f"{st.session_state.df.shape[1]:,} columns"
    )
    if st.session_state.uploaded_file_name:
        st.sidebar.caption(st.session_state.uploaded_file_name)
else:
    st.sidebar.caption("No dataset loaded")

st.sidebar.markdown("---")
st.sidebar.caption("CSV and Excel · 200 MB maximum")
st.sidebar.caption("AI analysis requires an OpenRouter key")
