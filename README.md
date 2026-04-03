# AutoVisual AI

AutoVisual AI is a Streamlit-based data analysis app that transforms messy CSV/Excel/JSON files into clean, insightful datasets with AI-assisted guidance. Upload, clean, visualize, and archive datasets effortlessly.

## Quick Start Example

1. **Upload** a messy CSV to the Home page
2. **AI cleans** the data (sanitizes values, infers data types, removes duplicates)
3. **Explore** insights, suggested charts, and column descriptions in Insight Lab
4. **Archive** the dataset automatically for future reuse

## Key Features

✨ **AI-Driven Workflow**
- AI-assisted data cleaning using Google Gemini API
- Automatic data type inference and conversion
- AI-generated dataset names and gist summaries
- Smart handling of messy quoted/whitespace-heavy values

📊 **Rich Visualizations**
- Interactive Plotly charts with multi-color styling
- AI-suggested chart recommendations (line, scatter, bar, histogram, box plot, pie)
- Zig-zag layout for balanced text/chart presentation
- Live chart regeneration with random color palettes

🗂️ **Dataset Management**
- Duplicate filename upload prevention (global across all pages)
- Automatic metadata persistence and metadata reuse
- Archive with search by filename, dataset ID, or AI gist
- Quick-load historical datasets

📱 **Multi-Page Architecture**
- **Home**: Configuration + dataset upload
- **Insight Lab**: Active dataset analysis and visualization
- **Archive**: Historical dataset search and retrieval

## Tech Stack

- **Python 3.11+** (interpreter)
- **Streamlit 1.28+** (UI framework with fallback navigation)
- **Pandas 2.0+** (data processing)
- **Plotly 5.17+** (interactive charts)
- **Google Gemini API** (`google-genai` package)
- **python-dotenv** (environment configuration)

## Project Structure

```text
py-auto-visual-ai/
├── app.py                            # Entry point & Home page
├── pages/
│   ├── 01_Insight_Lab.py            # Chart rendering & analysis
│   └── 02_Archive.py                # Dataset search & quick load
├── utils/
│   ├── ai_engine.py                 # Gemini API client
│   ├── app_handlers.py              # Cross-page orchestration
│   └── data_utils.py                # File I/O & persistence
├── data/
│   ├── raw/                         # Ingested CSV files
│   └── cleaned/                     # Post-AI-cleaning CSV files
├── exports/
│   └── plots/
│       └── <dataset_id>/
│           └── metadata.json        # Analysis results
├── PROJECT_DOCUMENTATION/
│   └── Development_Journey.md       # Implementation phases
├── requirements.txt
├── pyproject.toml
└── README.md
```

## App Navigation Flowchart

```mermaid
graph TD
    A["🏠 Home Page"] -->|Upload Dataset| B["Process via AI"]
    B -->|Save Metadata| C["Dataset Stored"]
    C -->|Auto-load| D["🔬 Insight Lab"]
    D -->|View Analysis| E["Charts & Insights"]
    E -->|Regenerate?| D
    A -->|Configure API| F["Set Gemini Key"]
    F -->|Save Config| A
    D -->|Load Different| G["📦 Archive"]
    G -->|Search Dataset| H["Found in History"]
    H -->|Load| D
    G -->|Upload New| A
```

## Core Data Processing Pipeline

```mermaid
graph LR
    subgraph Input["🔵 Input"]
        A["CSV/Excel/JSON<br/>File"]
    end
    
    subgraph Ingest["📥 Ingest"]
        B["Load File<br/>ingest_file()"]
        C["Save to<br/>data/raw/"]
    end
    
    subgraph AIClean["🤖 AI Cleaning"]
        D["Generate<br/>Cleaning Rules"]
        E["Sanitize<br/>Quoted Values"]
        F["Convert<br/>Data Types"]
        G["Handle<br/>Nulls & Dupes"]
    end
    
    subgraph Store["💾 Storage"]
        H["Save to<br/>data/cleaned/"]
    end
    
    subgraph Analysis["📊 Analysis"]
        I["Generate<br/>Insights"]
        J["Chart<br/>Suggestions"]
        K["Dataset<br/>Name"]
    end
    
    subgraph Output["✅ Output"]
        L["Metadata.json<br/>exports/plots/"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

## Session State & Cross-Page Communication

```mermaid
graph TB
    A["Initialize Session<br/>ensure_app_session_state()"]
    B["Load from .env<br/>or Manual Config"]
    C["Session State<br/>10 Keys Stored"]
    D["Any Page Entry<br/>Home/Insight/Archive"]
    E["Access Shared<br/>Engine & Dataset"]
    F["Bootstrap if<br/>Needed"]
    
    A --> B
    B --> C
    D --> C
    C --> E
    E --> F
    F --> E
    
    style C fill:#e1f5ff
    style E fill:#e1f5ff
