Development Plan: AutoVisual AI

Project Goal: An automated data visualization pipeline that leverages Gemini AI to clean raw datasets, generate insights, and produce professional charts via Streamlit.

1. Concept & Pipeline Architecture

The application is designed as a "Linear Intelligence Pipeline" where human data entry meets AI-driven analysis.

The Pipeline Flow:

Ingestion: User uploads CSV, Excel, or JSON via the sidebar.

Standardization: All formats are converted to a standard CSV format and stored in a raw/ directory.

AI Sanitization: A sample of the data (head, tail, and stats) is sent to Gemini. The AI returns cleaning instructions or code snippets to handle nulls, outliers, and formatting.

AI Heuristics & Insight Caching: - Gemini analyzes the cleaned schema to create a "Gist" (summary) and suggests chart mappings.

New: These insights (Gist + Chart Metadata) are saved as a metadata.json file in the dataset's export folder.

Execution: The app renders interactive Plotly charts and static Matplotlib/Seaborn images.

Persistence: Both raw and cleaned datasets, along with generated images and the AI metadata, are saved to the local file system for the History page.

2. Tech-Stack

| Layer | Technology |
| Frontend/UI | Streamlit (Multi-page setup) |
| Orchestration | Python 3.10+ |
| AI Engine | Google Gemini API (gemini-1.5-flash) |
| Data Processing | Pandas, Openpyxl, Standard JSON |
| Visualization | Plotly (Interactive), Seaborn & Matplotlib (Static) |
| Storage | Local File System (Structured directory: /data/raw, /data/cleaned, /exports/plots) |

3. Development Phases

Phase 1: Environment & UI Scaffolding

Structure: Create the Streamlit multi-page directory (app.py and a pages/ folder).

Global Sidebar: Implement a persistent sidebar for API Key input and file uploading.

Navigation Logic: Implement a "Session State" handler that knows if we are looking at a "New" upload or an "Archive" selection.

Phase 2: Data Handling & "Gemini-Clean" Engine

Format Converter: Standardize all uploads to CSV in data/raw/ with a unique dataset_id.

Cleaning Logic: Execute Gemini-instructed cleaning and save the output to data/cleaned/.

Phase 3: AI Insights & Metadata Persistence (The "No-Call" Logic)

Insight Generation: Gemini generates the "Gist" and "Chart Suggestions".

Metadata Storage: - Save the AI's response into exports/plots/[dataset_id]/metadata.json.

This file prevents the need for future AI calls when revisiting this dataset.

The "Regenerate" Feature: On the Insight Lab page, provide a "Re-Profile Data" button that clears the metadata.json and forces a fresh Gemini API call.

Phase 4: Visualization Hub (Page 2)

Dual Loading Mode:

Mode A (Cached): Load Gist and Chart Logic from metadata.json. Display saved PNGs from the export folder.

Mode B (Live): Generate new Plotly figures based on the current session data.

Export Logic: Ensure static images are updated if the user "Regenerates" the insights.

Phase 5: Archive & Retrieval (Page 3)

Selection Interface: Display a list/gallery of past datasets.

One-Click Recall: When a user clicks a past dataset:

Set the active_dataset_id in st.session_state.

Redirect the user to the Insight Lab.

The Insight Lab automatically detects the existing metadata.json and displays the summary/plots instantly.

4. Page Breakdown

Page 1: Data Center: Uploading, AI Cleaning, and "Raw vs. Cleaned" comparison.

Page 2: Insight Lab: - Displays the AI Gist.

Displays Saved Plots (no API call needed).

"Regenerate Analysis" button for fresh AI profiling.

Page 3: Archive: Searchable history. Clicking an entry "activates" it and moves the view to the Insight Lab.

5. Directory Structure Strategy

/project_root
├── app.py (Home/Upload)
├── pages/
│   ├── 01_Insight_Lab.py (Handles both Live & Cached views)
│   └── 02_Archive.py (Selection & History)
├── data/
│   ├── raw/ 
│   └── cleaned/ 
├── exports/
│   └── plots/
│       └── [dataset_id]/ 
│           ├── metadata.json (Stores Gist & Chart Suggestions)
│           ├── plot_1.png
│           └── plot_2.png
└── utils/
    ├── ai_engine.py
    └── data_utils.py

