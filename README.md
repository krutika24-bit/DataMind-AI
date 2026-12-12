# DataMind AI
# Turn Data into Intelligence                                                                                           #AUTHOR : KRUTIKA BHOI 

## Project Tagline
Turn Data into Intelligence

## Project Overview
DataMind AI is an AI-powered data analytics platform that helps users explore, understand, and gain insights from their datasets. The platform provides comprehensive tools for dataset upload, profiling, cleaning, exploratory data analysis, AI-assisted analysis, business insights generation, predictive modeling, and professional report generation. Built with Streamlit, it offers a user-friendly web interface for data analysis without requiring programming skills.

## Problem Statement
Organizations and individuals often struggle to extract meaningful insights from their data due to limitations in available tools, lack of technical expertise, or the time-consuming nature of manual data analysis. Many existing tools either require programming knowledge, have steep learning curves, or lack integration of modern AI capabilities for automated insight generation. There is a need for an accessible, intuitive platform that democratizes data analysis by combining traditional analytics with AI-powered assistance.

## Project Objectives
1. Provide an intuitive, web-based interface for dataset upload and exploration
2. Automate data profiling and quality assessment
3. Offer interactive data cleaning tools with reversible operations
4. Generate exploratory data analyses with visualizations
5. Integrate AI-powered natural language queries for data analysis
6. Provide business insights generation with clear separation of facts and interpretations
## Key Features

### Dataset Upload and Validation
- Support for CSV and Excel file formats
- Automatic encoding detection for CSV files
- File size validation (maximum 200 MB)
- Extension validation to ensure supported formats
- Empty file detection and error handling

### Data Profiling and Quality
- Dataset shape, memory usage, and column type detection
- Missing values analysis per column with percentages
- Duplicate record detection with examples
- Column profile generation (non-null counts, unique values, dtype statistics)
- Basic statistics (rows, columns, memory usage)

### Data Cleaning Workflow
- Remove duplicate rows with undo support
- Fill missing values (mean, median, mode, constant strategies)
- Drop high-missing columns (configurable threshold)
## Technology Stack

- **Framework:** Streamlit (Python)
- **Data Processing:** pandas, numpy
- **Statistics:** scipy, scikit-learn
- **Visualization:** plotly
- **AI:** OpenRouter API (OpenAI-compatible)
- **Report Generation:** reportlab, openpyxl, markdown
- **Environment:** python-dotenv
- **UI Customization:** Custom CSS with dark/light themes, glassmorphism design
- **Charts:** Plotly with consistent theming (dark mode by default, light mode via sidebar toggle)

## Project Architecture

### Overall Structure
DataMind AI is a Streamlit single-page application with sidebar navigation. The architecture separates concerns into modular Python packages:

1. **Entry Point (app.py):** Streamlit application initialization, page navigation, and session state management
2. **Pages (pages/):** Eight Streamlit pages rendered via `st.navigation()`:
   - Home: Dataset upload and overview
## Complete Folder Structure