```

## Setup

### 1. Clone and Open Workspace

```bash
git clone <your-repo-url>
cd py-auto-visual-ai
```

### 2. Create and Activate Virtual Environment

**Windows PowerShell:**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages including Streamlit, Pandas, Plotly, and Google Gemini API.

## Environment Configuration

Create a `.env` file in the project root with your Gemini API credentials:

```env
GEMINI_API_KEY=your_api_key_here
DEFAULT_MODEL=gemini-2.5-flash-lite
TEMPERATURE=0.7
MAX_TOKENS=2048
```

**Getting a Gemini API Key:**
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikeys)
2. Click "Create API Key"
3. Copy the key and paste into `.env`

**Notes:**
- The app auto-detects and validates the API key on startup
- If invalid, re-enter from the Configuration tab on Home page
- Temperature: 0.0–1.0 (lower = deterministic, higher = creative)
- MAX_TOKENS: Controls response length (2048 is recommended)

## Run the App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501/`.

On first launch:
1. Home page displays with Configuration tab
2. Enter your Gemini API key (or ensure `.env` is present)
3. Navigate to Insight Lab or Archive

## How to Use

### 🏠 Home Page

**Overview Tab:**
- View app description and features
- See current API status

**Configuration Tab:**
- Enter or update Gemini API key
- Adjust temperature and token limits
- Click "Save Configuration" to persist settings

**Sidebar - Dataset Uploader:**
- Drag-and-drop or click to select CSV/Excel/JSON
- File must be unique (duplicate filenames rejected)
- Processing starts automatically
- View progress and any errors

```mermaid
graph LR
    A["Upload File"] --> B["Validate<br/>Uniqueness"]
    B -->|Duplicate| C["❌ Reject"]
    B -->|Unique| D["Process File"]
    D --> E["AI Cleans Data"]
    E --> F["✅ Success<br/>Auto-navigate"]
    F --> G["🔬 Insight Lab"]
    
    style C fill:#ffebee
    style G fill:#e8f5e9
```

### 🔬 Insight Lab

After processing, Insight Lab automatically displays the active dataset with:

**Sidebar - Dataset Selector:**
- Dropdown showing all processed datasets
- Display format: `AI-Generated Name (dataset_id)`
- Select to switch active dataset

**Gist Tab:**
- AI-generated summary of dataset
- Overall statistics and key observations

**Key Insights Tab:**
- Column-by-column analysis
- Statistical highlights
- Data quality notes

**Suggested Charts Tab:**
- AI-recommended visualizations
- Multi-chart per suggestion:
  - **Line charts**: Trend analysis over index/time
  - **Scatter plots**: Relationship exploration
  - **Bar charts**: Categorical distributions
  - **Histograms**: Continuous distributions
  - **Box plots**: Quartile analysis
  - **Pie charts**: Composition breakdowns
- Charts rendered with random color palettes
- Zig-zag layout: text ↔ chart alternation
- Large charts (histogram, box, violin) render full-width

**Column Descriptions Tab:**
- Data type for each column
- Sample values
- AI-mapped column purposes (e.g., "numeric_metric", "categorical_dimension")

**Data Preview Tab:**
- First 50 rows of cleaned dataset
- Sortable by column
- View data types and null counts

**Regenerate Button:**
- Re-run AI analysis without re-uploading
- Clears existing metadata and insights
- Useful for tuning temperature/token settings

### 📦 Archive

Search and retrieve historical datasets:

**Search Bar:**
- Type to filter by filename, dataset ID, or AI gist summary
- Case-insensitive matching

**Results Display:**
- 3:1 column layout
  - Left (3 columns): Dataset info (name, ID, timestamp, gist preview)
  - Right (1 column): "Load" button
- Click "Load" to:
  - Set as active dataset in session
  - Auto-navigate to Insight Lab
  - Display all stored insights without re-analysis

**Sidebar - Dataset Uploader:**
- Upload new datasets directly from Archive page
- Follows same validation and processing as Home

```mermaid
graph TB
    A["Archive Open"]
    B["Search or<br/>Browse"]
    C["Found<br/>Dataset?"]
    D["View Details<br/>& Preview"]
    E["Click Load"]
    F["Set as Active<br/>in Session"]
    G["Navigate to<br/>Insight Lab"]
    
    A --> B
    B --> C
    C -->|Yes| D
    D --> E
    E --> F
    F --> G
    
    style G fill:#e8f5e9
```

