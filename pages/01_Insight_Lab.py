"""Insight Lab page for reviewing metadata and saved datasets."""

import plotly.express as px
import random
import streamlit as st

from utils.app_handlers import bootstrap_api_from_env, render_dataset_uploader
from utils.data_utils import (
    clear_metadata,
    get_dataset_history,
    load_cleaned_data,
    load_metadata,
    load_raw_data,
)


def _unpack_result(result):
    """Handle both 2-item and 3-item helper return values."""
    if len(result) == 2:
        return result[0], True, result[1]
    if len(result) == 3:
        return result
    raise ValueError(f"Unexpected helper result shape: {len(result)}")


def _get_chart_figure(df, chart):
    """Build a Plotly figure from a suggested chart spec."""
    chart_type = str(chart.get("chart_type", "")).strip().lower()
    x_col = chart.get("x_column")
    y_col = chart.get("y_column")

    has_x = bool(x_col) and x_col in df.columns
    has_y = bool(y_col) and y_col in df.columns

    numeric_cols = [col for col in df.columns if str(df[col].dtype).startswith(("int", "float"))]

    if "line" in chart_type and has_x and has_y:
        return px.line(df, x=x_col, y=y_col, title=chart.get("title", "Line Chart")), ""

    if "scatter" in chart_type and has_x and has_y:
        return px.scatter(df, x=x_col, y=y_col, title=chart.get("title", "Scatter Plot")), ""

    if "bar" in chart_type and has_x and has_y:
        return px.bar(df, x=x_col, y=y_col, title=chart.get("title", "Bar Chart")), ""

    if "bar" in chart_type and has_x and not has_y:
        value_counts = df[x_col].astype("string").value_counts(dropna=False).reset_index()
        value_counts.columns = [x_col, "count"]
        return px.bar(value_counts, x=x_col, y="count", title=chart.get("title", "Bar Chart")), ""

    if "hist" in chart_type:
        target = x_col if has_x else (numeric_cols[0] if numeric_cols else None)
        if target:
            return px.histogram(df, x=target, title=chart.get("title", "Histogram")), ""
        return None, "No suitable numeric column found for histogram"

    if "box" in chart_type:
        target = y_col if has_y else (x_col if has_x else (numeric_cols[0] if numeric_cols else None))
        if target:
            return px.box(df, y=target, title=chart.get("title", "Box Plot")), ""
        return None, "No suitable numeric column found for box plot"

    if "pie" in chart_type:
        if has_x and has_y:
            return px.pie(df, names=x_col, values=y_col, title=chart.get("title", "Pie Chart")), ""
        if has_x:
            value_counts = df[x_col].value_counts().reset_index()
            value_counts.columns = [x_col, "count"]
            return px.pie(value_counts, names=x_col, values="count", title=chart.get("title", "Pie Chart")), ""
        return None, "No suitable categorical column found for pie chart"

    if has_x and has_y:
        return px.bar(df, x=x_col, y=y_col, title=chart.get("title", "Chart")), ""

    return None, "Unsupported chart config or missing required columns"


def _build_palette():
    """Build a randomized qualitative palette for visual variety."""
    palette = (
        px.colors.qualitative.Bold
        + px.colors.qualitative.Vivid
        + px.colors.qualitative.Safe
        + px.colors.qualitative.Set3
    )
    return random.sample(palette, k=len(palette))


def _trace_point_count(trace) -> int:
    for attr in ("x", "y", "labels", "values"):
        values = getattr(trace, attr, None)
        if values is not None:
            try:
                return len(values)
            except Exception:
                continue
    return 0


def _apply_vibrant_colors(figure, seed_key: str):
    """Apply multi-color styling so charts do not default to a single base color."""
    palette = _build_palette()
    figure.update_layout(colorway=palette)

    for trace_index, trace in enumerate(figure.data):
        base_color = palette[trace_index % len(palette)]
        trace_type = getattr(trace, "type", "")
        points = _trace_point_count(trace)

        if trace_type in ("pie", "sunburst", "treemap", "funnelarea"):
            try:
                if hasattr(trace, "marker") and points > 1:
                    trace.marker.colors = [palette[i % len(palette)] for i in range(points)]
                continue
            except Exception:
                pass

        if trace_type in ("bar", "histogram", "scatter", "box", "violin"):
            try:
                if hasattr(trace, "marker"):
                    if points > 1 and points <= 500:
                        trace.marker.color = [palette[i % len(palette)] for i in range(points)]
                    elif getattr(trace.marker, "color", None) is None:
                        trace.marker.color = base_color
                    trace.marker.line = dict(width=0.6, color="rgba(255,255,255,0.25)")
            except Exception:
                pass

        if hasattr(trace, "line"):
            try:
                if getattr(trace.line, "color", None) is None:
                    trace.line.color = base_color
            except Exception:
                pass


def _render_chart_info(chart):
    """Render chart metadata block."""
    st.markdown(f"**Type:** {chart.get('chart_type', 'N/A')}")
    st.markdown(f"**X Axis:** {chart.get('x_column', 'N/A')}")
    st.markdown(f"**Y Axis:** {chart.get('y_column', 'N/A')}")
    st.caption(chart.get("description", "No description available"))


def _is_full_row_chart(chart_type: str) -> bool:
    full_row_tokens = ("hist", "box", "heatmap", "violin", "area")
    chart_type = str(chart_type).lower()
    return any(token in chart_type for token in full_row_tokens)


st.set_page_config(page_title="Insight Lab", page_icon="📊", layout="wide")
bootstrap_api_from_env()

st.title("📊 Insight Lab")
st.markdown("AI-generated insights and visualizations for your dataset")