```
DataMind-AI/
├── app.py                                              # Main Streamlit application entry point
├── requirements.txt                                    # Python dependencies
├── .env                                                # Environment variables (gitignored - API key)
├── .env.example                                       # Example .env file (placeholder values only)
├── .gitignore                                          # Git exclusion rules
├── LICENSE                                             # Project license (MIT)
├── README.md                                           # Project documentation
├── security_audit.py                                   # Security audit script
├── streamlit_run.log                                   # Runtime execution log

├── data/                                               # Data directory
│   └── .gitkeep                                       # Placeholder to commit empty directory

├── modules/                                            # Core analysis modules
│   ├── __init__.py                                     # Package init
│   ├── data_loader.py                                  # File upload and loading
## Application Workflow

### Startup
1. Application starts via `streamlit run app.py`
2. Sidebar navigation appears with workspace groups: WORKSPACE, AI INTELLIGENCE, REPORTING
3. User is prompted to upload a dataset if none is loaded
4. Light mode toggle available in sidebar

### Dataset Upload
1. User clicks file uploader or drags and drops CSV/Excel file
2. File validated: extension, size (max 200 MB), emptiness
3. Encoding detected automatically for CSV files (UTF-8, UTF-8-SIG, Latin-1, CP1252)
4. Dataset loaded into pandas DataFrame
5. Session state updated: `df`, `df_cleaned`, `uploaded_file_name`, `dataset_info`
6. Quality preview generated (missing values, duplicates)
7. User redirected to workspace overview

### From Upload to Analysis
Dataset Upload → Dataset Overview → Data Cleaning (optional) → EDA → AI Analysis → Business Insights → Report Generation
│   ├── data_profiler.py                                # Dataset profiling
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
## AI Integration Workflow

### Configuration Requirements
1. Obtain API key from https://openrouter.ai/keys
2. Configure via one method:
   - Streamlit secrets: `.streamlit/secrets.toml` with `OPENROUTER_API_KEY=your_key`
   - Environment variable: `export OPENROUTER_API_KEY=your_key`
   - .env file (gitignored): `OPENROUTER_API_KEY=your_key`
3. Restart the application after configuration

### Prompt Construction
- Only dataset metadata and column summaries are passed to AI
- Raw dataset rows never included in prompts
- Limited to first 30 column profiles to constrain context
- User question included as provided
- System prompt reinforces safety rules and persona

### Safety Rules (Explicitly Enforced)
1. Never generate or suggest Python code, SQL queries, or any executable code
2. Never ask the user to run code
3. Only provide analysis based on dataset context (metadata only, never raw rows)
4. If question requires data not included in context, say what is missing
5. Clearly separate statistical facts from AI-generated interpretations
6. Never invent numbers or statistics

### Example Workflow
1. User enters: "Summarize the dataset's key patterns."
2. System builds prompt with: dataset info (rows, columns, memory), column profiles (first 30), user question
3. OpenRouter Client sends to model with system prompt enforcing rules
4. Response displayed as plain text in chat interface
## Business Insights Generation

### Seven Analysis Categories

1. **Important Data Patterns**
   - Numeric distributions (mean, median, min, max, std, skewness)
   - Categorical column frequencies (top values, percentages)
   - Missing value patterns (columns, counts, percentages)
   - Constant columns (single unique value)
   - High-cardinality columns (resembling ID columns)
   - Zero/negative value columns

2. **Positive and Negative Trends**
   - Time-based trends (if datetime column detected, comparing first/second half)
   - Correlation-based trends (Spearman correlation between numeric pairs)
   - Monotonic columns over row order (increasing/decreasing trend)
   - Datetime column detection and identification

3. **Unusual Observations**
   - Outliers (IQR method, per column count)
   - High-missing columns (>50% missing values)
   - Low-variance columns (coefficient of variation < 0.01)
   - Extreme values (beyond 3×IQR from Q1/Q3)
   - Highlighted as notable data quality concerns

4. **Important Correlations**
   - Strong positive correlations (r >= 0.7) with column pairs
   - Strong negative correlations (r <= -0.7) with column pairs
   - Moderate correlations (0.3 <= |r| < 0.7) with column pairs
   - Direction and strength classification

5. **Business Opportunities**
   - AI-generated from statistical facts
   - References actual column names and values from computed facts
   - Actionable, business-oriented recommendations
## Predictive Analytics

### Task Selection
- **Regression:** Predict continuous numeric values
- **Classification:** Predict categorical target classes

### Model Options
- **Linear model:** Logistic Regression (classification) or Linear Regression (regression)
- **Random forest:** RandomForestClassifier (classification) or RandomForestRegressor (regression)

### Holdout Evaluation
- Test set fraction configurable (10-50%, default 20%)
- Stratified split for classification (preserves class distribution)
- Random state: 42 (reproducible results)
- Warning: Random splits unsuitable for time series or grouped entities

### Preprocessing (Training-Only)
- Fitted on training rows only to prevent data leakage
- Numeric: Imputation (median) + StandardScaler
- Categorical: Imputation (most frequent) + OneHotEncoder (max 50 categories)
- Inside sklearn Pipeline (fit only on X_train to prevent data leakage)

### Feature Selection
- Automatic detection of numeric and categorical columns
- User can select specific feature columns
- Target column cannot be included as feature
- Identifier columns automatically excluded

### Evaluation Metrics

**Classification:**
- Accuracy, Balanced Accuracy, Weighted F1 Score (average='weighted', zero_division=0)

**Regression:**
- R² (coefficient of determination), MAE (Mean Absolute Error), RMSE (Root Mean Squared Error)

### Diagnostic Charts
- **Regression:** Actual vs. predicted scatter plot (with dashed identity line)
- **Classification:** Holdout confusion matrix with class labels

## Report Generation

### Report Sections (User-Selectable)
1. **Dataset overview:** Rows, columns, memory usage
2. **Missing values:** Count and percentage per column
3. **Duplicate rows:** Count and percentage of duplicate records
4. **Descriptive statistics:** Summary table for numeric columns
5. **Correlations:** Strong and moderate correlation pairs
6. **AI insights and recommendations:** AI-generated analysis (requires OpenRouter key)
7. **Visualization descriptions:** Text descriptions of generated charts
8. **Chart descriptions:** Individual descriptions of histograms, box plots, etc.

### Output Formats

**Markdown (.md):**
- Plain-text format with formatted tables and sections
- Download as `datamind_analysis_report.md`
- Human-readable, editable in any markdown editor
- Includes all selected sections with proper formatting

**Excel (.xlsx):**
- Formatted workbook with multiple sheets
- Professional formatting with color-coded headers
- Summary sheet with overview statistics
- Statistics sheet with descriptive stats table
- Correlations sheet with correlation pairs
- Dataset preview sheet (first 1000 rows)
- Download as `datamind_analysis_report.xlsx`

**PDF (.pdf):**
- Professional document from Markdown content
- Structured document with headings, tables, body text
- Download as `datamind_analysis_report.pdf`

### Report Customization
## Installation Requirements

### Prerequisites
- Python 3.9 or higher recommended
- pip package manager
- Approximately 500 MB disk space for packages
- Internet connection for package installation and AI features

### System Requirements
- **Operating System:** Windows, macOS, or Linux
- **Memory:** 4 GB RAM minimum (8 GB recommended for large datasets)
- **Display:** 1024x768 minimum resolution (Streamlit default)
- **Python Packages:** See requirements.txt for exact versions

### Python Version Compatibility
The project has been tested with Python 3.10 and 3.11. Compatibility with other versions is likely but not guaranteed. Use Python 3.9+ for best results.

### Dependency Versions
Core dependencies and minimum verified versions:
- `streamlit>=1.49.0` - Web application framework
- `pandas>=2.0.0` - Data manipulation and analysis
- `numpy>=1.24.0` - Numerical computing
- `plotly>=5.17.0` - Interactive visualizations
- `scikit-learn>=1.3.0` - Machine learning models and evaluation
- `openpyxl>=3.1.0` - Excel file reading/writing
- `reportlab>=4.0.0` - PDF generation
- `python-dotenv>=1.0.0` - Environment variable configuration
- `requests>=2.31.0` - HTTP requests (OpenRouter API)
- `openai>=1.0.0` - OpenAI client (OpenRouter-compatible)
- Select which sections to include in generation
- Enable/disable AI insights (requires configured API key)
- Enable/disable chart descriptions
- Dataset preview limited to first 1000 rows in Excel/PDF
- AI insights clearly separated from statistical facts

### Cleaned Dataset Export
- Download cleaned data as CSV file
- Malicious formula protection: values starting with `=`, `+`, `-`, `@` prefixed with space
- Prevents spreadsheet from interpreting uploaded text as formulas
- Preserves all cleaned data transformations
## Installation Instructions

1. **Clone or download the project:**
   ```bash
   git clone <repository-url>
   # Or download as ZIP from the source location
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   - This will install all required packages and their dependencies
   - Ensure you have Python 3.9+ installed

