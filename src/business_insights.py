# cspell:ignore kpis selectbox barmode
import streamlit as st
import pandas as pd
import plotly.express as px  # type: ignore
import plotly.graph_objects as go  # type: ignore
from pathlib import Path
import os

class BusinessInsights:
    def __init__(self):
        self.data = None

    def load_data(self, uploaded_file):
        """Load data from uploaded file"""
        try:
            if uploaded_file.name.endswith('.csv'):
                self.data = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                self.data = pd.read_excel(uploaded_file)
            else:
                st.error("Unsupported file format. Please upload CSV or Excel files.")
                return False
            return True
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return False

    @st.cache_data
    def get_overview(_self):
        """Get basic data overview"""
        if _self.data is None:
            return None

        numeric_cols = _self.data.select_dtypes(include=['number']).columns
        return {
            'shape': _self.data.shape,
            'columns': list(_self.data.columns),
            'dtypes': _self.data.dtypes.to_dict(),
            'missing_values': _self.data.isnull().sum().to_dict(),
            'numeric_columns': numeric_cols.tolist(),
            'categorical_columns': _self.data.select_dtypes(include=['object']).columns.tolist()
        }

    @st.cache_data
    def generate_kpis(_self):
        """Generate basic KPIs for numeric columns"""
        if _self.data is None:
            return None

        numeric_cols = _self.data.select_dtypes(include=['number']).columns
        # Pre-compute stats for efficiency
        data_describe = _self.data[numeric_cols].describe()
        return {
            col: {
                'mean': data_describe.loc['mean', col],
                'median': _self.data[col].median(),
                'min': data_describe.loc['min', col],
                'max': data_describe.loc['max', col],
                'std': data_describe.loc['std', col]
            }
            for col in numeric_cols
        }
def _render_histogram(insights, overview):
    """Render density heatmap chart"""
    numeric_cols = overview['numeric_columns']
    if len(numeric_cols) >= 2:
        col_x = st.selectbox("Select X-axis column:", numeric_cols, key='hist_x')
        col_y = st.selectbox("Select Y-axis column:", numeric_cols, key='hist_y')
        fig = px.density_heatmap(insights.data, x=col_x, y=col_y, title=f"3D Density Heatmap: {col_x} vs {col_y}")
        st.plotly_chart(fig)
    else:
        st.warning("Need at least 2 numeric columns for 3D histogram.")

def _render_scatter_plot(insights, overview):
    """Render 3D scatter plot chart"""
    if len(numeric_cols := overview['numeric_columns']) >= 3:
        col_x = st.selectbox("X-axis:", numeric_cols, key='scatter_x')
        col_y = st.selectbox("Y-axis:", numeric_cols, key='scatter_y')
        col_z = st.selectbox("Z-axis:", numeric_cols, key='scatter_z')
        fig = px.scatter_3d(insights.data, x=col_x, y=col_y, z=col_z, title=f"3D Scatter Plot: {col_x}, {col_y}, {col_z}")
        st.plotly_chart(fig)
    else:
        st.warning("Need at least 3 numeric columns for 3D scatter plot.")

def _render_box_plot(insights, overview):
    """Render 3D box plot equivalent - interactive scatter with size"""
    numeric_cols = overview['numeric_columns']
    if len(numeric_cols) >= 3:
        col_x = st.selectbox("X-axis:", numeric_cols, key='box_x')
        col_y = st.selectbox("Y-axis:", numeric_cols, key='box_y')
        col_size = st.selectbox("Size column:", numeric_cols, key='box_size')
        fig = px.scatter(insights.data, x=col_x, y=col_y, size=col_size, title=f"Interactive Scatter with Size: {col_x}, {col_y}, Size: {col_size}")
        st.plotly_chart(fig)
    else:
        st.warning("Need at least 3 numeric columns for interactive scatter plot.")

def _create_and_display_bar_chart(insights, cat_col, num_col1, num_col2):
    """Create and display grouped bar chart"""
    fig = go.Figure(data=[
        go.Bar(name=num_col1, x=insights.data[cat_col], y=insights.data[num_col1]),
        go.Bar(name=num_col2, x=insights.data[cat_col], y=insights.data[num_col2])
    ])
    fig.update_layout(barmode='group', title=f"Grouped Bar Chart: {num_col1} & {num_col2} by {cat_col}")
    st.plotly_chart(fig)

