"""
AI Engine: Gemini API integration with model priority, fallback logic, and retry handling
"""
import json
import logging
import time
from typing import Optional, Any, Dict, Tuple, List
import google.generativeai as genai
import pandas as pd
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)


# Model priority list: ordered by speed (RPM/TPM) - FAST TO SLOW
# RPM = Requests Per Minute, TPM = Tokens Per Minute
# Reference: Google Free Tier Limits as of April 2026
MODEL_PRIORITY = [
    # ✅ TIER 1: FASTEST (15 RPM, 250K TPM) - PRIMARY
    "gemini-3-1-flash-lite",
    
    # ✅ TIER 2: VERY FAST (10 RPM, 250K TPM)
    "gemini-2-5-flash-lite",
    
    # ✅ TIER 3: FAST (5 RPM, 250K TPM)
    "gemini-2-5-flash",
    "gemini-3-flash",
    
    # ✅ TIER 4: RELIABLE FALLBACK (30 RPM, 15K TPM - slower tokens but more requests)
    "gemma-3-27b",      # Best quality Gemma
    "gemma-3-12b",
    "gemma-3-4b",
    "gemma-3-2b",
    "gemma-3-1b",       # Smallest/fastest Gemma
]

# Track which models are working (for runtime optimization)
_working_models = set()
_failed_models = set()