3. **Configure environment variables:**
   ```bash
   # Method 1: Create .env file in project root
   set OPENROUTER_API_KEY=your_api_key_here  # Windows CMD
   # Or: export OPENROUTER_API_KEY=your_api_key_here  # Unix/macOS

   # Method 2: Use Streamlit secrets (recommended for production)
   # Create .streamlit/secrets.toml:
   # OPENROUTER_API_KEY = "your_api_key_here"

   # Method 3: .env file (gitignored - do not commit)
   # OPENROUTER_API_KEY=your_api_key_here
   ```
   - The `.env` file is already gitignored in `.gitignore`
   - Never commit real API keys to version control
   - Alternatives: Streamlit secrets or environment variables

4. **Run the application:**
   ```bash
   streamlit run app.py
   ```
   - The app will open in your default browser at `http://localhost:8501`
   - If port 8501 is in use, Streamlit will attempt the next available port
### Notes and Limitations
- Preprocessing fitted on training only; test set held out for evaluation
## Environment Variable Configuration

### Required Environment Variables
- **OPENROUTER_API_KEY:** Your OpenRouter API key for AI features
  - Obtain from: https://openrouter.ai/keys
  - Required for: AI Data Assistant, Business Insights, AI Report sections
  - Not required for: EDA, cleaning, predictive analytics (local-only features)

### Optional Environment Variables
- **OPENROUTER_MODEL:** Override default model
  - Default: `openai/gpt-4o-mini`
  - Any model supported by OpenRouter can be specified
  - Example: `anthropic/claude-3-haiku-20240307`

- **OPENROUTER_BASE_URL:** Base API URL
  - Default: `https://openrouter.ai/api/v1`
  - Usually not needed unless using a custom endpoint

### Configuration Methods

**Method 1: .env File (Development)**
Create `.env` in project root:
```
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=openai/gpt-4o-mini
```
- `.env` is gitignored - safe to commit with real keys never
- Read by `python-dotenv` on import

**Method 2: Streamlit Secrets (Production)**
Create `.streamlit/secrets.toml`:
```toml
 OPENROUTER_API_KEY = "your_api_key_here"
```
- `.streamlit/secrets.toml` is ignored by this repository's `.gitignore`; configure production secrets in the hosting provider instead
- Best for production deployment
- Highest priority for key lookup

**Method 3: System Environment Variable**
Set before running Streamlit:
## How to Run the Application and Backend/Frontend

### Running the Application
```bash
streamlit run app.py
```
- App opens at http://localhost:8501 (or next available port)
- Sidebar contains navigation groups and light mode toggle
- First-time users prompted to upload a dataset

### Backend and Frontend (Streamlit Unified)
DataMind AI is built with Streamlit, which unifies the backend and frontend:
- **Single process:** Both frontend (UI) and backend (logic) run in one process
- **No separate backend deployment needed** - Streamlit handles everything
- **State management:** Session state (`st.session_state`) persists data across interactions
- **Communication:** Internal Python function calls (no REST API between frontend/backend)

### If Deploying to Streamlit Cloud or Similar
1. Push code to GitHub repository
2. Connect repository to Streamlit Cloud
3. Set `OPENROUTER_API_KEY` as a secret in Streamlit Cloud dashboard
4. Deploy - Streamlit will automatically install dependencies and run `streamlit run app.py`
5. AI features will work once the key is set in secrets

### Vercel Compatibility
This project is a Streamlit application, not a Flask or FastAPI HTTP application. `app.py` runs the Streamlit server and does not export a serverless `app`, `application`, or `handler`; Vercel's Python-function detection therefore cannot deploy it as-is. Do not add a placeholder application export or a `vercel.json` rewrite to work around this error.

