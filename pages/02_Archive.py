"""Archive page with searchable dataset history and quick load action."""

from datetime import datetime

import streamlit as st

from utils.app_handlers import bootstrap_api_from_env, render_dataset_uploader
from utils.data_utils import get_dataset_history


def _format_timestamp(timestamp: str) -> str:
    if not timestamp:
        return "Unknown"
    try:
        return datetime.fromisoformat(timestamp).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return timestamp


st.set_page_config(page_title="Archive", page_icon="📚", layout="wide")
bootstrap_api_from_env()

with st.sidebar:
    render_dataset_uploader(section_title="Upload Dataset")

st.title("📚 Archive")
st.markdown("Browse and recall past datasets")

datasets = get_dataset_history()
if not datasets:
    st.info("📂 No datasets in archive yet. Upload a dataset on the Home page to get started.")
else:
    query = st.text_input("🔍 Search datasets by filename, dataset ID, or gist", "").strip().lower()
    if query:
        datasets = [
            item
            for item in datasets
            if query in item.get("filename", "").lower()
            or query in item.get("dataset_id", "").lower()
            or query in item.get("gist", "").lower()
        ]

    if not datasets:
        st.warning("❌ No datasets match your search.")
    else:
        st.subheader(f"📊 {len(datasets)} Dataset(s)")
        for item in datasets:
            dataset_id = item.get("dataset_id", "Unknown")
            filename = item.get("filename", "Unknown")
            gist = item.get("gist", "No summary")
            time_str = _format_timestamp(item.get("timestamp", ""))

            col_left, col_right = st.columns([3, 1])
            with col_left:
                st.markdown(f"**{filename}**")
                st.caption(f"ID: `{dataset_id}`")
                st.write(f"📅 {time_str}")
                st.write(f"*{gist}*")
            with col_right:
                if st.button("📂 Load", key=f"archive_load_{dataset_id}", use_container_width=True):
                    st.session_state.active_dataset_id = dataset_id
                    st.success(f"✅ Dataset loaded: {dataset_id}")
                    st.switch_page("pages/01_Insight_Lab.py")
            st.divider()