if "active_dataset_id" not in st.session_state:
    st.session_state.active_dataset_id = None

with st.sidebar:
    st.header("📁 Dataset Selector")
    history = get_dataset_history()
    dataset_rows = [item for item in history if item.get("dataset_id")]
    dataset_ids = [item.get("dataset_id") for item in dataset_rows]
    dataset_names = {
        item["dataset_id"]: item.get("dataset_name") or item.get("filename") or item["dataset_id"]
        for item in dataset_rows
    }
    dataset_labels = {
        item["dataset_id"]: f"{dataset_names[item['dataset_id']]} ({item['dataset_id']})"
        for item in dataset_rows
    }

    if dataset_ids:
        current_dataset = st.session_state.active_dataset_id
        default_index = dataset_ids.index(current_dataset) if current_dataset in dataset_ids else 0
        selected_dataset = st.selectbox(
            "Select dataset",
            options=dataset_ids,
            index=default_index,
            format_func=lambda dataset_id: dataset_labels.get(dataset_id, dataset_id),
        )

        if st.button("Use selected dataset", use_container_width=True):
            st.session_state.active_dataset_id = selected_dataset
            st.rerun()

        active_id = st.session_state.active_dataset_id
        active_name = dataset_names.get(active_id, active_id)
        st.caption(f"Active: {active_name}")
    else:
        st.info("No datasets found yet. Process one from Home first.")

    st.divider()
    render_dataset_uploader(section_title="Upload Dataset")

if "active_dataset_id" not in st.session_state or not st.session_state.active_dataset_id:
    st.warning("⚠️ No active dataset. Please upload a file on the Home page first.")
else:
    dataset_id = st.session_state.active_dataset_id
    df_cleaned_data, clean_ok, clean_err = _unpack_result(load_cleaned_data(dataset_id))
    df_raw_data, raw_ok, raw_err = _unpack_result(load_raw_data(dataset_id))
    df_for_charts = df_cleaned_data if clean_ok and df_cleaned_data is not None else None

    if df_for_charts is None and raw_ok and df_raw_data is not None:
        df_for_charts = df_raw_data

    col_left, col_right = st.columns([3, 1])
    with col_left:
        st.info(f"📊 Active Dataset: `{dataset_id}`")
    with col_right:
        if st.button("🔄 Regenerate Analysis", use_container_width=True):
            success, error = clear_metadata(dataset_id)
            if success:
                st.success("✅ Metadata cleared. Re-run processing on the Home page.")
            else:
                st.error(f"Error: {error}")

    st.divider()

    metadata, load_success, load_error = _unpack_result(load_metadata(dataset_id))
    (
        tab_gist,
        tab_insights,
        tab_charts,
        tab_columns,
        tab_preview,
    ) = st.tabs(
        [
            "📋 AI Gist",
            "💡 Key Insights",
            "📊 Suggested Chart Types",
            "🏷️ Column Descriptions",
            "📑 Data Preview",
        ]
    )

    with tab_gist:
        if load_success and metadata:
            st.info(metadata.get("gist", "No description available"))
        else:
            st.warning(load_error or "No cached insights found.")

    with tab_insights:
        if load_success and metadata:
            insights = metadata.get("key_insights", [])
            if insights:
                for index, insight in enumerate(insights, 1):
                    st.markdown(f"{index}. {insight}")
            else:
                st.info("No key insights available")
        else:
            st.warning(load_error or "No cached insights found.")

    with tab_charts:
        if load_success and metadata:
            suggested_charts = metadata.get("suggested_charts", [])
            if suggested_charts:
                if df_for_charts is None:
                    st.warning(clean_err or raw_err or "Dataset not available to render charts")
                else:
                    for index, chart in enumerate(suggested_charts):
                        title = chart.get("title", chart.get("chart_type", "Chart"))
                        figure, chart_error = _get_chart_figure(df_for_charts, chart)
                        if figure is None:
                            st.warning(f"{title}: {chart_error}")
                            continue

                        _apply_vibrant_colors(figure, f"{dataset_id}-{index}-{title}")

                        if _is_full_row_chart(chart.get("chart_type", "")):
                            st.markdown(f"### {title}")
                            st.plotly_chart(
                                figure,
                                use_container_width=True,
                                key=f"full_chart_{dataset_id}_{index}",
                            )
                            _render_chart_info(chart)
                            st.divider()
                            continue

                        text_first = index % 2 == 0
                        col_a, col_b = st.columns([1, 1])
                        info_col = col_a if text_first else col_b
                        plot_col = col_b if text_first else col_a

                        with info_col:
                            st.markdown(f"### {title}")
                            _render_chart_info(chart)

                        with plot_col:
                            st.plotly_chart(
                                figure,
                                use_container_width=True,
                                key=f"zigzag_chart_{dataset_id}_{index}",
                            )

                        st.divider()
            else:
                st.info("No chart suggestions available")
        else:
            st.warning(load_error or "No cached insights found.")

    with tab_columns:
        if load_success and metadata:
            column_mappings = metadata.get("column_mappings", {})
            if column_mappings:
                for column, description in column_mappings.items():
                    st.markdown(f"- **{column}**: {description}")
            else:
                st.info("No column descriptions available")
        else:
            st.warning(load_error or "No cached insights found.")

    with tab_preview:
        if clean_ok and df_cleaned_data is not None:
            st.dataframe(df_cleaned_data.head(10), use_container_width=True)
        else:
            if raw_ok and df_raw_data is not None:
                st.dataframe(df_raw_data.head(10), use_container_width=True)
            else:
                st.error(clean_err or raw_err or "Could not load data preview")
