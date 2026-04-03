# AutoVisual AI

AutoVisual AI is a Streamlit-based data analysis app that takes messy CSV/Excel/JSON files, applies AI-assisted cleaning, generates insights, and renders interactive charts.

It is designed for a practical workflow:
- Upload a dataset
- Run AI-guided cleaning and profiling
- Review insights and suggested visualizations
- Re-open historical datasets from archive without redoing all steps

## Key Features

- AI-assisted data cleaning using Gemini
- Automatic dtype conversion from AI `recommended_dtypes`
- Robust handling of messy quoted values during cleaning
- AI-generated dataset naming and metadata persistence
- Interactive Insight Lab with chart suggestions and live chart rendering
- Zig-zag chart layout with full-row rendering for selected chart types
- Multi-page navigation: Home, Insight Lab, Archive
- Duplicate filename upload restriction
- Dataset uploader available on all pages

## Tech Stack

- Python 3.12+
- Streamlit
- Pandas
- Plotly
- Google Gemini (`google-genai`)
- OpenPyXL (Excel support)
- python-dotenv

## Project Structure

```text
py-auto-visual-ai/
├── app.py
├── pages/
│   ├── 01_Insight_Lab.py
│   └── 02_Archive.py
├── utils/
│   ├── ai_engine.py
│   ├── app_handlers.py
│   └── data_utils.py
├── data/
│   ├── raw/
│   └── cleaned/
├── exports/
│   └── plots/
│       └── <dataset_id>/
│           └── metadata.json
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Setup

### 1. Clone and open workspace

```bash
git clone <your-repo-url>
cd py-auto-visual-ai
```

### 2. Create and activate virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in project root:

```env
GEMINI_API_KEY=your_api_key_here
DEFAULT_MODEL=gemini-2.5-flash-lite
TEMPERATURE=0.7
MAX_TOKENS=2048
```

Notes:
- `GEMINI_API_KEY` is required for AI cleaning and insights.
- API initialization can happen automatically from `.env` or manually from Configuration tab.

## Run the App

```bash
streamlit run app.py
```

## How to Use

### Home

- Configure API in the `Configuration` tab.
- Upload and process dataset from sidebar.

### Insight Lab

- Select active dataset from sidebar dataset selector.
- View:
	- AI Gist
	- Key insights
	- Suggested charts
	- Column descriptions
	- Data preview
- Regenerate analysis if needed.

### Archive

- Search historical datasets by filename, dataset ID, or gist.
- Load any dataset into Insight Lab.

## Data Flow

1. Ingest file (`csv`, `xlsx`, `xls`, `json`)
2. Save raw data to `data/raw/`
3. Request cleaning instructions from AI
4. Apply cleaning + dtype conversion
5. Save cleaned data to `data/cleaned/`
6. Request insights and chart suggestions
7. Save metadata to `exports/plots/<dataset_id>/metadata.json`

## Metadata Contents

Each dataset metadata file includes:
- `dataset_id`
- `filename`
- `dataset_name` (AI-generated)
- `shape_raw`, `shape_cleaned`
- `gist`
- `column_mappings`
- `suggested_charts`
- `key_insights`
- `cleaning_instructions`
- `timestamp`

## Current Safeguards

- Reject duplicate uploads by filename.
- Handle mixed utility return signatures safely.
- Normalize noisy column names and quoted cell values before conversion.
- Fallback from cleaned data to raw data for chart preview when needed.

## Troubleshooting

### API initialized but model call fails

- Confirm `GEMINI_API_KEY` is valid.
- Re-initialize from Configuration tab.
- Ensure internet access is available.

### No dataset in Insight Lab

- Process a file on Home first, or load one from Archive/Insight Lab selector.

### Chart cannot render

- Some AI suggestions may refer to missing/invalid columns.
- Check cleaned data preview and metadata chart mapping fields.

## Development Notes

- Development journey is documented in:
	- `PROJECT_DOCUMENTATION/Development_Journey.md`

## License

Add your preferred license (MIT, Apache-2.0, etc.) in this section.