## File Organization & Data Flow

```mermaid
graph TB
    subgraph Raw["Raw Data<br/>data/raw/"]
        A["dataset_id.csv<br/>Original, Ingested"]
    end
    
    subgraph Cleaned["Cleaned Data<br/>data/cleaned/"]
        B["dataset_id.csv<br/>AI-processed"]
    end
    
    subgraph Metadata["Metadata<br/>exports/plots/"]
        C["dataset_id/<br/>metadata.json"]
        D["Contains:<br/>Gist, Insights<br/>Charts, Names"]
    end
    
    E["Insight Lab<br/>Loads Metadata"] -.->|Reuse| C
    F["Archive<br/>Searches All"] -.->|Query| C
    
    A -->|AI Clean| B
    B -->|Generate Insights<br/>& Chart Recs| C
    
    style C fill:#fff9c4
    style E fill:#e1f5ff
    style F fill:#e1f5ff
```

## Data Cleaning Pipeline (Detailed)

When you upload a file, AutoVisual AI applies intelligent transformations:

```mermaid
graph LR
    subgraph Original["❌ Original (Messy)"]
        A["Columns:<br/>📝 'Last Sale'\br/>📝 '  Price  '<br/>📝 'year']
        B["Values:<br/>⚠️ '\"49.5\"'<br/>⚠️ '   100   '<br/>⚠️ null"]
    end
    
    subgraph Steps["🔧 Cleaning Steps"]
        C["1️⃣ Normalize<br/>Column Names"]
        D["2️⃣ Sanitize<br/>Quoted/Spaces"]
        E["3️⃣ Infer & Convert<br/>Data Types"]
        F["4️⃣ Handle Nulls<br/>& Duplicates"]
    end
    
    subgraph Result["✅ Cleaned"]
        G["Columns:<br/>📊 'last_sale' int<br/>📊 'price' float<br/>📊 'year' int"]
        H["Values:<br/>✓ 49<br/>✓ 100.0<br/>✓ null → forward-fill"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> F
    E --> G
    F --> H
```

## Metadata Structure

Each dataset stores a complete analysis record in `exports/plots/<dataset_id>/metadata.json`:

```json
{
  "dataset_id": "unique_uuid",
  "filename": "original_file.csv",
  "dataset_name": "Sales Performance Q1 2026",
  "timestamp": "2026-04-03T21:22:29.083088Z",
  "shape_raw": [1000, 25],
  "shape_cleaned": [995, 25],
  "gist": "Dataset includes 1000 sales transactions...",
  "column_mappings": {
    "last_sale": "numeric_metric",
    "store_name": "categorical_dimension",
    "region": "categorical_dimension"
  },
  "suggested_charts": [
    {
      "title": "Sales by Region",
      "type": "bar",
      "x_col": "region",
      "y_col": "last_sale"
    },
    {
      "title": "Price Distribution",
      "type": "histogram",
      "x_col": "price"
    }
  ],
  "key_insights": [
    "West region shows 35% higher sales",
    "Outliers detected in 5 transactions",
    "Strong correlation between price and quantity"
  ],
  "cleaning_instructions": {
    "issues": [...],
    "steps": [...],
    "recommended_dtypes": {...}
  }
}
```

**Metadata Reuse:** Metadata persists across sessions. When you load a dataset from Archive, all previous insights and charts render instantly—no re-computation needed.

## State & Session Management

```mermaid
graph LR
    A["Session Initialized<br/>10 State Keys"]
    B["API Ready<br/>or Not?"]
    C["Dataset Active<br/>or Empty?"]
    D["Any Page<br/>Can Access"]
    E["Uploader on<br/>All Pages"]
    F["State Synced<br/>Cross-Page"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    style A fill:#e1f5ff
    style F fill:#e1f5ff
```

## Current Safeguards & Features

| Feature | Behavior |
|---------|----------|
| **Duplicate Upload Blocking** | File name must be globally unique (case-insensitive) across all uploads—prevents accidental re-processing and storage duplication |
| **Cross-Page Uploader** | Dataset uploader available on Home, Insight Lab, and Archive—convenient workflow without page switching |
| **Resilient API Init** | Engine auto-recovery if initialized state exists but singleton missing—handles edge cases gracefully |
| **Messy CSV Handling** | Sanitizes quoted values (`"49.0"` → `49.0`), strips whitespace, extracts numeric tokens before conversion |
| **Type Inference** | AI recommends optimal data types; Pandas converts with validation and error handling |
| **Fallback Rendering** | If AI suggests invalid column in chart, uses available columns or skips that visualization |
| **Metadata Caching** | Insights and chart suggestions stored and reused—no redundant API calls |
| **Session Clarity** | 10 session keys tracked; ensures all pages share consistent state: API status, active dataset, processed history |

