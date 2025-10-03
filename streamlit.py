import streamlit as st
import pandas as pd
from datetime import datetime
import numpy as np

# --- 1. CONFIGURATION AND UTILITIES ---

# Standardized headers and styles from the original project
ST_MONTH_NAMES = ["January", "February", "March", "April", "May", "June", 
                  "July", "August", "September", "October", "November", "December"]
ST_WASTE_CATEGORIES = [
    'Luxury Items', 'Jewelry', 'Vacation', 'Pub', 
    'Liquor Store', 'Dining Out', 'Entertainment',
    'swiggy', 'uber', 'zomato', 'bar', 'delivery', 'coffee', 'cab'
]

# --- CSS Styling (Incorporating header, main layout, and cards from index.css/analysis.css/manager.css) ---
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

def apply_custom_styles():
    # Consolidated CSS for a similar look and feel
    st.markdown("""
    <style>
    /* Standardized Header */
    .st-emotion-cache-121pckh, .st-emotion-cache-163k49u {
        background-color: #f5f0f0; /* Body background */
    }
    header_container {
        background-color: #d9534f;
        color: white;
        padding: 15px 20px;
        font-size: 32px;
        font-weight: bold;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin: -20px -20px 20px -20px; /* Adjust for Streamlit's default padding */
        position: sticky;
        top: 0;
        z-index: 1000;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    .header-title {
        flex-grow: 1;
        text-align: center;
        font-size: 32px;
    }
    .header-nav-btn {
        padding: 8px 15px;
        font-size: 0.8em;
        border: none;
        border-radius: 5px;
        background-color: white;
        color: #d9534f;
        cursor: pointer;
        font-weight: bold;
        margin-left: 10px;
    }
    .nav-buttons {
        display: flex;
        gap: 10px;
    }
    
    /* Main Layout */
    .container {
        display: flex;
        gap: 20px;
        padding: 20px 0;
    }
    .sidebar-wrapper {
        width: 280px;
        flex-shrink: 0;
    }
    .main-area {
        flex-grow: 1;
        display: flex;
        flex-direction: column;
        gap: 20px;
    }
    
    /* Cards (Reusing the .card style) */
    .st-emotion-cache-vj1c9o { /* Target main Streamlit container for elements */
        padding: 20px;
    }
    .card {
        background-color: white;
        padding: 30px;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        margin-bottom: 20px;
    }
    .card h3 {
        color: #d9534f;
        margin-top: 0;
    }
    .st-emotion-cache-13l37e8 { /* Streamlit container for file uploader notes */
        font-size: 0.8em;
        color: #666;
    }

    /* Total Spent Highlight */
    #totalSpent {
        font-size: 2.5em; 
        color: #d9534f;
        font-weight: bold;
    }

    /* Prediction Result Highlight */
    .prediction-result-style strong {
        font-size: 1.5em; 
        color: #5cb85c;
        display: block;
    }
    .prediction-result-style .yearly-forecast {
        color: #d9534f;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. DATA HANDLING FUNCTIONS (Python/Pandas equivalent of index.js parsing) ---

def parse_csv_data(uploaded_file):
    """
    Parses CSV file, enforces required columns, cleans amount, and adds date components.
    """
    if uploaded_file is None:
        return None
    
    try:
        # 1. Read the CSV
        df = pd.read_csv(uploaded_file)
        
        # 2. Enforce required columns (as per index.html note)
        required_cols = ['Date', 'Category', 'Amount', 'Description']
        if not all(col in df.columns for col in required_cols):
            st.error(f"Error: CSV file must contain columns: {', '.join(required_cols)}")
            return None

        # 3. Clean and convert 'Amount' (equivalent to index.js parseCSV logic)
        df['Amount'] = df['Amount'].astype(str).str.replace(r'[^0-9.-]', '', regex=True)
        df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)

        # 4. Process 'Date' and add time components (equivalent to the JS pre-processing)
        df['DateObj'] = pd.to_datetime(df['Date'], errors='coerce')
        df.dropna(subset=['DateObj'], inplace=True)
        
        df['Year'] = df['DateObj'].dt.year
        df['Month'] = df['DateObj'].dt.month
        df['Day'] = df['DateObj'].dt.day
        
        # Calculate WeekOfMonth (Python equivalent of JS utility function)
        df['WeekOfMonth'] = df['Day'].apply(lambda x: (x - 1) // 7 + 1)
        
        # Clean up data types and select relevant columns
        df = df[required_cols + ['Year', 'Month', 'WeekOfMonth', 'DateObj']].copy()
        
        return df
    
    except Exception as e:
        st.error(f"An error occurred during CSV parsing: {e}")
        return None

# --- 3. PAGE VIEWS ---

def home_page():
    st.markdown('<div class="header-container"><div class="header-title">SpendWise</div></div>', unsafe_allow_html=True)
    
    st.title("Upload Your Bank Statement")
    st.markdown('<p class="file-note">(Please ensure your CSV file has \'Date\', \'Category\', \'Amount\', and \'Description\' columns)</p>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader("Upload CSV Statement", type=['csv'])

    if uploaded_file is not None:
        data_df = parse_csv_data(uploaded_file)
        if data_df is not None and not data_df.empty:
            st.session_state['df'] = data_df
            st.session_state['page'] = 'analyze' # Redirect on successful upload/parse
            st.success("File uploaded and parsed successfully! Redirecting to Analysis.")
            st.experimental_rerun()
        elif data_df is not None and data_df.empty:
            st.warning("The uploaded CSV is empty or contained no valid data rows.")
        # If data_df is None, an error was already displayed in parse_csv_data

def get_filtered_data(df, scope, year, month_name, week):
    """Filters the DataFrame based on the selected scope and period."""
    if df.empty:
        return df
        
    filtered_df = df.copy()

    # Apply Year filter for all scopes
    filtered_df = filtered_df[filtered_df['Year'] == year]
    
    if scope in ['monthly', 'weekly']:
        month = ST_MONTH_NAMES.index(month_name) + 1
        filtered_df = filtered_df[filtered_df['Month'] == month]

    if scope == 'weekly':
        filtered_df = filtered_df[filtered_df['WeekOfMonth'] == week]

    return filtered_df

def analysis_page():
    st.markdown('<div class="header-container"><div class="header-title">SpendWise</div></div>', unsafe_allow_html=True)
    
    if 'df' not in st.session_state or st.session_state['df'].empty:
        st.warning("No data uploaded. Please go to Home.")
        return

    df = st.session_state['df']
    
    # Sidebar Filters (Equivalent to analysis.html sidebar)
    with st.sidebar:
        st.subheader("Analysis Scope")
        scope = st.selectbox("Scope:", ['monthly', 'yearly', 'weekly'], 
                            format_func=lambda x: x.capitalize())
        
        # Get available years/months
        available_years = sorted(df['Year'].unique(), reverse=True)
        if not available_years:
            st.warning("No valid expense data found.")
            return

        year = st.selectbox("Year:", available_years)

        month_name = None
        week = 1

        if scope in ['monthly', 'weekly']:
            month_filter = df[df['Year'] == year]['Month'].unique()
            available_months = [ST_MONTH_NAMES[m - 1] for m in sorted(month_filter)]
            if available_months:
                month_name = st.selectbox("Month:", available_months)
            else:
                st.warning(f"No data for {year}")
                return
            
        if scope == 'weekly':
            # Dynamically determine max week for the selected month/year
            month_num = ST_MONTH_NAMES.index(month_name) + 1
            max_week = df[(df['Year'] == year) & (df['Month'] == month_num)]['WeekOfMonth'].max()
            available_weeks = range(1, int(max_week) + 1) if not pd.isna(max_week) else [1]
            week = st.selectbox("Week:", available_weeks)

    # Filter Data
    filtered_df = get_filtered_data(df, scope, year, month_name, week)
    
    # Set Title
    period_str = ""
    if scope == 'yearly':
        period_str = f"({year})"
    elif scope == 'monthly':
        period_str = f"({month_name} {year})"
    elif scope == 'weekly':
        period_str = f"(Week {week}, {month_name} {year})"
        
    st.markdown(f'## {scope.capitalize()} Analysis {period_str}')

    # --- Analysis Grid (Pie Chart and Trend Graph) ---
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="card"><h3>Split Up by Category</h3>', unsafe_allow_html=True)
        render_pie_chart_analysis(filtered_df)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        trend_title = ""
        grouping_key = ""
        if scope == 'yearly':
            trend_title = "Monthly Spending Trend"
            grouping_key = 'Month'
        elif scope == 'monthly':
            trend_title = "Weekly Spending Trend"
            grouping_key = 'WeekOfMonth'
        elif scope == 'weekly':
            trend_title = "Daily Spending Trend"
            grouping_key = 'Day'

        st.markdown(f'<div class="card"><h3>{trend_title}</h3>', unsafe_allow_html=True)
        render_trend_graph_analysis(filtered_df, grouping_key, scope)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Detailed Statement Table ---
    st.markdown('<div class="card"><h3>Detailed Statement</h3>', unsafe_allow_html=True)
    if not filtered_df.empty:
        # Select and display only the relevant columns as per analysis.js
        display_df = filtered_df[['Date', 'Category', 'Amount']].copy()
        display_df['Amount'] = display_df['Amount'].apply(lambda x: f"${x:.2f}")
        display_df['Date'] = display_df['Date'].str.split().str[0] # Clean date string
        st.dataframe(display_df, use_container_width=True, hide_index=True)
    else:
        st.info("No data available for this selection.")
    st.markdown('</div>', unsafe_allow_html=True)


def render_pie_chart_analysis(df):
    """Python equivalent of analysis.js renderPieChart logic"""
    spending_df = df[
        (df['Amount'] > 0) & 
        (~df['Category'].isin(['Income', 'Savings', 'Transfer']))
    ]
    
    if spending_df.empty:
        st.info("No expenses found for this period.")
        return

    category_summary = spending_df.groupby('Category')['Amount'].sum().reset_index()
    category_summary = category_summary.sort_values(by='Amount', ascending=False)
    
    total_expense = category_summary['Amount'].sum()
    
    if total_expense == 0:
        st.info("No expenses found for this period.")
        return

    # Use a chart library for visual representation
    st.bar_chart(category_summary, x='Category', y='Amount', use_container_width=True)

    # Also show the text summary as per original JS
    for index, row in category_summary.iterrows():
        percentage = (row['Amount'] / total_expense) * 100
        st.markdown(f"**{row['Category']}:** ${row['Amount']:.2f} ({percentage:.1f}%)")


def render_trend_graph_analysis(df, grouping_key, scope):
    """Python equivalent of analysis.js renderTrendGraph logic"""
    spending_df = df[
        (df['Amount'] > 0) & 
        (~df['Category'].isin(['Income', 'Savings', 'Transfer']))
    ]

    if spending_df.empty:
        st.info("No spending data to visualize trends.")
        return

    # Group and aggregate data
    if grouping_key == 'Month':
        grouped_data = spending_df.groupby('Month')['Amount'].sum().reset_index()
        grouped_data['Period'] = grouped_data['Month'].apply(lambda m: ST_MONTH_NAMES[m - 1])
        sort_key = 'Month'
    elif grouping_key == 'WeekOfMonth':
        grouped_data = spending_df.groupby('WeekOfMonth')['Amount'].sum().reset_index()
        grouped_data['Period'] = grouped_data['WeekOfMonth'].apply(lambda w: f"Week {w}")
        sort_key = 'WeekOfMonth'
    elif grouping_key == 'Day':
        grouped_data = spending_df.groupby(spending_df['DateObj'].dt.date)['Amount'].sum().reset_index()
        grouped_data.rename(columns={'DateObj': 'Period'}, inplace=True)
        grouped_data['Period'] = grouped_data['Period'].astype(str)
        sort_key = 'Period'
    else:
        st.info("Invalid grouping key.")
        return
        
    grouped_data.sort_values(by=sort_key, inplace=True)

    # Use Streamlit's line chart for a trend visualization
    st.line_chart(grouped_data, x='Period', y='Amount', use_container_width=True)


def manage_page():
    st.markdown('<div class="header-container"><div class="header-title">SpendWise</div></div>', unsafe_allow_html=True)
    
    if 'df' not in st.session_state or st.session_state['df'].empty:
        st.warning("No data uploaded. Please go to Home.")
        return

    df = st.session_state['df']

    # Sidebar Filters (Equivalent to manager.html sidebar)
    with st.sidebar:
        st.subheader("Manage Scope")
        scope = st.selectbox("Scope:", ['monthly', 'yearly'], 
                            format_func=lambda x: x.capitalize())
        
        available_years = sorted(df['Year'].unique(), reverse=True)
        if not available_years:
            st.warning("No valid expense data found.")
            return

        year = st.selectbox("Year:", available_years)

        month_name = None
        if scope == 'monthly':
            month_filter = df[df['Year'] == year]['Month'].unique()
            available_months = [ST_MONTH_NAMES[m - 1] for m in sorted(month_filter)]
            if available_months:
                month_name = st.selectbox("Month:", available_months)
            else:
                st.warning(f"No data for {year}")
                return

    # Filter Data
    filtered_df = get_filtered_data(df, scope, year, month_name, 1) # Week filter is irrelevant here

    # Calculate Total Spent
    spent_df = filtered_df[
        (filtered_df['Amount'] > 0) & 
        (~filtered_df['Category'].isin(['Income', 'Savings', 'Transfer']))
    ]
    total_spent = spent_df['Amount'].sum()

    # Set Title
    period_str = ""
    if scope == 'yearly':
        period_str = f"({year})"
    elif scope == 'monthly':
        period_str = f"({month_name} {year})"
        
    st.markdown(f'## {scope.capitalize()} Summary {period_str}')

    # --- Total Spent Card ---
    st.markdown('<div class="card"><h3>Total Spent:</h3>', unsafe_allow_html=True)
    st.markdown(f'<div id="totalSpent">${total_spent:.2f}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # --- Wasted Money Analysis Card (Equivalent to manager.js analyzeWastedSpending) ---
    st.markdown('<div class="card"><h3>💰 Where is the Money Wasted?</h3>', unsafe_allow_html=True)
    
    if spent_df.empty:
        st.info("No expenses found this period to analyze.")
    else:
        waste_data = spent_df[
            # Category matches waste list OR Description contains waste keywords
            spent_df['Category'].isin(ST_WASTE_CATEGORIES) | 
            spent_df['Description'].astype(str).str.lower().str.contains('|'.join(ST_WASTE_CATEGORIES), na=False)
        ]
        
        if waste_data.empty:
            st.success("Great job! We didn't find any high-waste activities in your spending for this period.")
        else:
            # Group by Category and sum the amount
            waste_summary = waste_data.groupby('Category')['Amount'].sum().reset_index()
            waste_summary = waste_summary.sort_values(by='Amount', ascending=False)
            total_waste = waste_summary['Amount'].sum()

            st.markdown(f'<p>You spent a total of <strong>${total_waste:.2f}</strong> on the following high-waste activities this period:</p>', unsafe_allow_html=True)
            
            # Display results with a progress bar (Streamlit equivalent)
            for index, row in waste_summary.iterrows():
                percentage = (row['Amount'] / total_waste)
                st.markdown(f"<p style='margin-bottom: 5px;'><strong>{row['Category']}:</strong> ${row['Amount']:.2f} ({percentage:.1%})</p>", unsafe_allow_html=True)
                st.progress(percentage)

    st.markdown('</div>', unsafe_allow_html=True)


# --- 4. PREDICTION CORE (Python/Numpy equivalent of prediction.js Linear Regression) ---

def calculate_linear_regression(df):
    """
    Python/Numpy equivalent of the prediction.js calculateLinearRegression function.
    Calculates the slope (m) and intercept (b) for y = mx + b.
    """
    data = df[['sequence', 'amount']].to_numpy()
    
    if len(data) < 2:
        # Handle case where only 1 month of data exists
        return {'m': 0, 'b': data[0, 1] if len(data) > 0 else 0, 'mse': 0}

    x = data[:, 0]  # sequence
    y = data[:, 1]  # amount
    
    # Calculate m and b using numpy's polyfit (standard linear regression)
    m, b = np.polyfit(x, y, 1)

    # Calculate Mean Squared Error (MSE)
    predicted_y = m * x + b
    mse = np.mean((predicted_y - y)**2)

    return {'m': m, 'b': b, 'mse': mse}

def run_prediction_forecast(df):
    """
    Python equivalent of the prediction.js runForecastPrediction function.
    """
    if df.empty:
        return 'No data available.'

    # 1. Prepare Monthly Data (Equivalent to getMonthlySpendingData)
    spending_df = df[
        (df['Amount'] > 0) & 
        (~df['Category'].isin(['Income', 'Savings', 'Transfer']))
    ]

    monthly_spending = spending_df.groupby(['Year', 'Month'])['Amount'].sum().reset_index()
    monthly_spending.sort_values(by=['Year', 'Month'], inplace=True)
    monthly_spending['sequence'] = np.arange(1, len(monthly_spending) + 1)
    monthly_spending.rename(columns={'Amount': 'amount'}, inplace=True)

    monthly_data = monthly_spending[['sequence', 'amount']].copy()

    if len(monthly_data) < 2:
        return f'<p style="color: #d9534f;">Need at least 2 months of historical data to calculate a trend line. Currently found {len(monthly_data)} months.</p>'

    # 2. Calculation
    last_sequence = monthly_data['sequence'].max()
    
    # Calculate Linear Regression parameters and MSE
    results = calculate_linear_regression(monthly_data)
    m = results['m']
    b = results['b']
    mse = results['mse']
    
    final_loss = mse
    
    # Predict Spending (Equivalent to predictSpending)
    predict_spending = lambda sequence, m, b: max(0, m * sequence + b)

    # 1. Forecast Next Month (Sequence N + 1)
    forecasted_month = predict_spending(last_sequence + 1, m, b)
    
    # 2. Forecast Next Year (Sequence N + 12)
    predicted_monthly_spending_in_one_year = predict_spending(last_sequence + 12, m, b)
    forecasted_year = predicted_monthly_spending_in_one_year * 12

    # 3. Render the results
    return f"""
        <div style="text-align: left; padding: 10px;" class="prediction-result-style">
            <p style="font-size: 1.1em; margin-bottom: 5px;">Trend Calculation Complete (MSE Loss: {final_loss:.2f})</p>
            <hr style="border: 0; border-top: 1px solid #eee; margin: 10px 0;">
            
            <p>
                **Forecast for Next Month:** <strong style="display: block;">${forecasted_month:.2f}</strong>
                <span style="font-size: 0.9em; color: #666;">(Predicted next monthly spending)</span>
            </p>
            
            <p>
                **Forecast for Next Year Total:** <strong class="yearly-forecast" style="display: block;">${forecasted_year:.2f}</strong>
                <span style="font-size: 0.9em; color: #666;">(12x projected spending one year out)</span>
            </p>
        </div>
    """


def prediction_page():
    st.markdown('<div class="header-container"><div class="header-title">SpendWise</div></div>', unsafe_allow_html=True)
    
    if 'df' not in st.session_state or st.session_state['df'].empty:
        st.warning("No data uploaded. Please go to Home.")
        return

    df = st.session_state['df']

    # --- Sidebar (Simplified for Streamlit) ---
    with st.sidebar:
        st.subheader("Forecast Control")
        st.text_input("Month to Forecast:", "Next Month", disabled=True)
        st.text_input("Yearly Projection:", "Next Year", disabled=True)
        
        if st.button("Run Linear Regression Forecast", key='run_forecast'):
            st.session_state['prediction_html'] = run_prediction_forecast(df)

    st.markdown('## Spending Forecast')

    # --- Results Card ---
    st.markdown('<div class="card"><h3>📈 Linear Regression Forecast Results</h3>', unsafe_allow_html=True)
    if 'prediction_html' in st.session_state:
        st.markdown(st.session_state['prediction_html'], unsafe_allow_html=True)
    else:
        # Check initial data length to give appropriate message
        monthly_spending_count = df.groupby(['Year', 'Month'])['Amount'].sum().shape[0]
        if monthly_spending_count < 2:
            st.markdown(f'<p style="color: #d9534f;">Need at least 2 months of expense data for the prediction model. Currently found {monthly_spending_count} months.</p>', unsafe_allow_html=True)
        else:
            st.markdown('<p>Click "Run Linear Regression Forecast" to calculate the trend.</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # --- Model Rationale Card ---
    st.markdown('<div class="card"><h3>💡 Model Rationale: Simple Linear Regression</h3>', unsafe_allow_html=True)
    st.markdown("""
        <div id="modelDetailsContent">
            <p>
                This forecast uses a **Pure Python Linear Regression Model** (via numpy). This method calculates a best-fit straight line ($y = mx + b$) through your monthly spending data points.
            </p>
            <p>
                It provides a stable method for basic trend prediction.
            </p>
            <p>
                **Model Structure:**
                <ul>
                    <li>**Method:** Simple Linear Regression ($y = mx + b$).</li>
                    <li>**Input (x):** Month Sequence Number (1, 2, 3, ...).</li>
                    <li>**Output (y):** Predicted Monthly Spending.</li>
                </ul>
            </p>
        </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


# --- 5. MAIN APP NAVIGATION ---

def main():
    st.set_page_config(layout="wide", page_title="SpendWise", initial_sidebar_state="expanded")
    apply_custom_styles()
    
    # Initialize session state for navigation and data
    if 'page' not in st.session_state:
        st.session_state['page'] = 'home'
    if 'df' not in st.session_state:
        st.session_state['df'] = pd.DataFrame()

    # --- Header Navigation (Mimicking the HTML structure) ---
    st.markdown("""
    <div style="display: flex; justify-content: space-between; align-items: center; background-color: #d9534f; padding: 10px 20px; color: white;">
        <button onclick="window.parent.postMessage({streamlit: {type: 'setPageState', key: 'page', value: 'home'}}, '*')" class="header-nav-btn">Home</button>
        <div style="font-size: 32px; font-weight: bold; flex-grow: 1; text-align: center;">SpendWise</div>
        <div class="nav-buttons">
            <button onclick="window.parent.postMessage({streamlit: {type: 'setPageState', key: 'page', value: 'manage'}}, '*')" class="header-nav-btn">Manage</button>
            <button onclick="window.parent.postMessage({streamlit: {type: 'setPageState', key: 'page', value: 'analyze'}}, '*')" class="header-nav-btn">Analyze</button>
            <button onclick="window.parent.postMessage({streamlit: {type: 'setPageState', key: 'page', value: 'predict'}}, '*')" class="header-nav-btn">Predict</button>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # The actual navigation logic based on session state
    if st.session_state['page'] == 'home':
        home_page()
    elif st.session_state['page'] == 'analyze':
        analysis_page()
    elif st.session_state['page'] == 'manage':
        manage_page()
    elif st.session_state['page'] == 'predict':
        prediction_page()

# Temporary solution for Streamlit navigation buttons using markdown/JS injection
# This requires a slight hack to communicate back to the Streamlit app.
st.markdown("""
<script>
    const buttons = window.parent.document.querySelectorAll('.header-nav-btn');
    buttons.forEach(button => {
        button.onclick = function() {
            const page = this.textContent.toLowerCase();
            if (page === 'home') {
                window.parent.postMessage({streamlit: {command: 'SET_PAGE', page: 'home'}}, '*');
            } else {
                window.parent.postMessage({streamlit: {command: 'SET_PAGE', page: page}}, '*');
            }
        };
    });

    // Listen for custom messages from the injected JS above
    window.addEventListener('message', event => {
        if (event.data.streamlit && event.data.streamlit.command === 'SET_PAGE') {
            const page = event.data.streamlit.page;
            
            // Set session state key 'page' using a Streamlit component callback hack
            const streamlit_container = window.parent.document.querySelector('.stApp');
            if(streamlit_container) {
                const button = window.parent.document.createElement('button');
                button.setAttribute('data-st-json', JSON.stringify({ 'key': 'page', 'value': page }));
                button.style.display = 'none';
                streamlit_container.appendChild(button);
                button.click();
                button.remove();
            }
        }
    });
</script>
""", unsafe_allow_html=True)

if __name__ == '__main__':
    main()