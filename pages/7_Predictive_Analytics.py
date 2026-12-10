"""Holdout-evaluated classification and regression workflows."""

import plotly.express as px
import streamlit as st

from modules.predictive_analytics import (
    MODEL_OPTIONS,
    get_predictive_feature_columns,
    run_predictive_analysis,
)
from ui.components import (
    render_empty_state,
    render_page_header,
    render_section_header,
)


def render() -> None:
    """Render the Predictive Analytics Lab."""
    render_page_header(
        "Predictive analytics",
        "Train a tabular model and evaluate it on a held-out test set.",
    )

    dataframe = st.session_state.df
    if dataframe is None:
        render_empty_state(
            title="No dataset loaded",
            message="Upload a dataset from Home before training a model.",
        )
        return

    if st.session_state.get("predictive_source") is not dataframe:
        st.session_state.pop("predictive_result", None)
        st.session_state.pop("predictive_source", None)

    supported_columns = get_predictive_feature_columns(dataframe)
    if len(supported_columns) < 2:
        st.warning(
            "This dataset needs at least two supported columns (a target and a feature)."
        )
        return

    render_section_header("Configure a holdout experiment")
    with st.form("predictive_analysis_form"):
        task = st.selectbox(
            "Prediction task",
            options=["regression", "classification"],
            format_func=lambda value: value.title(),
        )
        target = st.selectbox("Target column", options=supported_columns)
        available_features = [
            column for column in supported_columns if column != target
        ]
        feature_columns = st.multiselect(
            "Feature columns",
            options=available_features,
            default=available_features,
            help="Remove identifiers or columns that would not be available when making a real prediction.",
        )
        model_name = st.selectbox("Model", options=MODEL_OPTIONS)
        test_percentage = st.slider(
            "Test set size",
            min_value=10,
            max_value=50,
            value=20,
            step=5,
            format="%d%%",
            help="Rows in the test set are not used to fit preprocessing or the model.",
        )
        submitted = st.form_submit_button(
            "Train and evaluate",
            type="primary",
            width="stretch",
        )

    if submitted:
        if not feature_columns:
            st.error("Select at least one feature column.")
        else:
            with st.spinner("Training the model and evaluating the holdout set..."):
                try:
                    result = run_predictive_analysis(
                        dataframe,
                        target=target,
                        task=task,
                        model_name=model_name,
                        test_fraction=test_percentage / 100,
                        feature_columns=feature_columns,
                    )
                except (TypeError, ValueError) as exc:
                    st.error(f"Could not train this model: {exc}")
                else:
                    st.session_state.predictive_result = result
                    st.session_state.predictive_source = dataframe

    result = st.session_state.get("predictive_result")
    if result is None:
        st.info(
            "Choose a target and features, then train a model to see holdout metrics "
            "and prediction diagnostics."
        )
        return

    render_section_header(
        f"{result['task'].title()} results",
        f"{result['model_name']} · target: {result['target']} · "
        f"{result['train_rows']:,} training rows · {result['test_rows']:,} test rows",
    )
    metric_columns = st.columns(len(result["metrics"]))
    for column, (label, value) in zip(
        metric_columns, result["metrics"].items()
    ):
        with column:
            st.metric(label, f"{value:.3f}")

    st.caption(
        f"Features used: {', '.join(map(str, result['feature_columns']))}"
    )
    for note in result["notes"]:
        st.caption(note)

    predictions = result["predictions"]
    if result["task"] == "regression":
        figure = px.scatter(
            predictions,
            x="Actual",
            y="Predicted",
            title="Actual vs. predicted values",
            labels={"Actual": "Actual value", "Predicted": "Predicted value"},
        )
        lower = min(predictions["Actual"].min(), predictions["Predicted"].min())
        upper = max(predictions["Actual"].max(), predictions["Predicted"].max())
        figure.add_shape(
            type="line",
            x0=lower,
            y0=lower,
            x1=upper,
            y1=upper,
            line={"dash": "dash", "color": "#14B8A6"},
        )
        st.plotly_chart(figure, width="stretch")
    else:
        confusion = result["confusion_matrix"]
        figure = px.imshow(
            confusion,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="Teal",
            labels={"x": "Predicted class", "y": "Actual class", "color": "Rows"},
            title="Holdout confusion matrix",
        )
        st.plotly_chart(figure, width="stretch")

    render_section_header("Holdout predictions")
    st.dataframe(predictions, width="stretch")
