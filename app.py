"""AutoVisual AI - streamlined Streamlit home app."""

import logging
import os
import streamlit as st
from dotenv import load_dotenv
from utils.app_handlers import bootstrap_api_from_env, render_configuration_panel, setup_sidebar


load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="AutoVisual AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def init_session_state() -> None:
    """Initialize all session keys in one place."""
    defaults = {
        "initialized": False,
        "api_key": None,
        "active_dataset_id": None,
        "current_df_raw": None,
        "current_df_cleaned": None,
        "selected_model": os.getenv("DEFAULT_MODEL", "gemini-2.5-flash-lite"),
        "temperature": float(os.getenv("TEMPERATURE", "0.7")),
        "max_tokens": int(os.getenv("MAX_TOKENS", "2048")),
        "env_bootstrap_done": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def main() -> None:
    pages = []

    if hasattr(st, "Page") and hasattr(st, "navigation"):
        pages = [
            st.Page(render_home, title="Home", icon="🏠", default=True),
            st.Page("pages/01_Insight_Lab.py", title="Insight Lab", icon="📊", url_path="/insight-lab"),
            st.Page("pages/02_Archive.py", title="Archive", icon="📚", url_path="/archive"),
        ]
        navigation = st.navigation(pages)
        navigation.run()
        return

    # Backward-compatible fallback for older Streamlit versions.
    render_home()


def render_home() -> None:
    init_session_state()
    bootstrap_api_from_env()
    setup_sidebar()

    st.title("AutoVisual AI")
    st.caption("Upload a dataset, clean it with AI, and review insights.")

    tab_overview, tab_configuration = st.tabs(["Home", "Configuration"])

    with tab_overview:
        if st.session_state.initialized:
            st.success("System ready. Use the sidebar to process a dataset.")
        else:
            st.warning("API key is required. Configure it in Tab 2.")

        st.markdown("### Quick flow")
        st.markdown("1. Configure API in Tab 2")
        st.markdown("2. Upload a dataset from sidebar")
        st.markdown("3. Process and open Insight Lab")

    with tab_configuration:
        render_configuration_panel()


if __name__ == "__main__":
    main()