## Troubleshooting

### ❌ "API Key Invalid" Error

**Symptoms:** App shows "Not Configured" or API validation fails

**Solutions:**
1. Verify key is valid at [Google AI Studio](https://aistudio.google.com/app/apikeys)
2. Ensure `.env` file exists in project root with `GEMINI_API_KEY=...`
3. Restart app: `Ctrl+C` in terminal, then `streamlit run app.py`
4. Manually re-enter key in Configuration tab and click "Save Configuration"

### ❌ "No Dataset in Insight Lab"

**Symptoms:** Insight Lab displays empty or "Select dataset" message

**Solutions:**
1. Upload a file on Home page first (**required**)
2. Or load a dataset from Archive sidebar
3. Check for upload errors in console output

### ⚠️ "Chart Cannot Render"

**Symptoms:** Suggested chart shows error or blank space

**Solutions:**
1. AI may reference a missing or invalid column—check "Data Preview" tab
2. Verify cleaned data has the columns AI expected
3. Try "Regenerate" button to re-run analysis with different model
4. Check `data/cleaned/<dataset_id>.csv` directly

### 🔴 "Upload Failed: File Already Exists"

**Symptoms:** Can't upload file with same name as previous dataset

**Solutions:**
1. Rename file to something unique (e.g., `sales_v2.csv`)
2. Or delete old metadata: `rm exports/plots/<old_dataset_id>/metadata.json`
3. Or clear all data: `rm -rf data/ exports/` (then re-upload)

### 💻 App Crashes or Hangs

**Symptoms:** Page goes blank, infinite spinner, or terminal errors

**Solutions:**
1. Check internet connection (Gemini API requires connectivity)
2. Verify large files aren't timing out (increase `MAX_TOKENS` in `.env`)
3. Check logs: `streamlit run app.py --logger.level=debug`
4. Restart Streamlit: `Ctrl+C` then `streamlit run app.py`
5. Clear cache: delete `.streamlit/` folder and re-run

```mermaid
graph TD
    A["Error Occurs?"]
    B{Error Type}
    C["API/Network<br/>Issues"]
    D["Data<br/>Issues"]
    E["UI/State<br/>Issues"]
    
    F["Check .env<br/>Restart App"]
    G["Check Data Preview<br/>Verify Columns"]
    H["Clear Cache<br/>Restart Streamlit"]
    
    A --> B
    B -->|API| C
    B -->|Data| D
    B -->|Crash| E
    
    C --> F
    D --> G
    E --> H
```

## Tips & Best Practices

**📤 Uploading:**
- Keep CSV files under 50MB for best performance
- Use standard column names (spaces OK—auto-normalized)
- Mixed data types are OK—AI handles conversion intelligently

**🤖 AI Analysis:**
- Lower temperature (0.3–0.5) for consistent cleaning
- Higher temperature (0.7–0.9) for creative insights
- More MAX_TOKENS (2048–4096) for detailed analysis

**📊 Visualization:**
- Use "Regenerate" to re-run analysis with tuned settings
- Check "Column Descriptions" to understand AI's interpretation
- Hover over charts for interactive details (Plotly tooltips)

**🗂️ Archive:**
- Search by dataset name (AI-generated) or original filename
- Metadata persists indefinitely—safe to re-load old datasets
- Use Archive to track analysis history across projects

## Architecture Overview

AutoVisual AI follows a layered architecture for maintainability and scalability:

```mermaid
graph TB
    subgraph UI["🎨 UI Layer (Streamlit)"]
        A["app.py<br/>Home Page"]
        B["01_Insight_Lab.py<br/>Charts & Analysis"]
        C["02_Archive.py<br/>Dataset History"]
    end
    
    subgraph Orchestration["⚙️ Orchestration Layer"]
        D["app_handlers.py<br/>• Session State<br/>• API Bootstrap<br/>• File Processing<br/>• Error Handling"]
    end
    
    subgraph AI["🤖 AI Layer"]
        E["ai_engine.py<br/>• Gemini API Client<br/>• Model Fallback<br/>• Cleaning Instructions<br/>• Insights Generation"]
    end
    
    subgraph Data["💾 Data Layer"]
        F["data_utils.py<br/>• File I/O<br/>• CSV/Excel/JSON<br/>• Metadata Persistence<br/>• History Scanning"]
    end
    
    subgraph Storage["📁 Storage"]
        G["data/raw/"]
        H["data/cleaned/"]
        I["exports/plots/"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    E --> F
    F --> G
    F --> H
    F --> I
```

**Responsibilities:**
- **UI Layer**: Multi-page navigation, user input, chart rendering
- **Orchestration**: Cross-page state, bootstrap, processing pipeline, uploader
- **AI Layer**: Gemini API communication, model selection, instruction generation
- **Data Layer**: File reading/writing, format handling, persistence
- **Storage**: Local file system organization

## Component Details

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| **app.py** | Entry point & Home | `init_session_state()`, `render_home()` |
| **app_handlers.py** | Session & processing | `ensure_app_session_state()`, `bootstrap_api_from_env()`, `process_file()`, `render_dataset_uploader()` |
| **ai_engine.py** | Gemini integration | `GeminiEngine`, `generate_cleaning_instructions()`, `generate_insights()`, `apply_ai_cleaning()` |
| **data_utils.py** | I/O & persistence | `ingest_file()`, `save_metadata()`, `load_metadata()`, `get_dataset_history()` |
| **Insight_Lab.py** | Visualization hub | Chart rendering, metadata display, dataset selector |
| **Archive.py** | History search | Search, load, switch active dataset |

## Processing Flow (Step-by-Step)

```mermaid
sequenceDiagram
    actor User
    participant UI as Insight Lab
    participant Handler as app_handlers
    participant AI as ai_engine
    participant Storage as data_utils
    participant DB as Files
    
    User->>UI: Upload CSV
    UI->>Handler: process_file(file)
    Handler->>Storage: ingest_file()
    Storage->>DB: Save data/raw/
    Handler->>AI: generate_cleaning_instructions()
    AI-->>Handler: issues, steps, dtypes
    Handler->>Storage: apply_ai_cleaning()
    Storage->>DB: Save data/cleaned/
    Handler->>AI: generate_insights()
    AI-->>Handler: gist, charts, insights
    Handler->>Storage: save_metadata()
    Storage->>DB: Save exports/plots/
    Handler-->>UI: ✅ Complete
    UI->>UI: Display results
```

## Development Notes

**For Contributors:**

1. **Session State**: All pages access shared state via `st.session_state`. Keys are initialized in `app.py:init_session_state()`. Add new keys here, not in individual pages.

2. **API Bootstrap**: Always call `ensure_app_session_state()` at page start. This guarantees cross-page consistency even if user enters via non-Home page.

3. **File Paths**: Use `data/raw/`, `data/cleaned/`, `exports/plots/` exclusively. Never hardcode absolute paths—use `pathlib.Path()` for cross-platform compatibility.

4. **Error Handling**: Wrap file I/O in try-except. Display user-friendly errors in `st.error()`, not stack traces. Log technical details to console.

5. **Testing**: Check [Development_Journey.md](PROJECT_DOCUMENTATION/Development_Journey.md) for known issues and workarounds.

**Codebase Inventory:**
- **Phase 1–7 tracked** in [Development_Journey.md](PROJECT_DOCUMENTATION/Development_Journey.md)
- **Current system architecture** in [plan.md](plan.md) (update if making structural changes)
- **Implementation details** in code comments (read carefully before modifying)

## Performance Notes

- **First Load**: ~2–3 seconds (API initialization)
- **File Processing**: Proportional to file size; typically 10–30 seconds for <10MB files
- **Metadata Reuse**: <1 second (no re-computation when loading from Archive)
- **Chart Rendering**: Fast (<200ms) with Plotly's efficient rendering

**Optimization Tips:**
- Use `@st.cache_data` for expensive operations (already done in data loading)
- Avoid re-processing same file—use Archive instead
- Keep temperature/tokens reasonable to avoid timeout errors

## License

This project is provided as-is 

## Support & Contributing

For issues, feature requests, or contributions:
1. Document the problem (steps to reproduce, error message, environment)
2. Check [Troubleshooting](#troubleshooting) section
3. Review existing issues in project repository
4. Create a detailed issue or pull request

## Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Google Gemini API Docs](https://ai.google.dev/docs)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Plotly Python Docs](https://plotly.com/python/)
- [Project Development Journey](PROJECT_DOCUMENTATION/Development_Journey.md)
- [System Architecture & Operational Guide](plan.md)

---

**Happy analyzing! 🚀**