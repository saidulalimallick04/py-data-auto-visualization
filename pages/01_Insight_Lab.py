"""
Insight Lab - Page 1
Displays cached or live analysis of cleaned data
"""
import streamlit as st
import pandas as pd
from utils.data_utils import load_cleaned_data, load_metadata, clear_metadata, get_dataset_history

st.set_page_config(page_title="Insight Lab", page_icon="📊", layout="wide")

st.title("📊 Insight Lab")
st.markdown("Explore your data insights and visualizations")

# Session state init
if "active_dataset_id" not in st.session_state:
    st.session_state.active_dataset_id = None

# Sidebar: Select dataset
with st.sidebar:
    st.header("📁 Dataset Selection")
    
    if st.session_state.active_dataset_id:
        st.success(f"Active: `{st.session_state.active_dataset_id}`")
    else:
        st.info("No active dataset")
    
    if st.button("🔄 Reload from Home"):
        st.session_state.active_dataset_id = None
        st.rerun()

# Main content
if st.session_state.active_dataset_id is None:
    st.warning("⚠️ **No dataset selected.** Please go to the home page and upload a dataset first.")
else:
    dataset_id = st.session_state.active_dataset_id
    
    # Load metadata (cached)
    metadata, error = load_metadata(dataset_id)
    
    if error:
        st.error(f"❌ {error}")
    else:
        # Display Gist
        st.subheader("✨ AI Gist")
        st.write(metadata.get("gist", "No gist available"))
        
        st.divider()
        
        # Display Insights
        key_insights = metadata.get("key_insights", [])
        if key_insights:
            st.subheader("💡 Key Insights")
            for insight in key_insights:
                st.write(f"• {insight}")
        
        st.divider()
        
        # Chart suggestions
        suggested_charts = metadata.get("suggested_charts", [])
        if suggested_charts:
            st.subheader("📈 Suggested Visualizations")
            for i, chart in enumerate(suggested_charts, 1):
                col1, col2 = st.columns([1, 2])
                with col1:
                    st.write(f"**Chart {i}**")
                with col2:
                    st.write(f"*{chart.get('chart_type', 'Unknown')}*")
                st.caption(f"• X: {chart.get('x_column', 'N/A')} | Y: {chart.get('y_column', 'N/A')}")
                st.caption(f"• {chart.get('description', '')}")
        
        st.divider()
        
        # Regenerate button
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("🔄 Regenerate Analysis"):
                success, error = clear_metadata(dataset_id)
                if success:
                    st.success("✅ Metadata cleared. Re-run on home page to regenerate.")
                    st.session_state.active_dataset_id = None
                    st.rerun()
                else:
                    st.error(f"❌ {error}")
        
        st.divider()
        
        # Show cleaned data
        st.subheader("📋 Cleaned Dataset Preview")
        df_cleaned, error = load_cleaned_data(dataset_id)
        if error:
            st.error(f"❌ {error}")
        else:
            st.dataframe(df_cleaned, use_container_width=True)
            st.caption(f"Shape: {df_cleaned.shape} | Missing values: {df_cleaned.isnull().sum().sum()}")


st.title("🔬 Insight Lab")
st.markdown("AI-generated insights and visualizations for your dataset")

if "active_dataset_id" not in st.session_state or not st.session_state.active_dataset_id:
    st.warning("⚠️ No active dataset. Please upload a file on the Data Center page.")
else:
    dataset_id = st.session_state.active_dataset_id
    st.info(f"📊 Active Dataset: `{dataset_id}`")
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if st.button("🔄 Regenerate Analysis", use_container_width=True):
            # Clear metadata to force fresh Gemini call
            success, error_msg = clear_metadata(dataset_id)
            if success:
                st.success("✅ Metadata cleared. Refresh to regenerate insights.")
            else:
                st.error(f"Error: {error_msg}")
    
    # Try to load metadata (cached mode)
    st.divider()
    metadata, load_success, load_error = load_metadata(dataset_id)
    
    if load_success and metadata:
        st.markdown("### 📋 AI Gist")
        st.info(metadata.get("gist", "No description available"))
        
        st.markdown("### 💡 Key Insights")
        insights = metadata.get("key_insights", [])
        if insights:
            for i, insight in enumerate(insights, 1):
                st.markdown(f"{i}. {insight}")
        
        st.markdown("### 📊 Suggested Chart Types")
        suggested_charts = metadata.get("suggested_charts", [])
        if suggested_charts:
            for chart in suggested_charts[:3]:  # Show top 3 suggestions
                st.markdown(f"**{chart.get('title', 'Chart')}**")
                st.caption(chart.get('description', ''))
        else:
            st.info("No chart suggestions available")
        
        st.markdown("### 🏷️ Column Descriptions")
        column_mappings = metadata.get("column_mappings", {})
        if column_mappings:
            for col, desc in column_mappings.items():
                st.markdown(f"- **{col}**: {desc}")
    else:
        st.warning("No cached insights found. Please regenerate analysis or upload new data.")
    
    st.divider()
    
    st.markdown("### 📑 Data Preview")
    
    # Load cleaned data if available
    df_cleaned, clean_success, clean_error = load_cleaned_data(dataset_id)
    
    if clean_success:
        st.dataframe(df_cleaned.head(10), use_container_width=True)
    else:
        # Fall back to raw data
        df_raw, raw_success, raw_error = load_raw_data(dataset_id)
        if raw_success:
            st.dataframe(df_raw.head(10), use_container_width=True)
        else:
            st.error("Could not load data preview")
