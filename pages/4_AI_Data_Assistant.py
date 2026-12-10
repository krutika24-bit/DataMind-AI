"""
Page 4: AI Data Assistant

Provides a chat interface where users can ask natural-language questions
about their dataset. Uses the OpenRouter API (OpenAI-compatible) for AI-powered responses.
"""

import streamlit as st
from typing import List, Dict, Any

from modules.ai_assistant import (
    OpenRouterClient,
    build_analysis_prompt,
    build_insights_prompt,
    test_connection,
)
from modules.data_profiler import get_basic_info, get_column_profiles, get_missing_values
from modules.eda import get_correlation_insights, correlation_matrix
from ui.components import render_empty_state, render_page_header, render_section_header


def render():
    """Render the AI Data Assistant page."""
    render_page_header(
        "AI data assistant",
        "Ask questions about dataset summaries. Uploaded records are not sent as raw rows.",
    )

    if st.session_state.df is None:
        render_empty_state(
            title="No dataset loaded",
            message="Upload a dataset from Home to start a conversation about its profile.",
        )
        return

    df = st.session_state.df

    # ------------------------------------------------------------------
    # Initialize OpenRouter client (model read from config)
    # ------------------------------------------------------------------
    client = OpenRouterClient()

    # ------------------------------------------------------------------
    # API key configuration check
    # ------------------------------------------------------------------
    if not client.is_configured():
        st.error(
            "**OpenRouter API key not configured.**\n\n"
            "To enable the AI assistant:\n"
            "1. Get an API key from https://openrouter.ai/keys\n"
            "2. Add it to `.env` as `OPENROUTER_API_KEY=your_key`\n"
            "   Or add it to `.streamlit/secrets.toml`\n"
            "3. Restart the application"
        )
        st.info(
            "You can still use all other features (EDA, cleaning, visualizations) without the AI assistant."
        )
        return

    # ------------------------------------------------------------------
    # Connection test (optional, for debugging)
    # ------------------------------------------------------------------
    with st.expander("🔧 API Connection Test", expanded=False):
        st.caption("Verify your OpenRouter API key and model are working.")
        if st.button("Test Connection", key="test_conn"):
            result = test_connection()
            if result["success"]:
                st.success(f"✅ {result['message']}")
            else:
                st.error(f"❌ {result['message']}")

    # ------------------------------------------------------------------
    # Prepare dataset context (metadata + summaries, never raw data)
    # ------------------------------------------------------------------
    dataset_info = get_basic_info(df)
    column_profiles = get_column_profiles(df)
    missing_df = get_missing_values(df)
    missing_summary = (
        f"{len(missing_df)} columns with missing values"
        if not missing_df.empty
        else "No missing values"
    )

    corr_matrix = correlation_matrix(df)
    corr_insights = (
        get_correlation_insights(corr_matrix) if not corr_matrix.empty else []
    )

    # ------------------------------------------------------------------
    # Initialize chat history in session state
    # ------------------------------------------------------------------
    if "ai_chat_history" not in st.session_state:
        st.session_state.ai_chat_history = []

    # ------------------------------------------------------------------
    # Chat interface
    # ------------------------------------------------------------------
    render_section_header("Conversation")

    # Display chat history
    for message in st.session_state.ai_chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    render_section_header("Suggested questions")
    suggested_questions = [
        "Summarize the dataset's key patterns.",
        "Which columns have the most missing values?",
        "What relationships stand out in the numeric columns?",
    ]
    suggestion_columns = st.columns(len(suggested_questions))
    for index, (column, question) in enumerate(
        zip(suggestion_columns, suggested_questions)
    ):
        with column:
            if st.button(question, key=f"suggest_{index}"):
                st.session_state.suggested_question = question

    user_question = st.chat_input(
        "Ask a question about your data",
        key="ai_chat_input",
    )
    if not user_question:
        user_question = st.session_state.pop("suggested_question", None)

    if user_question:
        # Add user message to history
        st.session_state.ai_chat_history.append(
            {"role": "user", "content": user_question}
        )
        with st.chat_message("user"):
            st.markdown(user_question)

        # Generate AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                messages = build_analysis_prompt(
                    user_question=user_question,
                    dataset_info=dataset_info,
                    column_profiles=column_profiles,
                )
                response = client.chat(messages)
                st.markdown(response)
                st.session_state.ai_chat_history.append(
                    {"role": "assistant", "content": response}
                )

    # ------------------------------------------------------------------
    # Quick action buttons
    # ------------------------------------------------------------------
    with st.expander("Quick analysis"):

        col_q1, col_q2, col_q3 = st.columns(3)

        with col_q1:
            if st.button("Dataset summary", key="quick_summary"):
                with st.spinner("Generating summary..."):
                    messages = build_insights_prompt(
                        dataset_info=dataset_info,
                        correlation_insights=corr_insights,
                        missing_info=missing_summary,
                    )
                    response = client.chat(messages)
                    st.session_state.ai_chat_history.append(
                        {"role": "assistant", "content": response}
                    )
                    with st.chat_message("assistant"):
                        st.markdown(response)

        with col_q2:
            if st.button("Correlation insights", key="quick_corr"):
                if corr_insights:
                    corr_text = "\n".join(
                        f"- {ins['column_1']} / {ins['column_2']}: "
                        f"{ins['correlation']} ({ins['direction']})"
                        for ins in corr_insights[:10]
                    )
                    st.info(corr_text)
                else:
                    st.info("No strong correlations found.")

        with col_q3:
            if st.button("Missing values", key="quick_missing"):
                if not missing_df.empty:
                    st.dataframe(missing_df, width="stretch", hide_index=True)
                else:
                    st.info("No missing values in the dataset.")

    # ------------------------------------------------------------------
    # Clear chat
    # ------------------------------------------------------------------
    if st.session_state.ai_chat_history:
        if st.button("🗑️ Clear Chat History", key="clear_chat"):
            st.session_state.ai_chat_history = []
            st.rerun()