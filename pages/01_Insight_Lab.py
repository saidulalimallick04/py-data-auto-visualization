"""Insight Lab page for reviewing metadata and saved datasets."""

import streamlit as st

from utils.data_utils import clear_metadata, load_cleaned_data, load_metadata, load_raw_data


def _unpack_result(result):
    """Handle both 2-item and 3-item helper return values."""
    if len(result) == 2:
        return result[0], True, result[1]
    if len(result) == 3:
        return result
    raise ValueError(f"Unexpected helper result shape: {len(result)}")


st.set_page_config(page_title="Insight Lab", page_icon="📊", layout="wide")

st.title("📊 Insight Lab")
st.markdown("AI-generated insights and visualizations for your dataset")

if "active_dataset_id" not in st.session_state or not st.session_state.active_dataset_id:
    st.warning("⚠️ No active dataset. Please upload a file on the Home page first.")
else:
    dataset_id = st.session_state.active_dataset_id
    st.info(f"📊 Active Dataset: `{dataset_id}`")

    col_left, col_right = st.columns([3, 1])
    with col_right:
        if st.button("🔄 Regenerate Analysis", use_container_width=True):
            success, error = clear_metadata(dataset_id)
            if success:
                st.success("✅ Metadata cleared. Re-run processing on the Home page.")
            else:
                st.error(f"Error: {error}")

    st.divider()

    metadata, load_success, load_error = _unpack_result(load_metadata(dataset_id))
    if load_success and metadata:
        st.markdown("### 📋 AI Gist")
        st.info(metadata.get("gist", "No description available"))

        st.markdown("### 💡 Key Insights")
        insights = metadata.get("key_insights", [])
        if insights:
            for index, insight in enumerate(insights, 1):
                st.markdown(f"{index}. {insight}")

        st.markdown("### 📊 Suggested Chart Types")
        suggested_charts = metadata.get("suggested_charts", [])
        if suggested_charts:
            for chart in suggested_charts[:3]:
                st.markdown(f"**{chart.get('title', chart.get('chart_type', 'Chart'))}**")
                st.caption(chart.get("description", ""))
        else:
            st.info("No chart suggestions available")

        st.markdown("### 🏷️ Column Descriptions")
        column_mappings = metadata.get("column_mappings", {})
        if column_mappings:
            for column, description in column_mappings.items():
                st.markdown(f"- **{column}**: {description}")
    else:
        st.warning(load_error or "No cached insights found.")

    st.divider()
    st.markdown("### 📑 Data Preview")

    df_cleaned, clean_success, clean_error = _unpack_result(load_cleaned_data(dataset_id))
    if clean_success and df_cleaned is not None:
        st.dataframe(df_cleaned.head(10), use_container_width=True)
    else:
        df_raw, raw_success, raw_error = _unpack_result(load_raw_data(dataset_id))
        if raw_success and df_raw is not None:
            st.dataframe(df_raw.head(10), use_container_width=True)
        else:
            st.error(clean_error or raw_error or "Could not load data preview")