Deploy the existing application to Streamlit Community Cloud (or another host that runs persistent Streamlit servers). This repository has no separate JavaScript frontend or API backend to deploy on Vercel. Vercel becomes an option only if the application is deliberately redesigned into a separately hosted frontend and an HTTP API.

### Running Tests
## Sample Dataset Instructions

The application works with any valid CSV or Excel file. For testing purposes:

### Sample CSV Data Example
```
name,age,salary,department
Alice,30,50000,Engineering
Bob,25,45000,Marketing
Carol,35,60000,Engineering
Dave,45,70000,Finance
Eve,28,55000,Marketing
```

### Sample Excel Data
Same structure as CSV, saved as `.xlsx` file using Microsoft Excel or LibreOffice Calc.

### Testing with Small Datasets
- Minimum 5 rows and 1 column required for business insights
- Minimum 2 numeric columns for correlation analysis
- Minimum 2 categories for classification tasks

### Expected Column Types
- **Numeric:** int or float values (automatically detected)
- **Categorical:** text/string values (automatically detected)
- **DateTime:** parseable date strings or datetime objects
- **Mixed types:** Column type auto-detection applied

### Example Datasets for Self-Testing
1. **Sales dataset:** Columns for date, product, revenue, region, quantity
2. **Survey dataset:** Demographics (age, gender), responses, ratings
3. **Financial dataset:** Date, account, transaction type, amount, category
4. **Sensor dataset:** Timestamp, sensor ID, measurement type, value
```bash
# Verify Python syntax of all .py files
## Troubleshooting

### Common Errors and Solutions

**"OpenRouter API key not configured"**
- **Cause:** AI features enabled without API key
- **Solution:** Configure API key via .env, secrets.toml, or environment variable, then restart

**"File too large"**
- **Cause:** Upload exceeds 200 MB limit
- **Solution:** Reduce file size or increase `MAX_FILE_SIZE_MB` in `utils/config.py`

**"Unsupported file type"**
- **Cause:** File format not .csv, .xlsx, or .xls
- **Solution:** Convert file to supported format

**"Could not load the dataset: {error}"**
- **Cause:** Malformed CSV or unsupported encoding
- **Solution:** Try different encoding or check file format validity

**"No numeric columns found"**
- **Cause:** Dataset has only categorical columns
- **Solution:** EDA features limited; consider type conversion

**"Outlier removal unavailable"**
- **Cause:** Undo stack at memory limit
- **Solution:** Reset to original dataset and try with smaller multiplier

**"Insufficient data for business insights"**
- **Cause:** fewer than 5 rows or 1 column
- **Solution:** Upload dataset with at least 5 rows and 1 column

**"Regenerate insights" has no effect**
- **Cause:** No AI key configured or previous stats still in memory
- **Solution:** Clear session state or restart application

**"Excel export unavailable: {error}"**
- **Cause:** Missing dependencies or data format issue
- **Solution:** Ensure `openpyxl` is installed (`pip install openpyxl`)

**"PDF export unavailable"**
- **Cause:** Report generation error
- **Solution:** Check that markdown report was generated first

**"Memory limit exceeded"**
## Known Limitations

### AI Features
- Requires OpenRouter API key (separate account needed)
- Rate limits apply based on OpenRouter plan
- Response quality depends on selected model
- May not understand highly technical domain jargon without context
- Token limits constrain complexity of questions
- Never generates executable code or SQL (safety rule enforced)

### Data Size
- Maximum 200 MB file upload limit
- Very large datasets may cause memory issues
- Undo stack limited to 128 MiB (may lose early cleaning steps with extensive operations)
- Predictive analytics minimum 10 rows with valid target
- Holdout split assumes independent rows (not suitable for time series)

### EDA Limitations
- Correlation analysis limited to numeric columns
- Chat-style AI interaction only (no code generation)
- Chart types limited to: histogram, box plot, scatter, bar, pie
- No time series specific validation (use dedicated tools for TS)
- Skewness interpretation assumes unimodal distribution

### Predictive Analytics
- Holdout split assumes independent rows (not time series)
- Random forest limited to 50 categories for one-hot encoding
- Linear models may not converge with poorly scaled data
- No hyperparameter tuning available
- Feature selection automatic but not exhaustive

### Report Generation
- PDF generation may have layout issues with very wide tables
- Excel reports limited to 1000 rows preview
- AI insights depend on model quality and token limits
- Markdown formatting may not render identically in all editors

### General
- No multi-user support (single session)
- No persistent storage between sessions (state resets on restart)
- No API endpoint for programmatic access (Streamlit internal only)
- Light/dark mode may not respect all system preferences

### Specific AI Limitations
- May struggle with domain-specific jargon without sufficient context
- Token limits mean complex multi-part questions may be truncated
- Model may refuse or give generic response for certain topics
- Cultural or regional business context may not be understood
- **Cause:** Undo stack exceeded 128 MiB
- **Solution:** Use "Reset to Original" button or accept undo is unavailable
## Future Enhancements

- Integration with additional AI providers (Anthropic, Google AI)
- Time series analysis and forecasting models (ARIMA, Prophet)
- Cluster analysis and segmentation (K-means, hierarchical clustering)
- Advanced statistical tests (t-tests, chi-square, ANOVA, Pearson correlation testing)
- Interactive filtering and pivot tables for dynamic exploration
- Data visualization export (high-resolution PNG, SVG export)
- User accounts and project saving (persist work across sessions)
- API endpoints for programmatic access (REST API)
- Data preprocessing recommendations engine
- Comparative analysis (multiple datasets side-by-side)
- Scheduled report generation (automated daily/weekly reports)
- Enhanced CSV/XLSX import with transformation rules and mapping
- Integration with cloud storage (Google Drive, Dropbox, S3, OneDrive)
- Advanced outlier detection (Grubbs test, Dixon's Q test)
- Survival analysis for time-to-event data
- Geospatial data support and mapping visualization
- Export to additional formats (HTML, LaTeX)
- Model explainability (feature importance, SHAP values)
- Integration with business KPI dashboards
- Custom report templates with company branding
- Multi-language support for UI and documentation

**"Light mode toggle not working"**
- **Cause:** Session state issue
- **Solution:** Refresh the page and try again

### Debugging Tips
1. Check `streamlit_run.log` for runtime errors (but no secrets should be there)
2. Verify `.env` file format (no extra spaces around `=`)
3. Ensure `streamlit` version is >= 1.49.0
4. Check that all dependencies are installed: `pip list | grep -E "streamlit|pandas|plotly|scikit-learn|openpyxl|reportlab"`
5. For AI issues: Verify API key is correctly configured and not expired
6. If page crashes: Check Python version compatibility (3.9+ recommended)

### Getting Help
- Review the "Known Limitations" section in this README
- Check the "Future Enhancements" for known constraints
- Ensure you're using the latest version of dependencies
## Screenshots
*(Screenshots to be added upon formal publication)*

### Application Homepage
- Dashboard with dataset upload area
- KPI metrics showing dataset summary
- Quick access to analysis tools

### Data Cleaning Interface
- Before/after comparison metrics
- Interactive checkboxes and sliders for cleaning options
- Undo/redo controls
- Download cleaned dataset button

### AI Data Assistant
- Chat message history display
- Suggested question buttons
- Input field for custom questions
- Connection test expander

### Business Insights
- Seven-tab interface for different insight categories
- Facts vs. AI interpretation side-by-side
- Regenerate and clear controls

### Report Generation
- Section selection checkboxes
- Format selection (Markdown/Excel/PDF)
- Download buttons for each format
- Report preview area
- Verify your dataset format matches expected column types
python test_check.py

# Expected output: "Checked N files" and "All files have valid syntax" (if no errors)

## Contribution Guidelines

### Development Setup
1. Fork the repository or create a branch for your changes
2. Install development dependencies: `pip install -r requirements.txt`
3. Run syntax validation: `python test_check.py`
4. Test changes locally: `streamlit run app.py`
5. Ensure all existing features still work

### Code Contributions
1. **Follow existing code style:** PEP 8 for Python, Streamlit best practices
2. **Add docstrings:** All new functions must have docstrings
3. **Add type hints:** Where useful for function parameters/returns
4. **Maintain backward compatibility:** Don't break existing functionality
5. **Update documentation:** Update README.md and docstrings as needed
6. **Run tests:** Ensure `test_check.py` passes after changes
7. **Security review:** No new hardcoded secrets or vulnerabilities

### Documentation contributions
1. Keep README.md accurate with current features
2. Update docs/ files if adding new functionality
3. Add troubleshooting instructions for new error cases
4. Update architecture diagram if structure changes
5. Maintain consistency with project documentation style

### Bug Reports
1. Describe the expected behavior
2. Describe the actual behavior
3. Include steps to reproduce
4. Mention Python version and OS
5. Include relevant error messages or logs
6. Mention dataset characteristics (size, type, columns) if relevant

### Pull Request Process
1. Ensure all tests pass
## License

This project is licensed under the MIT License.

**Copyright (c) 2024 DataMind AI**

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
## Author and Project Information

**Project:** DataMind AI – AI-Powered Data Analytics Platform  
**Tagline:** Turn Data into Intelligence  
**Author:** DataMind AI Development Team  
**Year:** 2024  

**Contact:** Please refer to the repository or project maintainers for inquiries.

**Acknowledgments:**
- Streamlit team for the excellent framework
- OpenRouter for AI API access
- pandas and numpy communities for data analysis tools
- scikit-learn community for machine learning algorithms
- Plotly community for interactive visualizations
- reportlab and openpyxl for document generation

**Key Dependencies Acknowledgments:**
- Streamlit: https://streamlit.io/
- OpenRouter: https://openrouter.ai/
- pandas: https://pandas.pydata.org/
- numpy: https://numpy.org/
- scikit-learn: https://scikit-learn.org/
- plotly: https://plotly.com/
- reportlab: https://www.reportlab.org/
- openpyxl: https://openpyxl.readthedocs.io/en/latest/

---

*DataMind AI – Turn Data into Intelligence*

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
2. Update documentation for any behavior changes
3. Ensure code follows project conventions
4. No new hardcoded secrets
5. Link to relevant issues or discussion
# Manual testing:
# 1. Upload a CSV or Excel file
# 2. Navigate through pages to verify features work
# 3. Test AI features with API key configured
# 4. Test data cleaning operations
# 5. Generate reports in different formats
```
```bash
export OPENROUTER_API_KEY=your_api_key_here  # Unix/macOS
set OPENROUTER_API_KEY=your_api_key_here     # Windows CMD
```
- Highest priority in resolution order
- Does not create persistent config files

