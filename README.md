📊 Exploratory Data Analysis (EDA) Dashboard – Streamlit App

An interactive, user-friendly Exploratory Data Analysis (EDA) web application built using Streamlit, Pandas, Matplotlib, and Seaborn.
This tool helps users quickly understand datasets by performing data overview, missing value analysis, statistical summaries, outlier detection & handling, and rich visualizations — all without writing code.

🚀 Features
📁 Data Upload

Supports CSV and Excel (.xlsx) files

Displays uploaded file name prominently

Handles file loading errors gracefully

🔍 Basic Data Analysis

Dataset shape (rows × columns)

First & last N rows preview

Data types of each column

Missing value count & percentage

Statistical summary (mean, std, min, max, quartiles)

🧮 Column Analysis

Automatic detection of:

Numerical columns

Categorical columns

Toggle view between numerical and categorical columns

🚨 Outlier Analysis & Handling

Outlier detection using:

IQR (Interquartile Range) method

Z-Score method

Outlier handling:

Caps outliers instead of deleting data

Creates a new cleaned column

Side-by-side comparison of original vs cleaned data

📊 Data Visualization

Supports multiple chart types:

Numerical Columns

Histogram

Box Plot

Line Chart

Violin Plot

Scatter Plot

Correlation Heatmap

Pair Plot

Categorical Columns

Bar Chart

Pie Chart

📥 Download charts as PNG images

🎨 UI & Customization

Modern UI with custom CSS

Gradient background support

Live background color customization

Clean layout with tabs and sections

🛠️ Technologies Used
Technology	Purpose
Streamlit	Web app framework
Pandas	Data manipulation
NumPy	Numerical operations
Matplotlib	Plotting
Seaborn	Advanced visualizations
SciPy	Statistical analysis
📂 Project Structure
Automatic_EDA_Application/
│
├── Streamlit_app_EDA.py   # Main Streamlit application
├── README.md             # Project documentation

▶️ How to Run the App
1️⃣ Clone the Repository
git clone https://github.com/Amol-78/Automatic_EDA_Application.git
cd Automatic_EDA_Application

2️⃣ Create & Activate Environment (Optional)
conda create -n eda_app python=3.10 -y
conda activate eda_app

3️⃣ Install Required Libraries
pip install streamlit pandas numpy matplotlib seaborn scipy

4️⃣ Run the Application
streamlit run Streamlit_app_EDA.py

📌 Use Cases

Quick dataset understanding

Data cleaning & preprocessing

Academic projects

Machine learning data exploration

Business analytics

🔮 Future Enhancements

Automatic EDA report generation (PDF/HTML)

Feature importance analysis

ML model integration

Dataset profiling summary

Dark mode toggle

👨‍💻 Author

Amol
BCA Graduate | Data Science & AI Enthusiast
🔗 GitHub: Amol-78
