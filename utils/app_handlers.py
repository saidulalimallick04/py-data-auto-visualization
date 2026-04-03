"""UI and processing handlers for the Streamlit home page."""

import logging
import os
import streamlit as st
from utils.ai_engine import apply_ai_cleaning, get_gemini_engine, initialize_gemini
from utils.data_utils import (
    generate_dataset_id,
    get_dataset_history,
    ingest_file,
    save_cleaned_data,
    save_metadata,
    save_raw_data,
)

logger = logging.getLogger(__name__)


def ensure_app_session_state() -> None:
    """Initialize keys required for processing, regardless of entry page."""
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
    """Ensure Gemini engine and session state stay consistent across all pages."""
    ensure_app_session_state()

    # If engine is already alive, keep state in sync and stop.
    if get_gemini_engine() is not None:
        st.session_state.initialized = True
        return

    # Try session key first, then .env key.
    candidate_key = (st.session_state.api_key or os.getenv("GEMINI_API_KEY") or "").strip()
    if not candidate_key:
        st.session_state.initialized = False
        return

    success, message = initialize_gemini(candidate_key)
    st.session_state.env_bootstrap_done = True

    if success:
        st.session_state.api_key = candidate_key
        st.session_state.initialized = True
        logger.info("API initialized from session/env key")
    else:
        st.session_state.initialized = False
        logger.warning(".env API key found but initialization failed: %s", message)


def render_configuration_panel() -> None:
    """Render API configuration controls for use in main page content."""
    st.subheader("Gemini API")
    api_key = st.text_input(
        "API key",
        value=st.session_state.api_key or "",
        type="password",
        help="Get your key from Google AI Studio.",
    ).strip()

    if st.button("Initialize", width="stretch"):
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


def setup_sidebar() -> None:
    """Sidebar controls for dataset upload and processing."""
    with st.sidebar:
        render_dataset_uploader(section_title="Dataset")


def render_dataset_uploader(section_title: str = "Dataset") -> None:
    """Render dataset upload + process controls."""
    ensure_app_session_state()

    st.subheader(section_title)
    uploaded_file = st.file_uploader("Upload file", type=["csv", "xlsx", "xls", "json"])
    if st.button("Process file", type="primary", width="stretch"):
        if uploaded_file is None:
            st.error("Choose a file first.")
        else:
            existing_files = {
                str(item.get("filename", "")).strip().lower()
                for item in get_dataset_history()
                if item.get("filename")
            }
            if uploaded_file.name.strip().lower() in existing_files:
                st.warning(
                    "This filename already exists in archive. Rename the file before uploading again."
                )
                return

            process_file(uploaded_file)


def process_file(uploaded_file) -> None:
    """Run ingestion, cleaning, insight generation, and persistence."""
    if not st.session_state.initialized:
        st.error("Gemini is not initialized. Set your API key first.")
        return

    engine = get_gemini_engine()
    if engine is None:
        # Recover engine if state says initialized but singleton is missing.
        recovery_key = (st.session_state.api_key or os.getenv("GEMINI_API_KEY") or "").strip()
        if recovery_key:
            success, message = initialize_gemini(recovery_key)
            if success:
                engine = get_gemini_engine()
                st.session_state.initialized = engine is not None
            else:
                st.session_state.initialized = False
                st.error(message)
                return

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

        dataset_name, name_error = engine.generate_dataset_name(df_cleaned, uploaded_file.name)
        if name_error or not dataset_name:
            dataset_name = uploaded_file.name.rsplit(".", 1)[0].replace("_", " ").strip().title()

        metadata = {
            "dataset_id": dataset_id,
            "filename": uploaded_file.name,
            "dataset_name": dataset_name,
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
        st.write(f"Name: **{dataset_name}**")
        st.write(f"ID: `{dataset_id}`")
        st.write(f"File: {uploaded_file.name}")
        st.write(f"Rows: {df_raw.shape[0]} -> {df_cleaned.shape[0]}")
        st.write(f"Columns: {df_raw.shape[1]}")
    with col_right:
        st.subheader("AI insight")
        st.write(insights.get("gist", "N/A"))
        
    st.info("Next: open Insight Lab to review charts and detailed analysis.")
