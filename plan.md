AutoVisual AI - Current System Plan (Developer + AI Guide)

Purpose
- This document describes the current implementation of AutoVisual AI.
- It is written so both human developers and coding agents can understand how the system works, where logic lives, and how to extend it safely.

Project Objective
- Build a multi-page Streamlit app that:
  - Ingests CSV/Excel/JSON datasets.
  - Uses Gemini to generate cleaning instructions and analytical insights.
  - Cleans and stores data locally.
  - Persists AI metadata for reuse.
  - Provides interactive exploration through Insight Lab and Archive pages.

Current High-Level Architecture
- UI Layer (Streamlit pages)
  - app.py: Home + Configuration entry point, navigation registration.
  - pages/01_Insight_Lab.py: Insight/visualization page with dataset selector.
  - pages/02_Archive.py: Searchable dataset history with load action.
- Orchestration Layer
  - utils/app_handlers.py: Session bootstrap, API init, uploader, processing pipeline.
- AI Layer
  - utils/ai_engine.py: Gemini client, model fallback, prompt calls, cleaning application.
- Data Layer
  - utils/data_utils.py: Ingest/load/save for raw, cleaned, metadata, history.
  - Local folders: data/raw, data/cleaned, exports/plots/<dataset_id>/metadata.json.

Runtime Navigation Design
- app.py uses Streamlit navigation API when available:
  - Home (default)
  - Insight Lab
  - Archive
- Fallback behavior:
  - If navigation API is unavailable, app renders Home directly.

Session State Contract
- Common keys initialized in both app.py and handlers:
  - initialized: bool
  - api_key: str | None
  - active_dataset_id: str | None
  - current_df_raw: DataFrame | None
  - current_df_cleaned: DataFrame | None
  - selected_model: str
  - temperature: float
  - max_tokens: int
  - env_bootstrap_done: bool

API Initialization Strategy (Current)
- Primary function: bootstrap_api_from_env() in utils/app_handlers.py
- Behavior:
  - If singleton Gemini engine already exists: mark initialized True.
  - Else try session api_key, then GEMINI_API_KEY from .env.
  - Initialize once and sync session state.
- Recovery behavior during processing:
  - If session says initialized but engine is missing, process_file() attempts re-initialize automatically.

Core Processing Pipeline
- Entry: render_dataset_uploader() -> process_file(uploaded_file)
- Steps:
  1) Ingest file via ingest_file().
  2) Save raw CSV to data/raw/<dataset_id>.csv.
  3) Generate cleaning instructions from Gemini.
  4) Apply AI cleaning rules in apply_ai_cleaning().
  5) Save cleaned CSV to data/cleaned/<dataset_id>.csv.
  6) Generate insights + chart suggestions from Gemini.
  7) Generate AI dataset name.
  8) Persist metadata.json in exports/plots/<dataset_id>/.

Data Quality and Cleaning Design
- apply_ai_cleaning() currently performs:
  - Column name normalization (trim/quote cleanup).
  - Text sanitation for quoted/noisy values.
  - Numeric extraction for noisy strings before int/float conversion.
  - Conversion based on AI recommended_dtypes.
  - convert_dtypes() normalization pass.
  - Missing value handling (numeric median + categorical mode).
  - Duplicate row removal.

Metadata Contract (Current)
- metadata.json includes:
  - dataset_id
  - filename
  - dataset_name (AI-generated with fallback)
  - shape_raw
  - shape_cleaned
  - gist
  - column_mappings
  - suggested_charts
  - key_insights
  - cleaning_instructions
  - timestamp (added by save_metadata when absent)

Page-Level Workflows

Home (app.py)
- Tab 1: Home overview and quick flow.
- Tab 2: Configuration panel for API key initialization.
- Sidebar: dataset uploader/process action.

Insight Lab (pages/01_Insight_Lab.py)
- Sidebar:
  - Dataset selector using history metadata.
  - Active dataset label prefers metadata.dataset_name.
  - Uploader is available here too.
- Main body:
  - Active dataset + Regenerate Analysis action.
  - Tabs: Gist, Key Insights, Suggested Charts, Column Descriptions, Data Preview.
- Charts:
  - Supports line/scatter/bar/hist/box/pie with fallbacks.
  - Zig-zag layout for standard cards.
  - Full-row mode for selected chart types.
  - Randomized multi-color styling.

Archive (pages/02_Archive.py)
- Search by filename / dataset_id / gist.
- Load selected dataset into session and switch to Insight Lab.
- Uploader also present in sidebar.

Upload Restriction Rule
- Same filename cannot be uploaded multiple times.
- Implemented in render_dataset_uploader() by checking history filenames case-insensitively.

File and Folder Strategy
- data/raw: canonical raw CSV storage.
- data/cleaned: post-cleaning CSV storage.
- exports/plots/<dataset_id>: metadata + chart artifacts.

Current Model Strategy
- ai_engine.py tries model fallback list in order:
  - gemini-2.5-flash-lite
  - gemini-2.5-flash
  - gemini-2.0-flash-lite
  - gemini-2.0-flash
  - gemini-1.5-flash
- Caches working models and skips known failed models per runtime.

Operational Notes for Developers
- Keep data_utils.py as the single source of truth for helper signatures.
- Any change in helper return tuple shape must be reflected in app_handlers unpack logic.
- Prefer adding pipeline changes in app_handlers.py, not directly in page files.
- Keep metadata backward compatible where possible (new keys optional with fallbacks).

Operational Notes for AI Agents
- Before changing pipeline behavior, inspect:
  - app.py
  - utils/app_handlers.py
  - utils/ai_engine.py
  - utils/data_utils.py
  - pages/01_Insight_Lab.py
  - pages/02_Archive.py
- Preserve session-state keys and metadata keys unless migration logic is added.
- Validate all touched files with diagnostics after edits.

Known Improvement Backlog
- Extract hardcoded AI prompts from ai_engine.py into a dedicated prompt library module.
- Add automated tests for:
  - tuple signature compatibility
  - cleaning conversion behavior
  - metadata save/load integrity
- Add robust chart rendering fallbacks for more AI-suggested chart variants.

Quick Start Workflow Summary
- Configure API key (Home -> Configuration).
- Upload dataset (sidebar on any page).
- Process file.
- Open Insight Lab for AI summary/charts.
- Use Archive for recall and re-analysis.