class GeminiEngine:
    """Wrapper for Google Gemini API with auto-fallback and retry logic"""
    
    def __init__(self, api_key: str, model_list: Optional[List[str]] = None):
        """
        Initialize Gemini engine with model priority/fallback
        
        Args:
            api_key: Google Generative AI API key
            model_list: List of models to try (default: MODEL_PRIORITY)
            
        Raises:
            ValueError: If all models fail to initialize
        """
        self.api_key = api_key
        self.model_list = model_list or MODEL_PRIORITY.copy()
        self.current_model = None
        self.attempted_models = []
        self.api_key_valid = False
        
        try:
            genai.configure(api_key=api_key)
            self._find_working_model()
        except Exception as e:
            raise ValueError(f"Failed to initialize Gemini: {str(e)}")
    
    def _find_working_model(self) -> bool:
        """
        Try models in priority order until one works
        
        Returns:
            bool: True if a working model found, False otherwise
        """
        logger.info(f"🔍 Searching for working model from {len(self.model_list)} candidates...")
        
        for model_name in self.model_list:
            # Skip previously failed models (runtime optimization)
            if model_name in _failed_models:
                logger.debug(f"⏭️  Skipping {model_name} (known failure)")
                continue
            
            # Try working models first
            if model_name in _working_models:
                logger.info(f"✅ Using cached working model: {model_name}")
                self.current_model = model_name
                self.attempted_models.append(model_name)
                return True
            
            try:
                logger.info(f"⏳ Testing model: {model_name}")
                model = genai.GenerativeModel(model_name)
                
                # Quick test with minimal prompt
                response = model.generate_content("Test")
                
                if response and response.text:
                    logger.info(f"✅ {model_name} works! (Response: {response.text[:50]}...)")
                    self.current_model = model_name
                    self.attempted_models.append(model_name)
                    _working_models.add(model_name)
                    self.api_key_valid = True
                    return True
            
            except Exception as e:
                error_msg = str(e).lower()
                self.attempted_models.append(model_name)
                
                # Classify error
                if "not found" in error_msg or "unsupported" in error_msg:
                    logger.debug(f"❌ {model_name}: Not available - {str(e)[:60]}")
                    _failed_models.add(model_name)
                elif "rate limit" in error_msg or "resource exhausted" in error_msg:
                    logger.warning(f"⚠️  {model_name}: Rate limit hit - {str(e)[:60]}")
                    _failed_models.add(model_name)
                elif "invalid" in error_msg or "unauthorized" in error_msg:
                    logger.error(f"❌ {model_name}: Invalid API key or auth - {str(e)[:60]}")
                    raise ValueError(f"API Key Invalid: {str(e)}")
                else:
                    logger.debug(f"❌ {model_name}: Request failed - {str(e)[:60]}")
                    _failed_models.add(model_name)
                
                # Continue to next model
                continue
        
        logger.error(f"❌ All {len(self.model_list)} models exhausted!")
        raise ValueError(f"No working models found. Tried: {self.attempted_models}")
    
    def get_data_sample(self, df: pd.DataFrame) -> str:
        """
        Extract a sample of data (head, tail, stats) for analysis
        
        Args:
            df: DataFrame to sample
            
        Returns:
            str: Formatted string representation of the sample
        """
        sample = f"""
=== DATA SAMPLE ===
Shape: {df.shape}
Columns: {list(df.columns)}

=== DATA TYPES ===
{df.dtypes.to_string()}

=== FIRST ROWS ===
{df.head().to_string()}

=== LAST ROWS ===
{df.tail().to_string()}

=== DESCRIPTIVE STATS ===
{df.describe().to_string()}

=== MISSING VALUES ===
{df.isnull().sum().to_string()}
"""
        return sample
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def send_to_gemini(self, data_sample: str, prompt: str) -> Tuple[Optional[str], str]:
        """
        Send data sample and prompt to Gemini with retry logic
        
        Args:
            data_sample: The data sample string
            prompt: The instruction prompt
            
        Returns:
            tuple: (response, error_message)
        """
        if not self.current_model:
            return None, "No working Gemini model available"
        
        try:
            model = genai.GenerativeModel(self.current_model)
            full_prompt = f"{prompt}\n\n{data_sample}"
            response = model.generate_content(full_prompt)
            
            if response and response.text:
                logger.info(f"✅ {self.current_model}: Response received ({len(response.text)} chars)")
                return response.text, ""
            else:
                return None, f"{self.current_model}: Empty response"
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ {self.current_model} request failed: {error_msg[:80]}")
            return None, error_msg
    
    def generate_cleaning_instructions(self, df: pd.DataFrame) -> Tuple[Optional[Dict], str]:
        """
        Analyze data and generate cleaning instructions
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            tuple: (cleaning_instructions_dict, error_message)
        """
        logger.info("🧹 Generating cleaning instructions...")
        data_sample = self.get_data_sample(df)
        
        prompt = """You are a data cleaning expert. Analyze the provided dataset and generate cleaning instructions.
        
Provide your response as a JSON object with the following structure:
{
  "issues_found": ["list of data quality issues"],
  "cleaning_steps": [
    {
      "column": "column_name",
      "issue": "description of the issue",
      "action": "specific action to take"
    }
  ],
  "recommended_dtypes": {
    "column_name": "recommended_dtype"
  },
  "priority": "high/medium/low"
}

Only respond with valid JSON, no additional text."""
        
        response_text, error = self.send_to_gemini(data_sample, prompt)
        
        if error:
            logger.error(f"Failed to generate cleaning instructions: {error}")
            return None, error
        
        try:
            # Extract JSON from response (handle markdown code blocks)
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                json_str = response_text.split("```")[1].split("```")[0].strip()
            else:
                json_str = response_text
            
            cleaning_instructions = json.loads(json_str)
            logger.info(f"✅ Cleaning instructions parsed: {len(cleaning_instructions.get('cleaning_steps', []))} steps")
            return cleaning_instructions, ""
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse cleaning JSON: {str(e)}")
            return None, f"Failed to parse Gemini response as JSON: {str(e)}"
    
    def generate_insights(self, df: pd.DataFrame) -> Tuple[Optional[Dict], str]:
        """
        Analyze cleaned data and generate insights with chart suggestions
        
        Args:
            df: Cleaned DataFrame to analyze
            
        Returns:
            tuple: (insights_dict, error_message)
        """
        logger.info("💡 Generating data insights...")
        data_sample = self.get_data_sample(df)
        
        prompt = """You are a data visualization expert. Analyze the provided cleaned dataset and generate insights.

Provide your response as a JSON object with the following structure:
{
  "gist": "A 2-3 sentence summary of the dataset's key characteristics",
  "column_mappings": {
    "column_name": "description of what this column represents"
  },
  "suggested_charts": [
    {
      "chart_type": "bar/line/scatter/histogram/box/pie etc.",
      "x_column": "column name or null",
      "y_column": "column name or null",
      "title": "suggested chart title",
      "description": "why this chart is useful"
    }
  ],
  "key_insights": ["insight 1", "insight 2", "insight 3"]
}

Only respond with valid JSON, no additional text."""
        
        response_text, error = self.send_to_gemini(data_sample, prompt)
        
        if error:
            logger.error(f"Failed to generate insights: {error}")
            return None, error
        
        try:
            # Extract JSON from response (handle markdown code blocks)
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                json_str = response_text.split("```")[1].split("```")[0].strip()
            else:
                json_str = response_text
            
            insights = json.loads(json_str)
            logger.info(f"✅ Insights parsed: {len(insights.get('suggested_charts', []))} chart suggestions")
            return insights, ""
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse insights JSON: {str(e)}")
            return None, f"Failed to parse Gemini response as JSON: {str(e)}"


