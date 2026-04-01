"""
Data utilities for AutoVisual AI
Handles file I/O, data ingestion, cleaning, and metadata persistence
"""
import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List
import pandas as pd
import uuid

logger = logging.getLogger(__name__)

# Directory configuration
DATA_RAW_DIR = Path("data/raw")
DATA_CLEANED_DIR = Path("data/cleaned")
EXPORTS_DIR = Path("exports/plots")

# Ensure directories exist
for directory in [DATA_RAW_DIR, DATA_CLEANED_DIR, EXPORTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


def generate_dataset_id() -> str:
    """
    Generate a unique dataset ID with timestamp
    
    Returns:
        str: Unique dataset ID (format: dataset_YYYYMMDD_HHMMSS_UUID)
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    return f"dataset_{timestamp}_{unique_id}"


def validate_dataframe(df: pd.DataFrame, min_rows: int = 2, max_cols: int = 50, max_size_mb: int = 100) -> Tuple[bool, str]:
    """
    Validate DataFrame meets project constraints
    
    Args:
        df: DataFrame to validate
        min_rows: Minimum required rows
        max_cols: Maximum allowed columns
        max_size_mb: Maximum size in megabytes
        
    Returns:
        tuple: (is_valid, error_message)
    """
    # Check row count
    if len(df) < min_rows:
        return False, f"Dataset has only {len(df)} rows, minimum required is {min_rows}"
    
    # Check column count
    if len(df.columns) > max_cols:
        return False, f"Dataset has {len(df.columns)} columns, maximum allowed is {max_cols}"
    
    # Check size
    size_mb = df.memory_usage(deep=True).sum() / 1024 / 1024
    if size_mb > max_size_mb:
        return False, f"Dataset is {size_mb:.2f}MB, maximum allowed is {max_size_mb}MB"
    
    return True, ""


def ingest_file(file_obj) -> Tuple[Optional[pd.DataFrame], str]:
    """
    Ingest file and convert to standardized DataFrame
    
    Supports: CSV, Excel (.xlsx, .xls), JSON
    
    Args:
        file_obj: Streamlit UploadedFile object
        
    Returns:
        tuple: (DataFrame, error_message)
    """
    try:
        filename = file_obj.name.lower()
        
        if filename.endswith('.csv'):
            df = pd.read_csv(file_obj)
        elif filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file_obj)
        elif filename.endswith('.json'):
            df = pd.read_json(file_obj)
        else:
            return None, f"Unsupported file format: {filename}. Supported: CSV, Excel, JSON"
        
        # Validate
        is_valid, error_msg = validate_dataframe(df)
        if not is_valid:
            return None, error_msg
        
        logger.info(f"File '{filename}' ingested successfully. Shape: {df.shape}")
        return df, ""
        
    except Exception as e:
        return None, f"Error reading file: {str(e)}"


def save_raw_data(df: pd.DataFrame, dataset_id: str) -> Tuple[bool, str]:
    """
    Save raw (ingested) data to data/raw/
    
    Args:
        df: DataFrame to save
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (success_flag, error_message)
    """
    try:
        filepath = DATA_RAW_DIR / f"{dataset_id}.csv"
        df.to_csv(filepath, index=False)
        logger.info(f"Raw data saved: {filepath}")
        return True, ""
    except Exception as e:
        return False, f"Error saving raw data: {str(e)}"


def save_cleaned_data(df: pd.DataFrame, dataset_id: str) -> Tuple[bool, str]:
    """
    Save cleaned data to data/cleaned/
    
    Args:
        df: Cleaned DataFrame to save
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (success_flag, error_message)
    """
    try:
        filepath = DATA_CLEANED_DIR / f"{dataset_id}.csv"
        df.to_csv(filepath, index=False)
        logger.info(f"Cleaned data saved: {filepath}")
        return True, ""
    except Exception as e:
        return False, f"Error saving cleaned data: {str(e)}"


def save_metadata(dataset_id: str, metadata: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Save metadata (Gist + Chart Suggestions) to exports/plots/[dataset_id]/metadata.json
    
    Args:
        dataset_id: Unique dataset identifier
        metadata: Dictionary containing gist, column_mappings, suggested_charts, etc.
        
    Returns:
        tuple: (success_flag, error_message)
    """
    try:
        dataset_dir = EXPORTS_DIR / dataset_id
        dataset_dir.mkdir(parents=True, exist_ok=True)
        
        metadata_file = dataset_dir / "metadata.json"
        
        # Add timestamp if not present
        if "timestamp" not in metadata:
            metadata["timestamp"] = datetime.now().isoformat()
        
        # Add dataset_id if not present
        if "dataset_id" not in metadata:
            metadata["dataset_id"] = dataset_id
        
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Metadata saved: {metadata_file}")
        return True, ""
        
    except Exception as e:
        return False, f"Error saving metadata: {str(e)}"


def load_metadata(dataset_id: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """
    Load metadata from exports/plots/[dataset_id]/metadata.json
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (metadata_dict, error_message)
    """
    try:
        metadata_file = EXPORTS_DIR / dataset_id / "metadata.json"
        
        if not metadata_file.exists():
            return None, f"Metadata file not found for dataset '{dataset_id}'"
        
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        
        logger.info(f"Metadata loaded: {metadata_file}")
        return metadata, ""
        
    except json.JSONDecodeError as e:
        return None, f"Error parsing metadata JSON: {str(e)}"
    except Exception as e:
        return None, f"Error loading metadata: {str(e)}"


def clear_metadata(dataset_id: str) -> Tuple[bool, str]:
    """
    Clear metadata for a dataset (for regeneration)
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (success_flag, error_message)
    """
    try:
        metadata_file = EXPORTS_DIR / dataset_id / "metadata.json"
        
        if metadata_file.exists():
            metadata_file.unlink()
            logger.info(f"Metadata cleared: {metadata_file}")
            return True, ""
        else:
            return True, ""  # Already cleared
        
    except Exception as e:
        return False, f"Error clearing metadata: {str(e)}"


def load_raw_data(dataset_id: str) -> Tuple[Optional[pd.DataFrame], str]:
    """
    Load raw data from data/raw/
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (DataFrame, error_message)
    """
    try:
        filepath = DATA_RAW_DIR / f"{dataset_id}.csv"
        
        if not filepath.exists():
            return None, f"Raw data file not found for dataset '{dataset_id}'"
        
        df = pd.read_csv(filepath)
        logger.info(f"Raw data loaded: {filepath}")
        return df, ""
        
    except Exception as e:
        return None, f"Error loading raw data: {str(e)}"


def load_cleaned_data(dataset_id: str) -> Tuple[Optional[pd.DataFrame], str]:
    """
    Load cleaned data from data/cleaned/
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (DataFrame, error_message)
    """
    try:
        filepath = DATA_CLEANED_DIR / f"{dataset_id}.csv"
        
        if not filepath.exists():
            return None, f"Cleaned data file not found for dataset '{dataset_id}'"
        
        df = pd.read_csv(filepath)
        logger.info(f"Cleaned data loaded: {filepath}")
        return df, ""
        
    except Exception as e:
        return None, f"Error loading cleaned data: {str(e)}"


def get_dataset_history() -> List[Dict[str, Any]]:
    """
    Get list of all datasets in archive (from metadata.json files)
    
    Returns:
        List of dataset metadata dicts, sorted by timestamp (newest first)
    """
    try:
        datasets = []
        
        if not EXPORTS_DIR.exists():
            return datasets
        
        for dataset_dir in sorted(EXPORTS_DIR.iterdir(), reverse=True):
            if dataset_dir.is_dir():
                metadata_file = dataset_dir / "metadata.json"
                if metadata_file.exists():
                    try:
                        with open(metadata_file, 'r') as f:
                            metadata = json.load(f)
                        datasets.append(metadata)
                    except json.JSONDecodeError:
                        continue
        
        return datasets
        
    except Exception as e:
        logger.error(f"Error getting dataset history: {str(e)}")
        return []


def get_data_comparison(dataset_id: str) -> Tuple[Optional[pd.DataFrame], Optional[pd.DataFrame], str]:
    """
    Load both raw and cleaned data for comparison
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (raw_df, cleaned_df, error_message)
    """
    raw_df, raw_error = load_raw_data(dataset_id)
    cleaned_df, cleaned_error = load_cleaned_data(dataset_id)
    
    errors = []
    if raw_error:
        errors.append(f"Raw data: {raw_error}")
    if cleaned_error:
        errors.append(f"Cleaned data: {cleaned_error}")
    
    error_msg = "; ".join(errors) if errors else ""
    
    return raw_df, cleaned_df, error_msg


def save_plot_image(dataset_id: str, plot_name: str, image_data: bytes) -> Tuple[bool, str]:
    """
    Save plot image to exports/plots/[dataset_id]/
    
    Args:
        dataset_id: Unique dataset identifier
        plot_name: Name of the plot (e.g., 'plot_1.png')
        image_data: Binary image data
        
    Returns:
        tuple: (success_flag, error_message)
    """
    try:
        dataset_dir = EXPORTS_DIR / dataset_id
        dataset_dir.mkdir(parents=True, exist_ok=True)
        
        filepath = dataset_dir / plot_name
        with open(filepath, 'wb') as f:
            f.write(image_data)
        
        logger.info(f"Plot saved: {filepath}")
        return True, ""
        
    except Exception as e:
        return False, f"Error saving plot: {str(e)}"


def get_dataset_plots(dataset_id: str) -> List[str]:
    """
    Get list of all PNG plots for a dataset
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        List of plot filenames
    """
    try:
        dataset_dir = EXPORTS_DIR / dataset_id
        if not dataset_dir.exists():
            return []
        
        plots = [f.name for f in dataset_dir.glob("*.png")]
        return sorted(plots)
        
    except Exception as e:
        logger.error(f"Error getting dataset plots: {str(e)}")
        return []

    
    # Check if data exists
    if df.empty:
        return False, "Dataset is empty"
    
    return True, ""


def ingest_file(file_obj):
    """
    Ingest a file and convert to standardized DataFrame
    Supports CSV, Excel (.xlsx), and JSON formats
    
    Args:
        file_obj: Streamlit UploadedFile object
        
    Returns:
        tuple: (DataFrame, file extension, success_flag, error_message)
    """
    try:
        file_ext = file_obj.name.split('.')[-1].lower()
        
        if file_ext == 'csv':
            df = pd.read_csv(file_obj)
        elif file_ext in ['xlsx', 'xls']:
            df = pd.read_excel(file_obj)
        elif file_ext == 'json':
            df = pd.read_json(file_obj)
        else:
            return None, None, False, f"Unsupported file format: {file_ext}"
        
        # Validate DataFrame
        if df.empty:
            return None, None, False, "Uploaded file is empty"
        
        if len(df.columns) == 0:
            return None, None, False, "No columns found in file"
        
        # Validate against Gemini requirements
        is_valid, error_msg = validate_dataframe(df)
        if not is_valid:
            return None, None, False, error_msg
            
        return df, file_ext, True, ""
        
    except Exception as e:
        return None, None, False, f"Error reading file: {str(e)}"


def save_raw_data(df, dataset_id):
    """
    Save raw data to data/raw/ directory
    
    Args:
        df: DataFrame to save
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (file_path, success_flag, error_message)
    """
    try:
        ensure_directories()
        file_path = os.path.join(DATA_RAW_DIR, f"{dataset_id}.csv")
        df.to_csv(file_path, index=False)
        return file_path, True, ""
    except Exception as e:
        return None, False, f"Error saving raw data: {str(e)}"


def save_cleaned_data(df, dataset_id):
    """
    Save cleaned data to data/cleaned/ directory
    
    Args:
        df: DataFrame to save
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (file_path, success_flag, error_message)
    """
    try:
        ensure_directories()
        file_path = os.path.join(DATA_CLEANED_DIR, f"{dataset_id}.csv")
        df.to_csv(file_path, index=False)
        return file_path, True, ""
    except Exception as e:
        return None, False, f"Error saving cleaned data: {str(e)}"


def save_metadata(dataset_id, metadata_dict):
    """
    Save metadata (gist, chart suggestions, etc.) to exports/plots/[dataset_id]/metadata.json
    
    Args:
        dataset_id: Unique dataset identifier
        metadata_dict: Dictionary containing gist, column_mappings, suggested_charts, etc.
        
    Returns:
        tuple: (file_path, success_flag, error_message)
    """
    try:
        ensure_directories()
        dataset_dir = os.path.join(EXPORTS_PLOTS_DIR, dataset_id)
        Path(dataset_dir).mkdir(parents=True, exist_ok=True)
        
        metadata_path = os.path.join(dataset_dir, "metadata.json")
        
        # Add timestamp if not present
        if "timestamp" not in metadata_dict:
            metadata_dict["timestamp"] = datetime.now().isoformat()
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata_dict, f, indent=2)
        
        return metadata_path, True, ""
    except Exception as e:
        return None, False, f"Error saving metadata: {str(e)}"


def load_metadata(dataset_id):
    """
    Load metadata from exports/plots/[dataset_id]/metadata.json
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (metadata_dict, success_flag, error_message)
    """
    try:
        metadata_path = os.path.join(EXPORTS_PLOTS_DIR, dataset_id, "metadata.json")
        
        if not os.path.exists(metadata_path):
            return None, False, "Metadata file not found"
        
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        return metadata, True, ""
    except Exception as e:
        return None, False, f"Error loading metadata: {str(e)}"


def clear_metadata(dataset_id):
    """
    Delete metadata file to force fresh AI profiling
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (success_flag, error_message)
    """
    try:
        metadata_path = os.path.join(EXPORTS_PLOTS_DIR, dataset_id, "metadata.json")
        
        if os.path.exists(metadata_path):
            os.remove(metadata_path)
        
        return True, ""
    except Exception as e:
        return False, f"Error clearing metadata: {str(e)}"


def get_dataset_history():
    """
    Scan exports/plots/ for all datasets with metadata
    
    Returns:
        list: List of dicts with dataset_id, gist, timestamp, etc.
    """
    try:
        ensure_directories()
        history = []
        
        plots_dir = Path(EXPORTS_PLOTS_DIR)
        if not plots_dir.exists():
            return history
        
        for dataset_dir in plots_dir.iterdir():
            if dataset_dir.is_dir():
                metadata_path = dataset_dir / "metadata.json"
                if metadata_path.exists():
                    with open(metadata_path, 'r') as f:
                        metadata = json.load(f)
                    
                    history.append({
                        "dataset_id": dataset_dir.name,
                        "gist": metadata.get("gist", "No description"),
                        "timestamp": metadata.get("timestamp", ""),
                        "column_mappings": metadata.get("column_mappings", {}),
                        "suggested_charts": metadata.get("suggested_charts", [])
                    })
        
        # Sort by timestamp (newest first)
        history.sort(key=lambda x: x["timestamp"], reverse=True)
        return history
        
    except Exception as e:
        print(f"Error getting dataset history: {str(e)}")
        return []


def load_raw_data(dataset_id):
    """
    Load raw data from data/raw/[dataset_id].csv
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (DataFrame, success_flag, error_message)
    """
    try:
        file_path = os.path.join(DATA_RAW_DIR, f"{dataset_id}.csv")
        
        if not os.path.exists(file_path):
            return None, False, "Raw data file not found"
        
        df = pd.read_csv(file_path)
        return df, True, ""
    except Exception as e:
        return None, False, f"Error loading raw data: {str(e)}"


def load_cleaned_data(dataset_id):
    """
    Load cleaned data from data/cleaned/[dataset_id].csv
    
    Args:
        dataset_id: Unique dataset identifier
        
    Returns:
        tuple: (DataFrame, success_flag, error_message)
    """
    try:
        file_path = os.path.join(DATA_CLEANED_DIR, f"{dataset_id}.csv")
        
        if not os.path.exists(file_path):
            return None, False, "Cleaned data file not found"
        
        df = pd.read_csv(file_path)
        return df, True, ""
    except Exception as e:
        return None, False, f"Error loading cleaned data: {str(e)}"
