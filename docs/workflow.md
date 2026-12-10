# DataMind AI - Application Workflow

## Startup

1. Application starts via `streamlit run app.py`
2. Sidebar navigation appears with workspace groups: WORKSPACE, AI INTELLIGENCE, REPORTING
3. User is prompted to upload a dataset if none is loaded
4. Light mode toggle available in sidebar

## Dataset Upload

1. User clicks file uploader or drags and drops CSV/Excel file
2. File validated: extension, size (max 200 MB), emptiness
3. Encoding detected automatically for CSV files (UTF-8, UTF-8-SIG, Latin-1, CP1252)
4. Dataset loaded into pandas DataFrame
5. Session state updated: `df`, `df_cleaned`, `uploaded_file_name`, `dataset_info`
6. Quality preview generated (missing values, duplicates)
7. User redirected to workspace overview

## From Upload to Analysis

Dataset Upload → Dataset Overview → Data Cleaning (optional) → EDA → AI Analysis → Business Insights → Report Generation

## Data Processing Workflow

### 1. Upload

- User uploads CSV or Excel file
- File validated for extension, size, and content
- Automatic encoding detection for CSV (UTF-8 → UTF-8-SIG → Latin-1 → CP1252)
- Data loaded into pandas DataFrame

### 2. Profiling

- Dataset shape, column types, memory usage displayed
- Missing values per column with percentages
- Duplicate detection with examples
- Column profiles generated (non-null counts, unique values, basic stats)

### 3. Cleaning (Reversible)

- Fill missing values (mean/median for numeric, mode for categorical)
- Remove duplicate rows
- Drop high-missing columns (threshold configurable)
- Outlier removal (IQR method, configurable multiplier)
- Type conversion (numeric, datetime, category, string)
- All operations tracked in undo stack (128 MiB limit)

### 4. Exploratory Analysis

- Descriptive statistics table
- Categorical column analysis
- Correlation heatmap (Pearson, |r| >= 0.7 flagged)
- Distribution visualizations (histogram, box plot, scatter, bar, pie)
- Outlier detection and commentary
- Plain-language statistical observations

### 5. AI Analysis

- Dataset metadata (not raw data) sent to OpenRouter
- System prompt enforces safety rules (no code generation)
- Response displayed as text with fact/interpretation separation

### 6. Business Insights

- Seven categories computed from statistical facts
- AI interpretations generated from OpenRouter
- Facts and interpretations clearly separated in UI

### 7. Report Generation

- Select desired sections
- Choose format: Markdown, Excel, or PDF
- Download cleaned dataset as CSV