import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import io

# Set page configuration
st.set_page_config(page_title="Data Analysis App", layout="wide", page_icon="📊")

# Initialize session state for background color
if 'bg_color' not in st.session_state:
    st.session_state.bg_color = '#f8fafc'
if 'gradient_color' not in st.session_state:
    st.session_state.gradient_color = '#e0eafc'
if 'show_color_picker' not in st.session_state:
    st.session_state.show_color_picker = False

# Custom CSS for styling with dynamic background color
st.markdown(f"""
    <style>
    body, .stApp {{
        background: linear-gradient(120deg, {st.session_state.bg_color} 0%, {st.session_state.gradient_color} 100%);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }}
    .main-header {{
        color: #388e3c;
        text-align: center;
        font-size: 2.5rem;
        margin-bottom: 1.5rem;
    }}
    .file-name-header {{
        color: #2c6b2f;
        text-align: center;
        font-size: 1.5rem;
        font-weight: bold;
        margin: 1rem 0;
        padding: 10px;
        background-color: #e8f5e9;
        border-radius: 8px;
    }}
    .section-header {{
        color: #2c6b2f;
        border-bottom: 2px solid #4CAF50;
        padding-bottom: 0.5rem;
        margin-top: 1.5rem;
        font-size: 1.8rem;
    }}
    .scroll-area {{
        max-height: 400px;
        overflow-y: auto;
        padding: 16px;
        margin: 12px 0;
        background: rgba(255,255,255,0.85);
        border-radius: 12px;
        box-shadow: 0 2px 12px 0 rgba(76,175,80,0.1);
    }}
    .info-box {{
        background-color: #e8f5e9;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }}
    .stButton>button {{
        background-color: #4CAF50;
        color: white;
        border: none;
        padding: 10px 20px;
        text-align: center;
        text-decoration: none;
        display: inline-block;
        font-size: 16px;
        margin: 4px 2px;
        cursor: pointer;
        border-radius: 8px;
        transition: all 0.3s;
    }}
    .stButton>button:hover {{
        background-color: #45a049;
        transform: scale(1.05);
    }}
    .column-type-btn {{
        background-color: #2196F3;
        color: white;
        border: none;
        padding: 8px 16px;
        text-align: center;
        text-decoration: none;
        display: inline-block;
        font-size: 14px;
        margin: 4px 2px;
        cursor: pointer;
        border-radius: 6px;
    }}
    .column-type-btn.active {{
        background-color: #0b7dda;
        font-weight: bold;
    }}
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 24px;
    }}
    .stTabs [data-baseweb="tab"] {{
        height: 50px;
        white-space: pre-wrap;
        background-color: #f0f2f6;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding: 10px 20px;
        font-weight: bold;
        font-size: 18px;
        color: #2c6b2f;
        transition: all 0.3s;
    }}
    .stTabs [data-baseweb="tab"]:hover {{
        background-color: #e0e0e0;
        transform: scale(1.05);
        color: #388e3c;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: #4CAF50;
        color: white;
    }}
    /* Custom color picker styling */
    .color-picker-label {{
        font-weight: bold;
        margin-bottom: 8px;
        color: #2c6b2f;
    }}
    </style>
""", unsafe_allow_html=True)

# App title
st.markdown("<h1 class='main-header'> Exploratory Data Analysis Dashboard</h1>", unsafe_allow_html=True)

# Background color customization button
if st.button("Change Background Color", key="bg_color_btn"):
    st.session_state.show_color_picker = not st.session_state.show_color_picker