### API Key Resolution Order (in ai_assistant.py::OpenRouterClient)
1. Explicit `api_key` argument to constructor (if provided)
2. Streamlit secrets (`st.secrets["OPENROUTER_API_KEY"]`)
3. Environment variable (`os.getenv("OPENROUTER_API_KEY")`)

### Verification
After configuration, AI features will be enabled automatically:
- AI Data Assistant page will show chat interface
- Business Insights page will generate AI interpretations
- Report generation will include AI section (if configured)
- Test connection feature available in AI Data Assistant page
- Random splitting assumes independent rows. Use time-aware or group-aware validation for time series or repeated entities
- Minimum 10 rows with a valid target required
- Maximum 50 categories allowed for one-hot encoding
- Class weights set to "balanced" to handle imbalanced datasets
- No hyperparameter tuning available
   - Clearly labeled as AI INTERPRETATION

6. **Possible Risks**
   - AI-generated from statistical facts
   - References actual column names and values from computed facts
   - Potential risks or negative patterns identified
   - Clearly labeled as AI INTERPRETATION

7. **Actionable Recommendations**
   - AI-generated from statistical facts
   - Specific, step-by-step recommendations
   - Business-oriented next steps
   - Clearly labeled as AI INTERPRETATION

### Fact-AI Separation
- **STATISTICAL FACTS:** Computed from data using pandas, scikit-learn, etc.
  - Numbers cannot be invented
  - Always reference actual data values
  - Clearly labeled in UI with "Computed from data" section

