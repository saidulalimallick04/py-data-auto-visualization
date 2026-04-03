# Development Journey - AutoVisual AI

## Overview
This document tracks the phases and substeps completed while building and refining AutoVisual AI.

## Phase 1 - App Structure and Navigation
### 1.1 Core App Simplification
- Reduced oversized logic in app entry flow and centralized session initialization.
- Split responsibilities between app entry and handler modules for cleaner maintenance.

### 1.2 Multi-Page Definition
- Defined pages explicitly from app.py using Streamlit navigation.
- Added fallback behavior for environments where the page API is unavailable.

### 1.3 Home Experience Refinement
- Moved Configuration UI out of sidebar and into Home tab structure.
- Kept Home focused on workflow guidance and quick actions.

## Phase 2 - API and Model Reliability
### 2.1 Environment-First Initialization
- Added one-time bootstrap from .env to auto-initialize Gemini if key exists.
- Preserved manual Initialize flow for recovery or key updates.

### 2.2 Model Name Corrections
- Replaced invalid model IDs with valid Gemini model IDs.
- Aligned default model values across engine and environment settings.

### 2.3 Initialization Stability
- Improved error handling and readiness checks around engine access.
- Avoided false-positive initialized states when model init fails.

## Phase 3 - Data Utilities and Processing Hardening
### 3.1 Signature Compatibility Fixes
- Resolved tuple-shape mismatches between handler calls and utility returns.
- Added temporary unpack adapters to prevent runtime crashes.

### 3.2 Duplicate Legacy Code Removal
- Removed repeated legacy function block in utils/data_utils.py.
- Eliminated undefined ensure_directories references causing save failures.

### 3.3 Cleaning Pipeline Improvements
- Enforced dtype conversion based on AI recommended_dtypes before finalization.
- Added robust preprocessing for quoted/noisy values before numeric conversion.
- Normalized column names before applying conversion mapping.

## Phase 4 - Metadata and AI Enrichment
### 4.1 Metadata Persistence Workflow
- Ensured cleaned outputs and insight metadata are saved consistently.
- Maintained dataset-level metadata storage under exports/plots/<dataset_id>/metadata.json.

### 4.2 AI Dataset Naming
- Added AI step to generate a proper dataset name.
- Persisted dataset_name in metadata with fallback naming strategy.
- Surfaced AI-generated active dataset naming in Insight Lab sidebar.

## Phase 5 - Insight Lab UX and Visual Design
### 5.1 Sidebar Upgrades
- Added dataset selector in Insight Lab sidebar.
- Improved selector labels to show filename and then AI dataset name.

### 5.2 Suggested Charts Redesign
- Built zig-zag chart layout with alternating text/plot sides.
- Added full-row rendering mode for selected chart types.
- Moved chart info below full-row plots as requested.

### 5.3 Chart Rendering and Coloring
- Added dynamic chart creation for bar, scatter, line, box, histogram, and pie.
- Added fallback rendering for categorical bar suggestions with missing y-axis.
- Upgraded color logic to trace-type-aware assignment.
- Switched to randomized multi-color palettes for higher engagement.

## Phase 6 - Archive and Cross-Page Consistency
### 6.1 Archive Cleanup
- Removed repeated Archive page sections and unified into one clean flow.
- Standardized search and load behavior for dataset recall.

### 6.2 Uploader Everywhere
- Added shared dataset uploader to Home, Insight Lab, and Archive.
- Added shared session-state safety initialization for cross-page execution.

### 6.3 Upload Guardrails
- Enforced duplicate filename restriction to prevent repeated uploads of same file name.

## Phase 7 - Layout and Interaction Polishing
### 7.1 Control Alignment
- Positioned Regenerate Analysis button in the second column of a 3:1 row layout.

### 7.2 Messaging and Status Clarity
- Improved active dataset status messaging and fallback behaviors.
- Preserved user guidance for next-step flow to Insight Lab.

## Current Project State
- Multi-page app architecture is active and stable.
- AI-driven cleaning and insight generation pipeline is operational.
- Metadata-powered reuse and archive workflows are working.
- Insight Lab UX includes advanced chart layout, random colors, and richer sidebar controls.
- Data cleaning is significantly more resilient to messy real-world CSV formats.

## Next Suggested Phases
### 8.1 Testing and Validation
- Add automated tests for data_utils signatures and cleaning conversion rules.
- Add integration tests for metadata load/save and archive recall paths.

### 8.2 Performance and Caching
- Introduce selective caching for metadata and cleaned data reads.
- Add optional chart generation limits for large datasets.

### 8.3 Data Quality Rules
- Add configurable validation profiles (academic, finance, retail, etc.).
- Add optional strict mode for invalid-value rejection.