def _render_bar_chart(insights, overview):
    """Render grouped bar chart"""
    cat_cols = overview['categorical_columns']
    numeric_cols = overview['numeric_columns']
    if cat_cols and len(numeric_cols) >= 2:
        cat_col = st.selectbox("Category column:", cat_cols, key='bar_cat')
        num_col1 = st.selectbox("Value column 1:", numeric_cols, key='bar_val1')
        num_col2 = st.selectbox("Value column 2:", numeric_cols, key='bar_val2')
        _create_and_display_bar_chart(insights, cat_col, num_col1, num_col2)
    else:
        st.warning("Need categorical column and at least 2 numeric columns for grouped bar chart.")

def _render_line_chart(insights, overview):
    """Render 3D line chart"""
    if len(numeric_cols := overview['numeric_columns']) >= 3:
        x_col = st.selectbox("X-axis:", numeric_cols, key='line_x')
        y_col = st.selectbox("Y-axis:", numeric_cols, key='line_y')
        z_col = st.selectbox("Z-axis:", numeric_cols, key='line_z')
        fig = px.line_3d(insights.data, x=x_col, y=y_col, z=z_col, title=f"3D Line Chart: {x_col}, {y_col}, {z_col}")
        st.plotly_chart(fig)
    else:
        st.warning("Need at least 3 numeric columns for 3D line chart.")

def _render_visualization(insights, overview):
    """Render data visualization section"""
    st.subheader("📊 Data Visualizations")

    # Chart type selection
    chart_type = st.selectbox(
        "Select chart type:",
        ["Density Heatmap", "3D Scatter Plot", "Interactive Scatter", "Grouped Bar Chart", "3D Line Chart"]
    )

    if chart_type == "3D Density Heatmap":
        _render_histogram(insights, overview)
    elif chart_type == "3D Scatter Plot":
        _render_scatter_plot(insights, overview)
    elif chart_type == "Interactive Scatter":
        _render_box_plot(insights, overview)
    elif chart_type == "Grouped Bar Chart":
        _render_bar_chart(insights, overview)
    elif chart_type == "3D Line Chart":
        _render_line_chart(insights, overview)
def _handle_data_loading(insights, uploaded_file):
    """Handle data loading and display success message"""
    if (success := insights.load_data(uploaded_file)):
        st.success(f"Data loaded successfully: {insights.data.shape[0]} rows × {insights.data.shape[1]} columns")
        return True
    return False

def _render_data_overview(insights, overview):
    """Render data overview section"""
    st.subheader("📋 Data Overview")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Rows", overview['shape'][0])
    with col2:
        st.metric("Total Columns", overview['shape'][1])
    with col3:
        st.metric("Numeric Columns", len(overview['numeric_columns']))

    # Data Preview
    st.subheader("🔍 Data Preview")
    st.dataframe(insights.data.head(10))

    # Column Information
    with st.expander("Column Details"):
        col_info = pd.DataFrame({
            'Column': overview['columns'],
            'Type': [str(overview['dtypes'][col]) for col in overview['columns']],
            'Missing Values': [overview['missing_values'][col] for col in overview['columns']]
        })
        st.dataframe(col_info)

def _handle_csv_export(insights, uploaded_file):
    """Handle CSV export functionality"""
    if st.button("Download Processed Data as CSV"):
        csv = insights.data.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"{uploaded_file.name.split('.')[0]}_processed.csv",
            mime="text/csv"
        )
def _render_insights_content(insights, overview, uploaded_file):
    """Render the main insights content after data loading"""
    # _render_data_overview(insights, overview)  # already called in caller

    # KPIs
    st.subheader("📈 Key Performance Indicators")
    if (kpis := insights.generate_kpis()):
        for col, metrics in kpis.items():
            with st.expander(f"KPI for {col}"):
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1:
                    st.metric("Mean", f"{metrics['mean']:.2f}")
                with col2:
                    st.metric("Median", f"{metrics['median']:.2f}")
                with col3:
                    st.metric("Min", f"{metrics['min']:.2f}")
                with col4:
                    st.metric("Max", f"{metrics['max']:.2f}")
                with col5:
                    st.metric("Std Dev", f"{metrics['std']:.2f}")

    # Visualization
    _render_visualization(insights, overview)

    # Export options
    st.subheader("💾 Export Options")
    _handle_csv_export(insights, uploaded_file)


def render_business_insights():
    """Render business insights dashboard"""
    st.title("📊 Business Insights Dashboard")

    insights = BusinessInsights()

    # File upload
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file for analysis",
        type=['csv', 'xlsx', 'xls']
    )

    if uploaded_file is not None and _handle_data_loading(insights, uploaded_file):
        if (overview := insights.get_overview()):
            _render_data_overview(insights, overview)
            _render_insights_content(insights, overview, uploaded_file)