# Singleton instance
_engine_instance = None


def initialize_gemini(api_key: str) -> Tuple[bool, str]:
    """
    Initialize global Gemini engine with automatic model selection
    
    Args:
        api_key: Google Generative AI API key
        
    Returns:
        tuple: (success_flag, message)
    """
    global _engine_instance
    try:
        logger.info("🚀 Initializing Gemini with model fallback system...")
        _engine_instance = GeminiEngine(api_key, MODEL_PRIORITY)
        msg = f"✅ Gemini ready! Using model: {_engine_instance.current_model}"
        logger.info(msg)
        return True, msg
    except Exception as e:
        error_msg = f"❌ Initialization failed: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


def get_gemini_engine() -> Optional[GeminiEngine]:
    """Get the global Gemini engine instance"""
    return _engine_instance


def is_gemini_initialized() -> bool:
    """Check if Gemini engine is initialized and ready"""
    return _engine_instance is not None and _engine_instance.current_model is not None


def get_current_model() -> Optional[str]:
    """Get the currently active model name"""
    return _engine_instance.current_model if _engine_instance else None


def apply_ai_cleaning(df: pd.DataFrame, cleaning_instructions: Dict) -> Tuple[Optional[pd.DataFrame], str]:
    """
    Apply AI-generated cleaning instructions to dataframe
    
    Args:
        df: DataFrame to clean
        cleaning_instructions: Dict with issues and recommended actions
        
    Returns:
        tuple: (cleaned_DataFrame, error_message)
    """
    try:
        logger.info("🧹 Applying AI cleaning instructions...")
        df_clean = df.copy()
        
        # Apply recommended data type conversions
        recommended_dtypes = cleaning_instructions.get("recommended_dtypes", {})
        for col, dtype in recommended_dtypes.items():
            if col in df_clean.columns:
                try:
                    if dtype == "int":
                        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').astype('Int64')
                    elif dtype == "float":
                        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
                    elif dtype == "string":
                        df_clean[col] = df_clean[col].astype(str)
                    elif dtype == "datetime":
                        df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
                except Exception as e:
                    logger.warning(f"Could not convert {col} to {dtype}: {str(e)}")
                    continue
        
        # Handle missing values
        df_clean = df_clean.dropna(how='all')
        
        numeric_cols = df_clean.select_dtypes(include=['number']).columns
        for col in numeric_cols:
            if df_clean[col].isnull().any():
                df_clean[col].fillna(df_clean[col].median(), inplace=True)
        
        categorical_cols = df_clean.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df_clean[col].isnull().any():
                mode_val = df_clean[col].mode()[0] if not df_clean[col].mode().empty else 'Unknown'
                df_clean[col].fillna(mode_val, inplace=True)
        
        # Remove obvious duplicates
        df_clean = df_clean.drop_duplicates()
        
        logger.info(f"✅ Cleaning complete: {df.shape[0]} → {df_clean.shape[0]} rows, nulls removed: {df.isnull().sum().sum()} → {df_clean.isnull().sum().sum()}")
        return df_clean, ""
        
    except Exception as e:
        error_msg = f"Error during cleaning: {str(e)}"
        logger.error(error_msg)
        return None, error_msg
