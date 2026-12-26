# 🧠 DataMind AI
### Turn Data into Intelligence

**DataMind AI** is an AI-powered data analytics platform that helps users explore, clean, visualize, and understand their datasets without requiring programming knowledge.

Built using **Python and Streamlit**, it combines traditional data analytics, machine learning, and AI-powered assistance to transform raw data into meaningful insights.

**Author:** Krutika Bhoi

---

## 🚀 Key Features

- **Dataset Upload:** Upload CSV and Excel files with automatic validation and encoding detection.
- **Data Profiling:** Analyze dataset structure, column types, missing values, and duplicate records.
- **Data Cleaning:** Handle missing values, remove duplicates, detect outliers, and convert data types.
- **Exploratory Data Analysis (EDA):** Generate interactive charts, correlation heatmaps, and statistical summaries.
- **AI Data Assistant:** Ask questions about your dataset using natural language.
- **Business Insights:** Discover important patterns, trends, correlations, risks, and business opportunities.
- **Predictive Analytics:** Build regression and classification models using Machine Learning.
- **Report Generation:** Export professional analysis reports in PDF, Excel, and Markdown formats.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Framework | Streamlit |
| Data Processing | Pandas, NumPy |
| Statistics & ML | SciPy, Scikit-learn |
| Visualization | Plotly |
| AI Integration | OpenRouter API |
| Report Generation | ReportLab, OpenPyXL |
| Environment Management | Python-dotenv |
| UI Design | Custom CSS, Glassmorphism |

---

## 🏗️ Project Architecture

```text
DataMind-AI/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── modules/
│   ├── data_loader.py
│   ├── data_profiler.py
│   ├── data_cleaner.py
│   ├── data_quality.py
│   ├── eda.py
│   ├── ai_assistant.py
│   ├── predictive_analytics.py
│   ├── visualizations.py
│   └── report_generator.py
│
├── pages/
│   ├── 0_Home.py
│   ├── 1_Dataset_Overview.py
│   ├── 2_Data_Cleaning.py
│   ├── 3_Exploratory_Analysis.py
│   ├── 4_AI_Data_Assistant.py
│   ├── 5_Insights_Report.py
│   ├── 6_Business_Insights.py
│   └── 7_Predictive_Analytics.py
│
├── ui/
│   ├── components.py
│   ├── styles.py
│   └── logo.svg
│
├── utils/
│   ├── config.py
│   └── helpers.py
│
└── data/
```

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/krutika24-bit/DataMind-AI.git
cd DataMind-AI
```

### 2. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure AI API Key

Get your API key from [OpenRouter](https://openrouter.ai/keys).

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=openai/gpt-4o-mini
```

**Note:** Never upload your actual API key or `.env` file to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

Open your browser:

```text
http://localhost:8501
```

---

## 🤖 AI Integration

DataMind AI uses the OpenRouter API to provide intelligent data assistance.

AI-powered capabilities include:
- Natural language dataset queries.
- Automated business insights.
- Data-driven recommendations.
- AI-assisted report generation.

**Data Privacy:** The AI assistant uses dataset metadata and column summaries rather than sending raw dataset rows to the AI model.

---

## 📊 Machine Learning

DataMind AI supports:

- **Regression:** Predict continuous numerical values.
- **Classification:** Predict categorical outcomes.
- **Algorithms:** Linear Regression, Logistic Regression, Random Forest.
- **Evaluation:** Accuracy, F1 Score, R², MAE, and RMSE.

The platform uses preprocessing pipelines to help prevent data leakage during model evaluation.

---

## 🔒 Security

- API keys managed through environment variables or Streamlit secrets.
- Sensitive configuration files excluded through `.gitignore`.
- Uploaded data is not included in AI prompts as raw rows.
- Formula injection protection during cleaned CSV export.
- Input validation for uploaded datasets.

---

## 🔮 Future Enhancements

- Time Series Forecasting.
- Advanced Clustering and Segmentation.
- Model Explainability using SHAP.
- Interactive Dashboards.
- Cloud Storage Integration.
- User Authentication and Project Saving.
- Advanced AI Analytics.

---

## 📸 Screenshots

*Application screenshots will be added soon.*

---

## 👩‍💻 Author

**Krutika Bhoi**

MCA Student | Data Science Enthusiast | AI & ML Developer

- GitHub: [@krutika24-bit](https://github.com/krutika24-bit)
- LinkedIn: [Krutika Bhoi](https://linkedin.com/in/bhoi-krutika2005/)

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

⭐ If you find DataMind AI interesting, consider giving this repository a star!

**DataMind AI – Turn Data into Intelligence.**