# Show color picker if button is clicked
if st.session_state.show_color_picker:
    st.markdown("---")
    st.markdown("### Background Color Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        bg_color = st.color_picker("Primary Color", st.session_state.bg_color, key="bg_picker")
    
    with col2:
        gradient_color = st.color_picker("Gradient Color", st.session_state.gradient_color, key="gradient_picker")
    
    if st.button("Apply Colors", key="apply_colors_btn"):
        st.session_state.bg_color = bg_color
        st.session_state.gradient_color = gradient_color
        st.session_state.show_color_picker = False
        st.rerun()
    
    if st.button("Cancel", key="cancel_colors_btn"):
        st.session_state.show_color_picker = False
        st.rerun()

# File upload section
st.markdown("<h2 class='section-header'>Upload Your Data File</h2>", unsafe_allow_html=True)
uploaded_file = st.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx"])

# Initialize session state variables
if 'df' not in st.session_state:
    st.session_state.df = None
if 'df_clean' not in st.session_state:
    st.session_state.df_clean = None
if 'analysis_done' not in st.session_state:
    st.session_state.analysis_done = False
if 'numerical_cols' not in st.session_state:
    st.session_state.numerical_cols = []
if 'categorical_cols' not in st.session_state:
    st.session_state.categorical_cols = []
if 'show_numerical' not in st.session_state:
    st.session_state.show_numerical = True
if 'show_categorical' not in st.session_state:
    st.session_state.show_categorical = False
if 'basic_analysis_option' not in st.session_state:
    st.session_state.basic_analysis_option = "Show Data Overview"

# Function to load data
def load_data(file):
    try:
        if file.name.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)
        return df
    except Exception as e:
        st.error(f"Error reading file: {e}")
        return None

# Function to detect outliers using IQR method
def detect_outliers_iqr(column):
    Q1 = column.quantile(0.25)
    Q3 = column.quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    outliers = column[(column < lower_bound) | (column > upper_bound)]
    return outliers, lower_bound, upper_bound

# Function to detect outliers using Z-score method
def detect_outliers_zscore(column, threshold=3):
    z_scores = np.abs(stats.zscore(column.dropna()))
    outliers = column.dropna()[z_scores > threshold]
    return outliers, threshold

# Function to handle outliers
def handle_outliers(column, method='IQR', threshold=3):
    if method == 'IQR':
        Q1 = column.quantile(0.25)
        Q3 = column.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        # Cap the outliers
        cleaned = column.clip(lower_bound, upper_bound)
        
    elif method == 'Z-score':
        z_scores = np.abs(stats.zscore(column.dropna()))
        mean_val = column.mean()
        std_val = column.std()
        
        # Identify outliers
        outliers_mask = np.abs((column - mean_val) / std_val) > threshold
        
        # Cap the outliers
        upper_bound = mean_val + threshold * std_val
        lower_bound = mean_val - threshold * std_val
        cleaned = column.clip(lower_bound, upper_bound)
    
    return cleaned

