"""
Archive - Page 2
Searchable history and one-click recall of past datasets
"""
import streamlit as st
from datetime import datetime
from utils.data_utils import get_dataset_history

st.set_page_config(page_title="Archive", page_icon="📚", layout="wide")

st.title("📚 Archive")
st.markdown("Browse and recall past datasets")

# Get history
datasets = get_dataset_history()

if not datasets:
    st.info("📂 No datasets in archive yet. Upload a dataset on the home page to get started.")
else:
    # Search/filter
    search_term = st.text_input("🔍 Search datasets by filename or ID", "")
    
    if search_term:
        datasets = [d for d in datasets if search_term.lower() in d.get("filename", "").lower() or search_term.lower() in d.get("dataset_id", "").lower()]
    
    if not datasets:
        st.warning("❌ No datasets match your search.")
    else:
        st.subheader(f"📊 {len(datasets)} Dataset(s)")
        
        # Display as cards
        for dataset in datasets:
            col1, col2 = st.columns([3, 1])
            
            with col1:
                dataset_id = dataset.get("dataset_id", "Unknown")
                filename = dataset.get("filename", "Unknown")
                gist = dataset.get("gist", "No summary")
                timestamp = dataset.get("timestamp", "")
                
                # Format timestamp
                if timestamp:
                    try:
                        dt = datetime.fromisoformat(timestamp)
                        time_str = dt.strftime("%Y-%m-%d %H:%M")
                    except:
                        time_str = timestamp
                else:
                    time_str = "Unknown"
                
                st.markdown(f"**{filename}**")
                st.write(f"📅 {time_str}")
                st.caption(f"ID: `{dataset_id}`")
                st.write(f"*{gist}*")
            
            with col2:
                if st.button(f"📂 Load", key=dataset_id):
                    st.session_state.active_dataset_id = dataset_id
                    st.success(f"✅ Dataset loaded: {dataset_id}")
                    st.switch_page("pages/01_Insight_Lab.py")
            
            st.divider()


st.divider()

# Get dataset history
history = get_dataset_history()

if not history:
    st.info("📭 No saved datasets yet. Upload data on the Data Center page to get started!")
else:
    # Search/filter
    search_query = st.text_input("🔍 Search by dataset ID or gist:", placeholder="Type to filter...")
    
    # Filter history based on search
    filtered_history = [
        dataset for dataset in history
        if search_query.lower() in dataset["dataset_id"].lower() or 
           search_query.lower() in dataset["gist"].lower()
    ]
    
    if not filtered_history:
        st.warning("No datasets match your search.")
    else:
        st.markdown(f"### {len(filtered_history)} Dataset(s) Found")
        
        for dataset in filtered_history:
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**Dataset ID:** `{dataset['dataset_id']}`")
                st.markdown(f"**Description:** {dataset['gist']}")
                
                # Parse and display timestamp
                try:
                    ts = datetime.fromisoformat(dataset['timestamp'])
                    st.caption(f"📅 {ts.strftime('%Y-%m-%d %H:%M:%S')}")
                except:
                    st.caption(f"📅 {dataset['timestamp']}")
            
            with col2:
                if st.button("📌 Load", key=f"load_{dataset['dataset_id']}", use_container_width=True):
                    # Set active dataset and navigate to Insight Lab
                    st.session_state.active_dataset_id = dataset['dataset_id']
                    st.success(f"✅ Loaded dataset: {dataset['dataset_id']}")
                    st.info("👉 Go to **Insight Lab** to view insights!")
            
            st.divider()
