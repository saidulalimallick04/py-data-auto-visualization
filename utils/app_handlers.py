"""UI and processing handlers for the Streamlit home page."""

import logging
import os

import streamlit as st

from utils.ai_engine import apply_ai_cleaning, get_gemini_engine, initialize_gemini
from utils.data_utils import (
    generate_dataset_id,
    ingest_file,
    save_cleaned_data,
    save_metadata,
    save_raw_data,
)

logger = logging.getLogger(__name__)


def _unpack_ingest_result(result):
    """Support both the 2-tuple and 4-tuple ingest helper signatures."""
    if len(result) == 2:
        return result[0], result[1]
    if len(result) == 4:
        df, _, success, error = result
        return (df, "") if success else (None, error)
    raise ValueError(f"Unexpected ingest_file result shape: {len(result)}")


def _unpack_save_result(result):
    """Support both old and new save helper signatures."""
    if len(result) == 2:
        return result
    if len(result) == 3:
        _, success, error = result
        return success, error
    raise ValueError(f"Unexpected save helper result shape: {len(result)}")

def bootstrap_api_from_env() -> None:
    """Attempt one-time API initialization from .env to avoid manual setup each run."""
    if st.session_state.env_bootstrap_done:
        return

    st.session_state.env_bootstrap_done = True
    env_api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if not env_api_key:
        return

    success, message = initialize_gemini(env_api_key)
    if success:
        st.session_state.api_key = env_api_key
        st.session_state.initialized = True
        logger.info("API initialized from .env")
    else:
        logger.warning(".env API key found but initialization failed: %s", message)


def setup_sidebar() -> None:
    """Sidebar controls for API setup, upload, and AI tuning."""
    with st.sidebar:
        st.header("Configuration")

        st.subheader("Gemini API")
        api_key = st.text_input(
            "API key",
            value=st.session_state.api_key or "",
            type="password",
            help="Get your key from Google AI Studio.",
        ).strip()

        if st.button("Initialize", use_container_width=True):
            if not api_key:
                st.error("Enter an API key first.")
            else:
                success, message = initialize_gemini(api_key)
                if success:
                    st.session_state.api_key = api_key
                    st.session_state.initialized = True
                    st.success("Gemini initialized.")
                else:
                    st.session_state.initialized = False
                    st.error(message)

        st.caption("Status: Active" if st.session_state.initialized else "Status: Inactive")

        st.subheader("Dataset")
        uploaded_file = st.file_uploader("Upload file", type=["csv", "xlsx", "xls", "json"])
        if st.button("Process file", type="primary", use_container_width=True):
            if uploaded_file is None:
                st.error("Choose a file first.")
            else:
                process_file(uploaded_file)


def process_file(uploaded_file) -> None:
    """Run ingestion, cleaning, insight generation, and persistence."""
    if not st.session_state.initialized:
        st.error("Gemini is not initialized. Set your API key first.")
        return

    engine = get_gemini_engine()
    if engine is None:
        st.error("Gemini engine not available. Re-initialize the API key.")
        return

    with st.spinner("Processing file..."):
        df_raw, error = _unpack_ingest_result(ingest_file(uploaded_file))
        if error:
            st.error(f"Ingestion failed: {error}")
            return

        st.session_state.current_df_raw = df_raw
        dataset_id = generate_dataset_id()
        st.session_state.active_dataset_id = dataset_id

        success, error = _unpack_save_result(save_raw_data(df_raw, dataset_id))
        if not success:
            st.error(f"Failed to save raw data: {error}")
            return

        cleaning_instructions, error = engine.generate_cleaning_instructions(df_raw)
        if error or cleaning_instructions is None:
            st.error(f"Failed to generate cleaning instructions: {error}")
            return

        df_cleaned, error = apply_ai_cleaning(df_raw, cleaning_instructions)
        if error or df_cleaned is None:
            st.error(f"Cleaning failed: {error}")
            return

        st.session_state.current_df_cleaned = df_cleaned

        success, error = _unpack_save_result(save_cleaned_data(df_cleaned, dataset_id))
        if not success:
            st.error(f"Failed to save cleaned data: {error}")
            return

        insights, error = engine.generate_insights(df_cleaned)
        if error or insights is None:
            st.error(f"Failed to generate insights: {error}")
            return

        metadata = {
            "dataset_id": dataset_id,
            "filename": uploaded_file.name,
            "shape_raw": df_raw.shape,
            "shape_cleaned": df_cleaned.shape,
            "gist": insights.get("gist", ""),
            "column_mappings": insights.get("column_mappings", {}),
            "suggested_charts": insights.get("suggested_charts", []),
            "key_insights": insights.get("key_insights", []),
            "cleaning_instructions": cleaning_instructions,
        }
        success, error = _unpack_save_result(save_metadata(dataset_id, metadata))
        if not success:
            st.error(f"Failed to save metadata: {error}")
            return

    st.success("Processing complete.")
    col_left, col_right = st.columns(2)
    with col_left:
        st.subheader("Dataset summary")
        st.write(f"ID: `{dataset_id}`")
        st.write(f"File: {uploaded_file.name}")
        st.write(f"Rows: {df_raw.shape[0]} -> {df_cleaned.shape[0]}")
        st.write(f"Columns: {df_raw.shape[1]}")
    with col_right:
        st.subheader("AI insight")
        st.write(insights.get("gist", "N/A"))

    tab_raw, tab_cleaned = st.tabs(["Raw", "Cleaned"])
    with tab_raw:
        st.dataframe(df_raw, use_container_width=True)
    with tab_cleaned:
        st.dataframe(df_cleaned, use_container_width=True)

    st.info("Next: open Insight Lab to review charts and detailed analysis.")