- **AI INTERPRETATION:** Generated by OpenRouter model based on stated facts only
  - Model must clearly label each section
  - Must not invent numbers or statistics
  - Must reference only values explicitly stated in the facts
  - Clearly labeled in UI with "AI interpretation" section

### Regeneration
- "Regenerate insights" button recomputes statistics and requests fresh AI analysis
- Statistical facts are always recomputed from current dataset
- AI interpretations are regenerated from the OpenRouter model

### Insufficient Data Handling
- Minimum 5 rows and 1 column required for basic analysis
- User-friendly message if dataset too small for insights
- AI features gracefully disabled when insufficient data
- Computed facts may still be available even without AI interpretations
5. Message added to chat history (both user and assistant messages)

### Quick Analysis Buttons
- "Dataset summary": Generates overview of key patterns
- "Correlation insights": Shows strong correlation pairs
- "Missing values": Displays missing value summary
- "Clear Chat History": Resets conversation state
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
│   ├── data_cleaner.py                                 # Data cleaning operations
│   ├── data_quality.py                                 # Heuristic quality scoring
│   ├── ai_assistant.py                                 # OpenRouter AI client
│   ├── eda.py                                          # Exploratory data analysis
│   ├── predictive_analytics.py                         # Holdout model training/evaluation
│   └── report_generator.py                             # Report generation (Markdown/Excel/PDF)

├── pages/                                              # Streamlit pages (st.navigation)
│   ├── 0_Home.py                                       # Welcome dashboard and upload
│   ├── 1_Dataset_Overview.py                         # Dataset quality and profile
│   ├── 2_Data_Cleaning.py                            # Interactive data cleaning
│   ├── 3_Exploratory_Analysis.py                     # Charts and statistics
│   ├── 4_AI_Data_Assistant.py                        # Natural language AI queries
│   ├── 5_Insights_Report.py                          # Markdown/Excel/PDF reports
│   ├── 6_Business_Insights.py                        # AI business insights
│   └── 7_Predictive_Analytics.py                     # Holdout model training

├── ui/                                                 # Streamlit UI components and styling
│   ├── __init__.py                                     # Package init
│   ├── components.py                                   # Reusable UI components
│   ├── styles.py                                       # Custom CSS (dark/light themes)
│   ├── logo.svg                                      # Application logo
│   └── favicon.ico                                   # Application favicon

├── reports/                                            # Generated reports directory (gitignored)
└── .streamlit/
    └── secrets.toml                                    # Streamlit secrets (API key for production)
