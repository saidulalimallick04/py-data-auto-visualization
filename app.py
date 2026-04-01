"""
AutoVisual AI - Streamlit Main App
Home page with sidebar for API key and file upload
"""
import streamlit as st
import pandas as pd
import logging
from utils.data_utils import (
    generate_dataset_id, ingest_file, save_raw_data, 
    load_cleaned_data, save_cleaned_data, save_metadata
)
from utils.ai_engine import (
    initialize_gemini, get_gemini_engine, 
    is_gemini_initialized, apply_ai_cleaning
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="AutoVisual AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "initialized" not in st.session_state:
    st.session_state.initialized = False
    st.session_state.api_key = None
    st.session_state.active_dataset_id = None
    st.session_state.current_df_raw = None
    st.session_state.current_df_cleaned = None


def setup_sidebar():
    """Setup sidebar with API key and file upload"""
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key input
        st.subheader("Gemini API Key")
        api_key = st.text_input(
            "Enter your Google Generative AI API key",
            type="password",
            key="api_key_input"
        )
        
        if api_key:
            if st.button("🔑 Initialize Gemini"):
                success, error_msg = initialize_gemini(api_key)
                if success:
                    st.session_state.initialized = True
                    st.session_state.api_key = api_key
                    st.success("✅ Gemini initialized successfully!")
                else:
                    st.error(f"❌ Initialization failed: {error_msg}")
        
        # Status
        if st.session_state.initialized:
            st.success("✅ Gemini Ready")
        else:
            st.warning("⚠️ Gemini not initialized")
        
        st.divider()
        
        # File upload
        st.subheader("📁 Upload Dataset")
        uploaded_file = st.file_uploader(
            "Choose a file (CSV, Excel, or JSON)",
            type=["csv", "xlsx", "xls", "json"]
        )
        
        if uploaded_file:
            if st.button("📤 Process File"):
                process_file(uploaded_file)


def process_file(uploaded_file):
    """
    Process uploaded file: ingest, save raw, apply AI cleaning, save metadata
    """
    if not st.session_state.initialized:
        st.error("❌ Gemini is not initialized. Please set up the API key first.")
        return
    
    with st.spinner("Processing file..."):
        # Step 1: Ingest
        st.info("📥 Ingesting file...")
        df_raw, error = ingest_file(uploaded_file)
        
        if error:
            st.error(f"❌ Ingestion failed: {error}")
            return
        
        st.session_state.current_df_raw = df_raw
        
        # Step 2: Generate dataset ID and save raw
        dataset_id = generate_dataset_id()
        st.session_state.active_dataset_id = dataset_id
        
        success, error = save_raw_data(df_raw, dataset_id)
        if not success:
            st.error(f"❌ Failed to save raw data: {error}")
            return
        
        st.success(f"✅ Raw data saved (Dataset ID: `{dataset_id}`)")
        
        # Step 3: Request cleaning instructions from Gemini
        st.info("🤖 Generating cleaning instructions...")
        engine = get_gemini_engine()
        
        try:
            cleaning_instructions, error = engine.generate_cleaning_instructions(df_raw)
            
            if error or cleaning_instructions is None:
                st.error(f"❌ Failed to get cleaning instructions: {error}")
                return
            
            st.success("✅ Cleaning instructions received")
            
            # Step 4: Apply AI cleaning
            st.info("🧹 Applying AI cleaning...")
            df_cleaned, error = apply_ai_cleaning(df_raw, cleaning_instructions)
            
            if error or df_cleaned is None:
                st.error(f"❌ Cleaning failed: {error}")
                return
            
            st.session_state.current_df_cleaned = df_cleaned
            
            # Step 5: Save cleaned data
            success, error = save_cleaned_data(df_cleaned, dataset_id)
            if not success:
                st.error(f"❌ Failed to save cleaned data: {error}")
                return
            
            st.success("✅ Cleaned data saved")
            
            # Step 6: Generate insights and chart suggestions
            st.info("📊 Generating insights and chart suggestions...")
            insights, error = engine.generate_insights(df_cleaned)
            
            if error or insights is None:
                st.error(f"❌ Failed to generate insights: {error}")
                return
            
            st.success("✅ Insights generated")
            
            # Step 7: Save metadata
            metadata = {
                "dataset_id": dataset_id,
                "filename": uploaded_file.name,
                "shape_raw": df_raw.shape,
                "shape_cleaned": df_cleaned.shape,
                "gist": insights.get("gist", ""),
                "column_mappings": insights.get("column_mappings", {}),
                "suggested_charts": insights.get("suggested_charts", []),
                "key_insights": insights.get("key_insights", []),
                "cleaning_instructions": cleaning_instructions
            }
            
            success, error = save_metadata(dataset_id, metadata)
            if not success:
                st.error(f"❌ Failed to save metadata: {error}")
                return
            
            st.success("✅ Metadata saved")
            
            # Step 8: Show preview
            st.divider()
            st.success("✅ Processing Complete!")
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("📊 Dataset Summary")
                st.write(f"**ID:** `{dataset_id}`")
                st.write(f"**File:** {uploaded_file.name}")
                st.write(f"**Rows (Raw/Cleaned):** {df_raw.shape[0]} → {df_cleaned.shape[0]}")
                st.write(f"**Columns:** {df_raw.shape[1]}")
            
            with col2:
                st.subheader("✨ AI Insights")
                st.write(insights.get("gist", "N/A"))
            
            # Show comparison
            st.divider()
            st.subheader("🔍 Raw vs. Cleaned Comparison")
            
            tab_raw, tab_cleaned = st.tabs(["Raw Data", "Cleaned Data"])
            
            with tab_raw:
                st.dataframe(df_raw, use_container_width=True)
                st.caption(f"Shape: {df_raw.shape} | Missing values: {df_raw.isnull().sum().sum()}")
            
            with tab_cleaned:
                st.dataframe(df_cleaned, use_container_width=True)
                st.caption(f"Shape: {df_cleaned.shape} | Missing values: {df_cleaned.isnull().sum().sum()}")
            
            # Next steps
            st.divider()
            st.info(
                "📍 **Next Step:** Go to the **Insight Lab** (📊 page) to view your analysis and visualizations."
            )
        
        except Exception as e:
            st.error(f"❌ Unexpected error: {str(e)}")
            logger.error(f"Processing error: {e}", exc_info=True)


def main():
    """Main app"""
    st.title("📊 AutoVisual AI")
    st.markdown("**Automated Data Visualization with AI-Powered Insights**")
    
    # Setup sidebar
    setup_sidebar()
    
    # Main content
    st.header("🚀 Welcome to AutoVisual AI")
    
    st.markdown("""
    ### How it works:
    1. **Configure** your Gemini API key in the sidebar
    2. **Upload** your dataset (CSV, Excel, or JSON)
    3. **AI Processing**: The system will:
       - Clean and standardize your data
       - Generate insights and summaries
       - Suggest optimal visualizations
    4. **Explore** your data in the Insight Lab
    5. **Archive** past analyses for quick access
    
    ### Features:
    - 🤖 **AI-Powered Cleaning** - Automatic data quality improvements using Gemini
    - 📊 **Smart Visualizations** - Chart suggestions based on your data
    - 💾 **Caching** - Metadata cached to avoid repeated API calls
    - 🔄 **Regenerate** - Refresh analysis anytime
    - 📈 **History** - Quick access to past analyses
    
    ### Getting Started:
    1. Get a free Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
    2. Paste it in the sidebar
    3. Click "Initialize Gemini"
    4. Upload your dataset!
    """)
    
    st.divider()
    
    # Info box
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**Step 1:** Configure API Key")
    with col2:
        st.info("**Step 2:** Upload Dataset")
    with col3:
        st.info("**Step 3:** View in Insight Lab")


if __name__ == "__main__":
    main()

st.sidebar.markdown("### 🔑 Google Gemini API Key")
api_key_input = st.sidebar.text_input(
    "Enter your API key:",
    type="password",
    value=st.session_state.api_key if st.session_state.api_key else "",
    placeholder="Load from environment or enter manually"
)

if api_key_input and api_key_input != st.session_state.api_key:
    st.session_state.api_key = api_key_input
    success, error_msg = initialize_gemini(api_key_input)
    
    if success:
        st.session_state.gemini_initialized = True
        st.sidebar.success("✅ Gemini API initialized!")
    else:
        st.session_state.gemini_initialized = False
        st.sidebar.error(f"❌ Initialization failed: {error_msg}")

# Display current initialization status
if st.session_state.gemini_initialized:
    st.sidebar.info("✅ Gemini API is active")
else:
    st.sidebar.warning("⚠️ Gemini API not initialized. Enter your API key above.")

st.sidebar.divider()

# File upload section
st.sidebar.markdown("### 📁 Upload Dataset")
uploaded_file = st.sidebar.file_uploader(
    "Choose a file (CSV, Excel, JSON):",
    type=["csv", "xlsx", "xls", "json"],
    key="file_uploader"
)

if uploaded_file is not None:
    # Process uploaded file
    st.sidebar.markdown(f"**Uploaded:** {uploaded_file.name}")
    
    if st.sidebar.button("📤 Process File", use_container_width=True):
        if not st.session_state.gemini_initialized:
            st.sidebar.error("Please initialize Gemini API first!")
        else:
            with st.spinner("Processing file..."):
                # Step 1: Ingest file
                df, file_ext, success, error_msg = ingest_file(uploaded_file)
                
                if not success:
                    st.sidebar.error(f"Error: {error_msg}")
                else:
                    progress_bar = st.sidebar.progress(0)
                    
                    # Generate dataset ID
                    dataset_id = generate_dataset_id()
                    st.sidebar.info(f"📋 Dataset ID: {dataset_id}")
                    
                    # Step 2: Save raw data
                    progress_bar.progress(20)
                    file_path, save_success, save_error = save_raw_data(df, dataset_id)
                    
                    if not save_success:
                        st.sidebar.error(f"Error saving raw data: {save_error}")
                    else:
                        st.sidebar.success("✅ Raw data saved")
                        
                        # Step 3: Get cleaning instructions from Gemini
                        progress_bar.progress(40)
                        gemini_engine = get_gemini_engine()
                        
                        cleaning_instructions, error_msg = gemini_engine.generate_cleaning_instructions(df)
                        
                        if error_msg:
                            st.sidebar.warning(f"⚠️ Cleaning analysis: {error_msg}")
                            df_cleaned = df.copy()
                        else:
                            # Step 4: Apply cleaning
                            progress_bar.progress(60)
                            df_cleaned, clean_error = apply_ai_cleaning(df, cleaning_instructions)
                            
                            if clean_error:
                                st.sidebar.warning(f"⚠️ Cleaning: {clean_error}")
                                df_cleaned = df.copy()
                            else:
                                st.sidebar.success("✅ Data cleaned")
                        
                        # Step 5: Save cleaned data
                        progress_bar.progress(70)
                        file_path_clean, save_clean_success, save_clean_error = save_cleaned_data(df_cleaned, dataset_id)
                        
                        if not save_clean_success:
                            st.sidebar.warning(f"⚠️ Error saving cleaned data: {save_clean_error}")
                        else:
                            st.sidebar.success("✅ Cleaned data saved")
                        
                        # Step 6: Generate insights
                        progress_bar.progress(80)
                        insights, insight_error = gemini_engine.generate_insights(df_cleaned)
                        
                        if insight_error:
                            st.sidebar.warning(f"⚠️ Insight generation: {insight_error}")
                            insights = {
                                "gist": "Unable to generate insights",
                                "column_mappings": {},
                                "suggested_charts": [],
                                "key_insights": []
                            }
                        
                        # Step 7: Save metadata
                        progress_bar.progress(90)
                        insights["dataset_id"] = dataset_id
                        metadata_path, meta_success, meta_error = save_metadata(dataset_id, insights)
                        
                        if not meta_success:
                            st.sidebar.warning(f"⚠️ Error saving metadata: {meta_error}")
                        else:
                            st.sidebar.success("✅ Metadata saved")
                        
                        # Step 8: Complete
                        progress_bar.progress(100)
                        
                        # Store in session
                        st.session_state.active_dataset_id = dataset_id
                        st.session_state.uploaded_file_name = uploaded_file.name
                        st.sidebar.success(f"✅ Pipeline complete! Dataset ID: {dataset_id}")
                        st.sidebar.info("👉 Go to **Insight Lab** to view insights!")

st.sidebar.divider()

# ============================================================================
# MAIN PAGE: Data Center
# ============================================================================
st.title("📊 AutoVisual AI")
st.markdown("**Automated Data Visualization Pipeline with AI-Powered Insights**")

if st.session_state.active_dataset_id:
    st.success(f"✅ Active Dataset: `{st.session_state.active_dataset_id}`")
    st.info(f"📄 File: {st.session_state.uploaded_file_name}")
else:
    st.info("👈 Upload a file in the sidebar to get started!")

st.divider()

# Display current dataset info if available
if st.session_state.active_dataset_id:
    st.markdown("### 📈 Dataset Overview")
    
    from utils.data_utils import load_raw_data
    
    df_raw, success, error_msg = load_raw_data(st.session_state.active_dataset_id)
    
    if success:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Rows", len(df_raw))
        with col2:
            st.metric("Columns", len(df_raw.columns))
        with col3:
            st.metric("Missing Values", df_raw.isnull().sum().sum())
        with col4:
            st.metric("Memory", f"{df_raw.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
        
        st.markdown("### 🔍 Data Preview")
        st.dataframe(df_raw.head(10), use_container_width=True)
    else:
        st.error(f"Error loading data: {error_msg}")
else:
    st.markdown("""
    ## Welcome to AutoVisual AI 🎨
    
    This application automatically cleans your data and generates professional visualizations using Google Gemini AI.
    
    **Features:**
    - 📤 Upload CSV, Excel, or JSON files
    - 🤖 AI-powered data cleaning with Gemini
    - 🔍 Automatic insight generation
    - 📊 Interactive Plotly visualizations
    - 💾 Persistent dataset history
    - ⚡ Smart metadata caching (no repeated API calls!)
    
    **Getting Started:**
    1. Enter your Google Gemini API key in the sidebar
    2. Upload your data file
    3. Let AI do the heavy lifting!
    4. Explore insights on the Insight Lab page
    5. Browse your dataset history in the Archive
    """)
