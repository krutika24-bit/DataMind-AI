# DataMind AI - System Architecture


## Overview

## Frontend-Backend Communication

## Core Modules


## UI Components

## Data Flow

## AI Integration Workflow

## Database Architecture

## Security Architecture

### API Key Handling
- `.env` file is gitignored (never committed)
- API key resolution order: explicit arg → `st.secrets` → `os.getenv()`
- API key never logged or returned to UI
- Key validation: must not be "your_openrouter_api_key_here" placeholder

### File Upload Protections
- Extension validation: `.csv`, `.xlsx`, `.xls` only
- Size validation: 200 MB maximum
- Encoding detection with fallback chain
- Malicious formula prevention in CSV exports

### Code Execution Security
- AI system prompts explicitly forbid code generation
- AI responses displayed as text only, never executed
- Built-in prompt construction limits context to metadata

### Error Handling
- User-friendly error messages (no stack traces in production)
- AI errors return generic messages (not raw exceptions)
- try/except blocks in all critical paths
- Empty dataset handling with user messages

## Chart Template

All visualizations use consistent styling:
- Template: `plotly_dark` (dark) or `plotly_white` (light)
- Height: 420px consistent across all charts
- Color palette: 10-color palette from `ui/styles.py`
- Font: Inter, sans-serif (dark: `#F1F5F9`, light: `#142033`)
- Margin: l=40, r=24, t=56, b=40
- Paper background: Matches mode (dark: `#111C2E`, light: `#FFFFFF`)

DataMind AI does not use a traditional database for dataset storage:
- Datasets held in Streamlit session state (memory)
- Uploaded files processed in-memory and discarded after session end
- Generated reports saved as files to `reports/` directory
- No persistent user data storage between sessions
- Configuration via `.env` or Streamlit secrets (API key, model selection)

User Question → Build Analysis Prompt (system prompt + dataset metadata only) → OpenRouter Client → Model Inference → Response Text (never executable) → Display in Chat Interface → Add to Chat History

Dataset Upload → Validation → Loading → Session State → Profiling → [Optional] Cleaning (undo stack) → EDA → AI Analysis (metadata only) → Business Insights → Report Generation → Download (CSV/Excel/PDF/Markdown)

### `ui/components.py`
Reusable Streamlit components: `init_ui()`, `render_page_header()`, `render_section_header()`, `render_kpi_card()`, `render_kpi_row()`, `render_empty_state()`, `render_file_upload_help()`.

### `ui/styles.py`
Custom CSS theming with dark mode (default: `#0B1220` background) and light mode (sidebar toggle), responsive design, 10-color palette, consistent font and spacing.
### `modules/data_loader.py`
File ingestion and validation. Key functions: `load_dataset()`, `load_csv()`, `load_excel()`, `validate_file()`.

### `modules/data_profiler.py`
Dataset profiling and metadata. Key functions: `get_basic_info()`, `get_missing_values()`, `get_duplicates()`, `get_column_profiles()`.

### `modules/data_cleaner.py`
Data cleaning with undo support. Key functions: `remove_duplicates()`, `fill_missing()`, `drop_high_missing_columns()`, `convert_column_types()`, `remove_outliers_iqr()`.

### `modules/data_quality.py`
Quality scoring and type suggestions. Key functions: `analyze_data_quality()`, `preview_quality_actions()`, `_suggested_column_types()`.

### `modules/ai_assistant.py`
OpenRouter API client. Key functions: `OpenRouterClient`, `build_system_prompt()`, `build_analysis_prompt()`, `test_connection()`.

### `modules/eda.py`
Exploratory data analysis. Key functions: `descriptive_statistics()`, `correlation_matrix()`, `detect_outliers_iqr()`, `get_correlation_insights()`.

### `modules/predictive_analytics.py`
Holdout evaluation. Key functions: `get_predictive_feature_columns()`, `run_predictive_analysis()`.

### `modules/report_generator.py`
Report generation. Key functions: `generate_report_markdown()`, `generate_excel_report()`, `generate_pdf_report()`.

### `modules/visualizations.py`
Plotly chart generation. Key functions: `plot_missing_values_heatmap()`, `plot_correlation_heatmap()`, `plot_histogram()`, `plot_boxplot()`, `plot_scatter()`, `plot_bar()`, `plot_pie()`.
Since DataMind AI is built with Streamlit, the frontend and backend run in the same process:
- Single process architecture
- Session state for data persistence
- Internal function calls (no REST API)
DataMind AI is a Streamlit-based AI-powered data analytics platform.
# DataMind AI - System Architecture

DataMind AI is a Streamlit-based AI-powered data analytics platform that unifies frontend and backend into a single Python process. The architecture is designed to be modular, maintainable, and scalable while keeping the user experience simple.

Streamlit-based AI data analytics platform.