# Function to create visualizations
def create_visualization(df, col, chart_type, second_col=None):
    try:
        if chart_type == "Histogram":
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.hist(df[col].dropna(), bins=20, color='#4CAF50', edgecolor='black', alpha=0.7)
            ax.set_xlabel(col)
            ax.set_ylabel('Frequency')
            ax.set_title(f'Histogram of {col}')
            
        elif chart_type == "Box Plot":
            fig, ax = plt.subplots(figsize=(8, 6))
            # Create horizontal box plot
            ax.boxplot(df[col].dropna(), vert=False)
            ax.set_xlabel(col)
            ax.set_title(f'Box Plot of {col}')
            
        elif chart_type == "Bar Chart":
            fig, ax = plt.subplots(figsize=(8, 6))
            value_counts = df[col].value_counts().head(10)
            ax.bar(value_counts.index.astype(str), value_counts.values, color='#2196F3')
            ax.set_xlabel(col)
            ax.set_ylabel('Count')
            ax.set_title(f'Bar Chart of {col}')
            plt.xticks(rotation=45)
            
        elif chart_type == "Pie Chart":
            fig, ax = plt.subplots(figsize=(8, 6))
            value_counts = df[col].value_counts().head(5)
            ax.pie(value_counts.values, labels=value_counts.index.astype(str), autopct='%1.1f%%')
            ax.set_title(f'Pie Chart of {col}')
            
        elif chart_type == "Line Chart":
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.plot(df[col].reset_index(drop=True), color='#FF5722')
            ax.set_xlabel('Index')
            ax.set_ylabel(col)
            ax.set_title(f'Line Chart of {col}')
            
        elif chart_type == "Scatter Plot" and second_col:
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.scatter(df[col], df[second_col], alpha=0.6, color='#9C27B0')
            ax.set_xlabel(col)
            ax.set_ylabel(second_col)
            ax.set_title(f'Scatter Plot: {col} vs {second_col}')
            
        elif chart_type == "Violin Plot":
            fig, ax = plt.subplots(figsize=(8, 6))
            sns.violinplot(y=df[col], ax=ax)
            ax.set_ylabel(col)
            ax.set_title(f'Violin Plot of {col}')
            
        elif chart_type == "Heatmap" and len(st.session_state.numerical_cols) > 1:
            fig, ax = plt.subplots(figsize=(10, 8))
            # Calculate correlation matrix
            corr = df[st.session_state.numerical_cols].corr()
            sns.heatmap(corr, annot=True, cmap='coolwarm', center=0, ax=ax)
            ax.set_title('Correlation Heatmap')
            
        elif chart_type == "Pair Plot" and len(st.session_state.numerical_cols) > 1:
            # For pair plot, we'll use seaborn and show a sample if dataset is large
            sample_size = min(100, len(df))
            sample_df = df[st.session_state.numerical_cols].sample(sample_size)
            g = sns.pairplot(sample_df)
            g.fig.suptitle('Pair Plot of Numerical Variables', y=1.02)
            return g.fig
                
        else:
            st.warning(f"Chart type '{chart_type}' is not suitable for column '{col}'")
            return None
            
        plt.tight_layout()
        return fig
        
    except Exception as e:
        st.error(f"Error creating visualization: {e}")
        return None