```
   - Dataset Overview: Quality summary and column profiles
   - Data Cleaning: Interactive cleaning tools
   - Exploratory Analysis: Visualizations and statistics
   - AI Data Assistant: Natural language queries
   - Business Insights: AI-generated findings
   - Insights Report: Report generation and download
   - Predictive Analytics: Holdout model evaluation
3. **Core Modules (modules/):** Business logic separated by concern:
   - `data_loader.py`: File ingestion and validation
   - `data_profiler.py`: Dataset profiling and metadata
   - `data_cleaner.py`: Cleaning operations and transformations
   - `data_quality.py`: Heuristic quality scoring and type suggestions
   - `ai_assistant.py`: OpenRouter API client and prompt building
   - `eda.py`: Exploratory data analysis functions
   - `predictive_analytics.py`: Holdout model training and evaluation
   - `report_generator.py`: Markdown/Excel/PDF report generation
   - `visualizations.py`: Plotly chart generation
4. **Utilities (utils/):** Configuration and helper functions:
   - `config.py`: Central constants and settings
   - `helpers.py`: Utility functions (formatting, type detection)
5. **UI Components (ui/):** Streamlit components and styling:
   - `components.py`: Reusable UI components (init_ui, render_*)
   - `styles.py`: Custom CSS theming (dark/light modes)
   - Assets: logo.svg, favicon.svg

### Data Flow
Dataset Upload → Validation → Loading → Profiling → Cleaning (optional) → EDA → AI Analysis → Report Generation

### AI Integration Workflow
User Question → Build Analysis Prompt (metadata only) → OpenRouter Client → Response → Display as Text (never executed)
- Outlier detection and removal (IQR method)
- Convert column data types (numeric, datetime, category, string)
- Undo/redo stack for cleaning operations (bounded memory)
- Before-and-after statistics comparison

### Exploratory Data Analysis (EDA)
- Interactive histograms, box plots, scatter plots, bar charts, pie charts
- Missing values heatmap visualization
- Correlation matrix heatmap with strong correlation identification
- Descriptive statistics (count, mean, median, mode, std, variance, min, max, quartiles, skewness, kurtosis)
- Outlier detection per column
- Monotonic trend detection over row order
- Skewness analysis
- Constant and high-cardinality column detection
- Categorical variable analysis (top values, frequency distribution)

### AI Data Assistant
- Natural language questions about dataset summaries (not raw data)
- Powered by OpenRouter API (OpenAI-compatible)
- Separates statistical facts from AI interpretations
- Graceful handling when API key is not configured
- Explicit safety rules: no code generation, no SQL suggestions
- Configurable model (default: openai/gpt-4o-mini)
- Temperature and token limits for controlled responses

### Business Insights Generation
- Seven categories of analysis: Data Patterns, Trends, Unusual Observations, Correlations, Business Opportunities, Risks, Recommendations
- Statistical facts computed locally from data
- AI-generated interpretations sent to OpenRouter model
- Clear labeling of STATISTICAL FACTS vs AI INTERPRETATION in UI
- Regenerate insights to recompute statistics and request fresh AI analysis
- Handles insufficient data gracefully
- Requires OpenRouter API key for AI component

### Predictive Analytics
- Regression and classification tasks with holdout evaluation
- Model options: Linear model (Logistic/Linear Regression) or Random Forest
- Fit imputation, encoding, and scaling only on training rows
- Review task-appropriate metrics, predictions, and diagnostic charts
- Warns that random splits are unsuitable for time series or grouped entities

### Insights Report Generation
- Generate professional Markdown analysis reports
- Download formatted Excel reports with overview, statistics, correlations, AI insights, and dataset preview sheets
- Download PDF reports
- Download cleaned dataset as CSV
- Select which report sections to include at generation time
- Dataset name, dimensions, and quality summary included
- Data quality summary (missing values, duplicates) in report
- Visualization descriptions embedded in reports
- Report sections: overview, missing, duplicates, statistics, correlations, AI insights, chart descriptions
7. Enable predictive modeling with holdout evaluation
8. Produce professional reports in multiple formats (Markdown, Excel, PDF)
9. Ensure data security and privacy throughout the analysis workflow
10. Document the entire process for reproducibility and transparency
# DataMind AI

## Project Overview

DataMind AI is a professional AI-powered Data Analyst Assistant built with Streamlit. It helps users explore, understand, and gain insights from their datasets through automated profiling, interactive visualizations, and AI-powered analysis.

## Features

### Dataset Upload & Profiling
- Upload CSV and Excel files (up to 200 MB)
- Automatic encoding detection for CSV files
- Dataset shape, memory usage, and column type detection
- Missing values analysis per column
- Duplicate record detection

### Data Cleaning
- Remove duplicate rows
- Fill missing values (mean, median, mode, constant strategies)
- Drop high-missing columns (>50% threshold)
- Outlier detection and removal (IQR method)
- Convert column data types (numeric, datetime, category, string)
- Before-and-after cleaning statistics

### Exploratory Analysis
- Interactive Plotly charts with consistent styling
- Histograms, box plots, scatter plots, bar charts, pie charts
- Missing values heatmap
- Correlation matrix heatmap
- Descriptive statistics (mean, median, mode, std, variance, quartiles, skewness, kurtosis)
- Outlier detection per column
- Monotonic trend detection over row order
- Skewness analysis
- Constant and high-cardinality column detection

### AI Data Assistant
- Natural language questions about your data
- Powered by OpenRouter API (GPT-4o-mini model)
- Separates statistical facts from AI interpretations
- Graceful handling when API key is not configured
- No code generation or SQL suggestions (safety rule)

### Predictive Analytics
- Train regression or classification models with a held-out test set
- Choose linear or random forest models and select feature columns
- Fit imputation, encoding, and scaling only on training rows
- Review task-appropriate metrics, predictions, and diagnostic charts
- Warns that random splits are unsuitable for time series or grouped entities

### Business Insights
- **7 categories of analysis:**
  1. Important Data Patterns (computed statistical facts)
  2. Positive and Negative Trends (time-based and correlation-based)
  3. Unusual Observations (outliers, high-missing, low-variance, extremes)
  4. Important Correlations (strong positive/negative and moderate)
  5. Business Opportunities (AI-generated from facts)
  6. Possible Risks (AI-generated from facts)
  7. Actionable Recommendations (AI-generated from facts)
- Statistical facts are computed from data; AI provides interpretations
- Clear labeling of STATISTICAL FACTS vs AI INTERPRETATION
- Regenerate insights to recompute statistics and request fresh AI analysis
- Handles insufficient data gracefully

### Insights Report
- Generate professional Markdown analysis reports
- Download formatted Excel reports with overview, statistics, correlations, AI insights, and dataset preview sheets
- Download PDF reports
- Download cleaned dataset as CSV
- Select which report sections to include
- Dataset name, dimensions, and quality summary included
- Data quality summary (missing values, duplicates)
- Visualizations embedded in HTML report

### AI API Key Configuration
- Get API key from: https://openrouter.ai/keys
- Add OPENROUTER_API_KEY=your_openrouter_api_key_here to .env file
- Or add to Streamlit secrets: .streamlit/secrets.toml
- Default model: openai/gpt-4o-mini

## Technology Stack

- **Framework:** Streamlit 1.67.0
- **Data Processing:** pandas, numpy
- **Statistics:** scipy, scikit-learn
- **Visualization:** plotly, altair
- **AI:** OpenRouter API (OpenAI-compatible)
- **Environment:** python-dotenv
- **UI Customization:** Custom CSS with glassmorphism design

## Installation

1. Clone the repository or download the project files
2. Install dependencies:
   `ash
   pip install streamlit plotly scikit-learn openpyxl python-dotenv openai
   `
3. Create a .env file in the project root with your OpenRouter API key:
   `
