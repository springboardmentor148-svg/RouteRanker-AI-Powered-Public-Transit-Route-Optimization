
import pandas as pd
import plotly.express as px
import streamlit as st


def show_route_distribution(dataframe):
    """Display the number of routes in each city."""

    if dataframe is None or dataframe.empty:
        st.info("Route distribution data is unavailable.")
        return

    if "city" not in dataframe.columns:
        st.warning("The dataset does not contain a city column.")
        return

    counts = dataframe["city"].value_counts().reset_index()
    counts.columns = ["City", "Routes"]

    figure = px.bar(
        counts,
        x="City",
        y="Routes",
        title="Routes by City",
        text="Routes"
    )

    figure.update_layout(
        xaxis_title="City",
        yaxis_title="Number of Routes"
    )

    st.plotly_chart(figure, use_container_width=True)


def show_prediction_distribution(dataframe, column):
    """Display prediction categories."""

    if dataframe is None or column not in dataframe.columns:
        st.info(f"{column} is unavailable.")
        return

    counts = (
        dataframe[column]
        .fillna("Unknown")
        .astype(str)
        .value_counts()
        .rename_axis("Category")
        .reset_index(name="Routes")
    )

    figure = px.pie(
        counts,
        names="Category",
        values="Routes",
        title=f"{column.replace('_', ' ').title()} Distribution",
        hole=0.35
    )

    st.plotly_chart(figure, use_container_width=True)


def show_feature_distribution(dataframe, feature):
    """Display a histogram for a numerical feature."""

    if dataframe is None or feature not in dataframe.columns:
        st.info(f"{feature} is unavailable.")
        return

    values = pd.to_numeric(
        dataframe[feature],
        errors="coerce"
    ).dropna()

    if values.empty:
        st.info("No numeric observations are available.")
        return

    figure = px.histogram(
        x=values,
        nbins=30,
        title=f"Distribution of {feature.replace('_', ' ').title()}",
        labels={
            "x": feature,
            "y": "Number of Routes"
        }
    )

    st.plotly_chart(figure, use_container_width=True)


def show_cluster_distribution(dataframe, column):
    """Display the distribution of clustering assignments."""

    if dataframe is None or column not in dataframe.columns:
        st.info(f"{column} is unavailable.")
        return

    counts = (
        dataframe[column]
        .fillna("Missing")
        .astype(str)
        .value_counts()
        .rename_axis("Cluster")
        .reset_index(name="Routes")
    )

    figure = px.bar(
        counts,
        x="Cluster",
        y="Routes",
        title=f"{column.replace('_', ' ').title()} Distribution",
        text="Routes"
    )

    st.plotly_chart(figure, use_container_width=True)