# Process uploaded file
if uploaded_file is not None:
    if st.session_state.df is None or not st.session_state.analysis_done:
        with st.spinner("Loading data..."):
            st.session_state.df = load_data(uploaded_file)
            st.session_state.df_clean = st.session_state.df.copy()
            
    if st.session_state.df is not None:
        df = st.session_state.df
        
        # Display file name at top center in bold
        st.markdown(f"<div class='file-name-header'> {uploaded_file.name}</div>", unsafe_allow_html=True)
        
        # Create tabs for different analysis sections
        tab1, tab2, tab3, tab4 = st.tabs([
            "Basic Data Analysis", 
            "Column Analysis", 
            "Outlier Analysis & Handling", 
            "Data Visualization"
        ])
        
        with tab1:
            st.markdown("<h2 class='section-header'>Basic Data Analysis</h2>", unsafe_allow_html=True)
            
            # Options for basic analysis
            analysis_options = [
                "Show Data Overview",
                "Show Missing Values", 
                "Show Statistical Summary"
                # "Show Data Information"
                
            ]
            
            st.session_state.basic_analysis_option = st.selectbox(
                "Select analysis type:",
                options=analysis_options,
                index=analysis_options.index(st.session_state.basic_analysis_option) if st.session_state.basic_analysis_option in analysis_options else 0
            )
            
            # Display the selected analysis
            if st.session_state.basic_analysis_option == "Show Data Overview":
                st.subheader("Data Overview")
                
                # Display shape in the overview section
                st.markdown(f"<div class='info-box'><b>Shape:</b> {df.shape[0]} rows × {df.shape[1]} columns</div>", unsafe_allow_html=True)
                
                # Let user specify number of rows to show
                n_rows = st.number_input("Number of rows to show:", min_value=1, max_value=100, value=5)
                
                overview_col1, overview_col2 = st.columns(2)
                
                with overview_col1:
                    st.write("**First {} rows:**".format(n_rows))
                    st.dataframe(df.head(n_rows))
                
                with overview_col2:
                    st.write("**Last {} rows:**".format(n_rows))
                    st.dataframe(df.tail(n_rows))
                
                st.write("**Data Types:**")
                st.write(df.dtypes)
                
            elif st.session_state.basic_analysis_option == "Show Missing Values":
                st.subheader("Missing Values Analysis")
                missing = df.isnull().sum()
                missing_percent = (missing / len(df)) * 100
                missing_df = pd.DataFrame({
                    'Missing Values': missing,
                    'Percentage (%)': missing_percent.round(2)
                })
                st.dataframe(missing_df[missing_df['Missing Values'] > 0])
                
                if missing.sum() == 0:
                    st.success("No missing values found in the dataset!")
                    
            elif st.session_state.basic_analysis_option == "Show Statistical Summary":
                st.subheader("Statistical Summary")
                st.write(df.describe())
                
            # elif st.session_state.basic_analysis_option == "Show Data Information":
            #     st.subheader("Data Information")
            #     buffer = []
            #     df.info(buf=lambda x: buffer.append(x))
            #     st.text("\n".join(buffer))
        
        with tab2:
            st.markdown("<h2 class='section-header'>Column Analysis</h2>", unsafe_allow_html=True)
            
            # Identify numerical and categorical columns
            st.session_state.numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            st.session_state.categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
            
            # Create buttons to toggle between numerical and categorical columns
            col_btn1, col_btn2 = st.columns(2)
            
            with col_btn1:
                if st.button("Numerical Columns", key="num_col_btn"):
                    st.session_state.show_numerical = True
                    st.session_state.show_categorical = False
                    
            with col_btn2:
                if st.button("Categorical Columns", key="cat_col_btn"):
                    st.session_state.show_numerical = False
                    st.session_state.show_categorical = True
            
            # Display the selected column type
            if st.session_state.show_numerical:
                st.write("**Numerical Columns:**")
                if st.session_state.numerical_cols:
                    for col in st.session_state.numerical_cols:
                        st.write(f"- {col}")
                else:
                    st.info("No numerical columns found")
                    
            if st.session_state.show_categorical:
                st.write("**Categorical Columns:**")
                if st.session_state.categorical_cols:
                    for col in st.session_state.categorical_cols:
                        st.write(f"- {col}")
                else:
                    st.info("No categorical columns found")
        
        with tab3:
            # Outlier analysis for numerical columns
            if st.session_state.numerical_cols:
                st.markdown("<h2 class='section-header'>Outlier Analysis & Handling</h2>", unsafe_allow_html=True)
                
                selected_num_col = st.selectbox("Select a numerical column for outlier analysis", st.session_state.numerical_cols)
                
                if selected_num_col:
                    outliers_iqr, lower_iqr, upper_iqr = detect_outliers_iqr(df[selected_num_col])
                    outliers_z, threshold_z = detect_outliers_zscore(df[selected_num_col])
                    
                    col6, col7 = st.columns(2)
                    
                    with col6:
                        st.write(f"**IQR Method Outliers** (Lower: {lower_iqr:.2f}, Upper: {upper_iqr:.2f}):")
                        st.write(f"Number of outliers: {len(outliers_iqr)}")
                        if len(outliers_iqr) > 0:
                            st.dataframe(outliers_iqr)
                    
                    with col7:
                        st.write(f"**Z-Score Method Outliers** (Threshold: {threshold_z}):")
                        st.write(f"Number of outliers: {len(outliers_z)}")
                        if len(outliers_z) > 0:
                            st.dataframe(outliers_z)
                    
                    # Outlier handling options
                    st.markdown("#### Handle Outliers")
                    
                    handle_col1, handle_col2, handle_col3 = st.columns(3)
                    
                    with handle_col1:
                        outlier_method = st.selectbox("Method", ["IQR", "Z-score"], key="outlier_method")
                    
                    with handle_col2:
                        if outlier_method == "Z-score":
                            threshold = st.slider("Z-score threshold", 2.0, 5.0, 3.0, 0.1, key="z_threshold")
                        else:
                            threshold = 1.5  # Default for IQR
                    
                    with handle_col3:
                        new_col_name = st.text_input("New column name", f"{selected_num_col}_no_outliers", key="new_col_name")
                    
                    if st.button("Handle Outliers", key="handle_outliers_btn"):
                        # Handle outliers
                        cleaned_data = handle_outliers(df[selected_num_col], method=outlier_method, threshold=threshold)
                        
                        # Add new column to the dataframe
                        st.session_state.df_clean[new_col_name] = cleaned_data
                        
                        # Update numerical columns list
                        if new_col_name not in st.session_state.numerical_cols:
                            st.session_state.numerical_cols.append(new_col_name)
                        
                        st.success(f"Created new column '{new_col_name}' with outliers handled!")
                        
                        # Show comparison
                        comp_col1, comp_col2 = st.columns(2)
                        
                        with comp_col1:
                            st.write("**Original Data**")
                            st.write(df[selected_num_col].describe())
                        
                        with comp_col2:
                            st.write("**Cleaned Data**")
                            st.write(st.session_state.df_clean[new_col_name].describe())
            else:
                st.info("No numerical columns found for outlier analysis")
        
        with tab4:
            # Visualization section
            st.markdown("<h2 class='section-header'>Data Visualization</h2>", unsafe_allow_html=True)
            
            # Let user select which dataframe to use for visualization
            vis_df_option = st.radio("Select data to visualize:", ["Original Data", "Cleaned Data"], horizontal=True)
            vis_df = st.session_state.df if vis_df_option == "Original Data" else st.session_state.df_clean
            
            # Let user select a column and chart type
            vis_col1, vis_col2 = st.columns(2)
            
            with vis_col1:
                all_columns = vis_df.columns.tolist()
                selected_vis_col = st.selectbox("Select a column to visualize", all_columns)
            
            with vis_col2:
                chart_options = []
                
                if selected_vis_col in st.session_state.numerical_cols:
                    chart_options = ["Histogram", "Box Plot", "Line Chart", "Violin Plot"]
                    # Add scatter plot option only if there are multiple numerical columns
                    if len(st.session_state.numerical_cols) > 1:
                        chart_options.append("Scatter Plot")
                    # Add heatmap and pair plot options
                    if len(st.session_state.numerical_cols) > 1:
                        chart_options.extend(["Heatmap", "Pair Plot"])
                elif selected_vis_col in st.session_state.categorical_cols:
                    chart_options = ["Bar Chart", "Pie Chart"]
                    
                selected_chart = st.selectbox("Select chart type", chart_options)
            
            # For scatter plot, let user select second column
            second_col = None
            if selected_chart == "Scatter Plot" and selected_vis_col in st.session_state.numerical_cols:
                num_cols = st.session_state.numerical_cols.copy()
                if selected_vis_col in num_cols:
                    num_cols.remove(selected_vis_col)
                second_col = st.selectbox("Select second column for scatter plot", num_cols)
            
            if selected_vis_col and selected_chart:
                if st.button("Generate Visualization"):
                    fig = create_visualization(vis_df, selected_vis_col, selected_chart, second_col)
                    if fig:
                        st.pyplot(fig)
                        
                        # Convert figure to bytes for download
                        buf = io.BytesIO()
                        fig.savefig(buf, format="png")
                        buf.seek(0)
                        
                        # Offer download option for the figure
                        st.download_button(
                            label="Download Chart",
                            data=buf,
                            file_name=f"{selected_vis_col}_{selected_chart.replace(' ', '_')}.png",
                            mime="image/png"
                        )
        
        st.session_state.analysis_done = True
        
else:
    st.info(" Please upload a CSV or Excel file to get started with data analysis")

# Add some helpful information at the bottom
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>This EDA tool helps you quickly analyze your datasets. Upload your data to get insights!</p>
    </div>
""", unsafe_allow_html=True)