OPENROUTER_API_KEY=your_openrouter_api_key_here
   `
   *Alternatively, add OPENROUTER_API_KEY to .streamlit/secrets.toml*

4. Run the application:
   `ash
   streamlit run app.py
   `

## How to Run the Application

`ash
streamlit run app.py
`

The app will open in your default browser at http://localhost:8501.

### Navigation

Use the sidebar to navigate the workspace:
- **Overview** - Dashboard and dataset upload
- **Dataset Explorer** - Dataset structure, quality, and preview
- **Data Cleaning** - Clean and preprocess a working copy
- **Exploratory Analysis** - Visualizations and statistics
- **AI Data Assistant** - Ask natural-language questions about dataset summaries
- **Auto Insights** - Computed findings with optional AI interpretation
- **Predictive Analytics** - Holdout-evaluated regression and classification
- **Reports & Export** - Preview and download Markdown reports

## API Key Configuration

1. Get your free OpenRouter API key at: https://openrouter.ai/keys
2. Add it to a .env file in the project root:
   `
OPENROUTER_API_KEY=your_openrouter_api_key_here
   `
3. Restart the Streamlit app
4. The AI features will be enabled automatically

*You can also store the key in Streamlit secrets (\.streamlit\secrets.toml) for production deployment.*

## File Structure

`
DataMind-AI/
├── app.py                                              # Main application entry point
├── requirements.txt                                    # Python dependencies
├── .env                                                # Environment variables (API key)
├── .env.example                                       # Example .env file
├── data/                                               # Data directory
│   └── reports/                                       # Generated reports directory
├── modules/                                            # Analysis modules
│   ├── data_loader.py                                 # File upload and loading
│   ├── data_profiler.py                               # Dataset profiling
│   ├── data_cleaner.py                                # Data cleaning operations
│   ├── eda.py                                         # Exploratory data analysis
│   ├── predictive_analytics.py                        # Holdout model training and evaluation
│   ├── ai_assistant.py                                # OpenRouter AI client
│   ├── visualizations.py                              # Plotly chart generation
│   └── report_generator.py                            # Report generation
├── pages/                                              # Streamlit pages
│   ├── 0_Home.py                                      # Welcome dashboard
│   ├── 1_Dataset_Overview.py                         # Upload and exploration
│   ├── 2_Data_Cleaning.py                            # Cleaning operations
│   ├── 3_Exploratory_Analysis.py                     # Charts and stats
│   ├── 4_AI_Data_Assistant.py                        # Natural language queries
│   ├── 5_Insights_Report.py                          # Markdown/HTML reports
│   ├── 6_Business_Insights.py                        # AI business insights
│   └── 7_Predictive_Analytics.py                     # Predictive analytics lab
├── ui/                                                 # UI components and styles
│   ├── components.py                                  # Reusable Streamlit components
│   └── styles.py                                      # Custom CSS styling
└── utils/                                              # Utility modules
    ├── config.py                                      # Application constants
    └── helpers.py                                     # Helper functions
`

## Theme customization

The default Midnight Teal theme is defined in `.streamlit/config.toml`.
`ui/styles.py` contains the shared dark and light design tokens, spacing, borders,
and responsive behavior. Use the sidebar's **Light mode** toggle to switch
appearance; shared page headings and metrics are in `ui/components.py`.
