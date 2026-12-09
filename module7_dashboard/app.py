import os
import glob
import re
import warnings

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from streamlit_option_menu import option_menu
from PIL import Image

warnings.filterwarnings("ignore")


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="RouteRanker | Transit Analytics",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_ROOT = r"E:\Infosys"

MODULE1_DIR = os.path.join(PROJECT_ROOT, "module1_data_collection")
MODULE2_DIR = os.path.join(PROJECT_ROOT, "module2_feature_engineering")
MODULE3_DIR = os.path.join(PROJECT_ROOT, "module3_exploratory_data_analysis")
MODULE4_DIR = os.path.join(PROJECT_ROOT, "module4_preprocessing")
MODULE5_DIR = os.path.join(PROJECT_ROOT, "module5_model_development")
MODULE6_DIR = os.path.join(PROJECT_ROOT, "module6_model_inference_optimization")
MODULE7_DIR = os.path.join(PROJECT_ROOT, "module7_dashboard")

MODULE2_OUTPUTS = os.path.join(MODULE2_DIR, "outputs")
MODULE3_OUTPUTS = os.path.join(MODULE3_DIR, "outputs")
MODULE5_OUTPUTS = os.path.join(MODULE5_DIR, "outputs")
MODULE6_OUTPUTS = os.path.join(MODULE6_DIR, "outputs")

MAIN_DATASET = os.path.join(
    MODULE2_OUTPUTS,
    "all_cities_route_features_with_length_and_headway.csv"
)

MODULE4_DIRS = [
    MODULE4_DIR,
    os.path.join(MODULE4_DIR, "outputs")
]


# ==========================================================
# 2. PROFESSIONAL THEME
# ==========================================================

st.markdown("""
<style>

.stApp {
    background: #F1F5F9;
    color: #172033;
}

[data-testid="stHeader"] {
    background: #F1F5F9;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

section[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #D8E1EC;
}

section[data-testid="stSidebar"] * {
    color: #243247;
}

h1, h2, h3, h4 {
    color: #172B4D !important;
    font-weight: 750 !important;
}

p, label, span, li {
    color: #334155;
}

.stCaption, [data-testid="stCaptionContainer"] {
    color: #64748B !important;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DCE5F0;
    padding: 17px;
    border-radius: 12px;
    box-shadow: 0 2px 7px rgba(15, 23, 42, 0.04);
}

div[data-testid="stMetric"] label {
    color: #52647A !important;
    font-size: 13px !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #174EA6 !important;
    font-size: 27px !important;
    font-weight: 800 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: #16804A !important;
}

.metric-card {
    background: #FFFFFF;
    border: 1px solid #DCE5F0;
    border-radius: 13px;
    padding: 19px;
    min-height: 120px;
    box-shadow: 0 2px 7px rgba(15, 23, 42, 0.04);
}

.metric-label {
    color: #52647A !important;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #174EA6 !important;
    font-size: 27px;
    font-weight: 800;
    margin-top: 8px;
}

.metric-note {
    color: #64748B !important;
    font-size: 11px;
    margin-top: 5px;
}

.section-heading {
    color: #172B4D !important;
    font-size: 18px;
    font-weight: 750;
    margin-top: 23px;
    margin-bottom: 12px;
}

.info-panel {
    background: #E8F1FF;
    color: #174078 !important;
    border-left: 4px solid #2563EB;
    padding: 15px;
    border-radius: 9px;
    margin-bottom: 12px;
}

.info-panel b {
    color: #174078 !important;
}

.warning-panel {
    background: #FFF4E5;
    color: #854D0E !important;
    border-left: 4px solid #E59A23;
    padding: 15px;
    border-radius: 9px;
    margin: 12px 0;
}

.warning-panel b {
    color: #854D0E !important;
}

.module-card {
    background: #FFFFFF;
    border: 1px solid #DCE5F0;
    border-radius: 12px;
    padding: 17px;
    min-height: 125px;
    margin-bottom: 12px;
}

.module-number {
    color: #2563EB !important;
    font-size: 12px;
    font-weight: 800;
}

.module-name {
    color: #172B4D !important;
    font-size: 15px;
    font-weight: 750;
    margin-top: 8px;
}

.module-description {
    color: #64748B !important;
    font-size: 12px;
    margin-top: 5px;
}

.home-brand-banner {
    background: linear-gradient(120deg, #DBEAFE 0%, #FFFFFF 75%);
    border: 1px solid #BFDBFE;
    border-radius: 16px;
    padding: 25px 30px;
    margin-bottom: 22px;
    box-shadow: 0 3px 12px rgba(30, 64, 175, 0.06);
}

.home-brand-title {
    color: #1E40AF !important;
    font-size: 30px;
    font-weight: 800;
    margin: 0;
    line-height: 1.3;
}

.home-brand-subtitle {
    color: #64748B !important;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 700;
    margin-top: 5px;
}

.home-brand-description {
    color: #475569 !important;
    font-size: 13px;
    margin-top: 15px;
}

.home-status {
    color: #16A34A !important;
    font-size: 12px;
    font-weight: 700;
    margin-top: 9px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #DCE5F0;
    border-radius: 9px;
}

.stButton button, .stDownloadButton button {
    border-radius: 8px;
    font-weight: 650;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# 3. DATA LOADING
# ==========================================================

def load_csv(path):

    if not path or not os.path.isfile(path):
        return pd.DataFrame()

    try:
        return pd.read_csv(path, low_memory=True)

    except UnicodeDecodeError:
        try:
            return pd.read_csv(
                path,
                encoding="latin1",
                low_memory=True
            )
        except Exception:
            return pd.DataFrame()

    except Exception:
        try:
            return pd.read_csv(
                path,
                encoding="latin1",
                low_memory=True
            )
        except Exception:
            return pd.DataFrame()


def find_csv_files(directory):

    if not os.path.isdir(directory):
        return []

    return sorted(
        glob.glob(
            os.path.join(directory, "**", "*.csv"),
            recursive=True
        )
    )


def find_image_files(directories):

    extensions = ["*.png", "*.jpg", "*.jpeg", "*.webp"]
    found = set()

    for directory in directories:

        if not os.path.isdir(directory):
            continue

        for extension in extensions:

            matches = glob.glob(
                os.path.join(directory, "**", extension),
                recursive=True
            )

            found.update(matches)

    return sorted(found)


def find_file_by_keywords(files, keywords):

    for keyword in keywords:

        for path in files:

            filename = os.path.basename(path).lower()

            if keyword.lower() in filename:
                return path

    return None


def load_first_matching(files, keywords):

    path = find_file_by_keywords(files, keywords)

    if path:
        return load_csv(path), path

    return pd.DataFrame(), None


def discover_dataset(keywords, directories):

    for directory in directories:

        files = find_csv_files(directory)
        path = find_file_by_keywords(files, keywords)

        if path:
            return load_csv(path), path

    return pd.DataFrame(), None


# ==========================================================
# 4. GENERAL HELPERS
# ==========================================================

def page_header(title, description):

    st.title(title)
    st.caption(description)
    st.divider()


def section_title(title):

    st.markdown(
        '<div class="section-heading">' +
        title +
        '</div>',
        unsafe_allow_html=True
    )


def metric_card(label, value, note=""):

    st.markdown("""
        <div class="metric-card">
            <div class="metric-label">{}</div>
            <div class="metric-value">{}</div>
            <div class="metric-note">{}</div>
        </div>
    """.format(
        label,
        value,
        note
    ), unsafe_allow_html=True)


def fmt_number(value):

    try:
        return "{:,.0f}".format(float(value))
    except Exception:
        return "N/A"


def display_file_name(path):
    """Display a filename without its extension, without changing the real path."""
    return os.path.splitext(os.path.basename(path))[0]


def get_column(df, candidates):

    if df.empty:
        return None

    lower_columns = {
        str(column).lower(): column
        for column in df.columns
    }

    for candidate in candidates:

        if candidate.lower() in lower_columns:
            return lower_columns[candidate.lower()]

    for column in df.columns:

        for candidate in candidates:

            if candidate.lower() in str(column).lower():
                return column

    return None


def get_city_column(df):
    """Return a real city field, or reconstruct one from city_* one-hot columns."""
    if df.empty:
        return None

    exact_names = {"city", "city_name", "agency_name", "cityname"}
    for column in df.columns:
        if str(column).strip().lower() in exact_names:
            return column

    city_flags = [
        column for column in df.columns
        if str(column).strip().lower().startswith("city_")
    ]
    if len(city_flags) >= 2:
        values = df[city_flags].apply(pd.to_numeric, errors="coerce").fillna(0)
        max_values = values.max(axis=1)
        labels = values.idxmax(axis=1).astype(str).str.replace(
            r"^city_", "", regex=True, case=False
        )
        df["City"] = labels.where(max_values > 0, "Unknown")
        return "City"

    return None


def get_route_column(df):
    return get_column(df, ["route_id", "route_short_name", "route"])


def get_trip_column(df):
    return get_column(df, ["trip_count", "total_trips", "number_of_trips"])


def get_stop_column(df):
    return get_column(df, ["distinct_stops", "number_of_stops"])


def get_length_column(df):
    return get_column(df, ["route_length_km", "route_length"])


def city_summary(df):

    city_column = get_city_column(df)

    if not city_column:
        return pd.DataFrame()

    return (
        df.groupby(city_column)
        .size()
        .reset_index(name="Route Count")
        .sort_values("Route Count", ascending=False)
    )


def filter_by_city(df, city_column, selected_city):

    if df.empty or not city_column:
        return df

    if selected_city == "All Cities":
        return df

    return df[
        df[city_column].astype(str) == selected_city
    ]



def chart_layout(fig, title=None, height=420):

    fig.update_layout(
        title=dict(
            text=title or "",
            font=dict(size=18, color="#172B4D"),
            x=0.02,
            xanchor="left"
        ),
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=12,
            color="#344054"
        ),
        margin=dict(
            l=45,
            r=25,
            t=65,
            b=55
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="#EAECF0",
            zeroline=False,
            linecolor="#D0D5DD",
            tickfont=dict(color="#667085"),
            title_font=dict(color="#475467")
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#EAECF0",
            zeroline=False,
            linecolor="#D0D5DD",
            tickfont=dict(color="#667085"),
            title_font=dict(color="#475467")
        ),
        legend=dict(
            bgcolor="#FFFFFF",
            bordercolor="#E4E7EC",
            borderwidth=0,
            font=dict(color="#344054")
        ),
        hoverlabel=dict(
            bgcolor="#172B4D",
            font=dict(color="#FFFFFF")
        )
    )

    return fig



def show_kpis(df):

    if df.empty:
        st.info("No dataset records are available.")
        return

    city_column = get_city_column(df)
    route_column = get_route_column(df)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Route Records", fmt_number(len(df)))

    with c2:
        st.metric(
            "Unique Routes",
            fmt_number(
                df[route_column].nunique() if route_column else 0
            )
        )

    with c3:
        st.metric(
            "Cities",
            fmt_number(
                df[city_column].nunique() if city_column else 0
            )
        )

    with c4:
        st.metric("Features", fmt_number(len(df.columns)))


def show_records(df, key="records"):
    """Search route records with route_id suggestions and free-text filtering."""
    if df.empty:
        st.info("No records available.")
        return

    display_source = df.copy()
    route_column = get_route_column(display_source)
    city_column = get_city_column(display_source)

    with st.expander("View detailed records", expanded=False):
        display_df = display_source.copy()

        if route_column:
            route_values = (
                display_source[route_column]
                .dropna().astype(str).str.strip()
            )
            route_values = sorted(v for v in route_values.unique().tolist() if v)
            selected_route = st.selectbox(
                "Find a route by route_id",
                options=["All Routes"] + route_values,
                index=0,
                key=key + "_route_suggestion",
                help="Start typing a route_id to find matching route suggestions."
            )
            if selected_route != "All Routes":
                display_df = display_df[
                    display_df[route_column].astype(str).str.strip() == selected_route
                ]
        else:
            st.caption("This file does not contain a route_id field; use the text search below.")

        search_text = st.text_input(
            "Search within the displayed records",
            placeholder="Search route_id, city, cluster, prediction, or another value...",
            key=key + "_search_text"
        ).strip()

        if search_text:
            mask = display_df.astype(str).apply(
                lambda column: column.str.contains(
                    re.escape(search_text), case=False, na=False, regex=True
                )
            ).any(axis=1)
            display_df = display_df.loc[mask]

        st.caption(
            "Showing {:,} matching records out of {:,}.".format(
                len(display_df), len(display_source)
            )
        )
        st.dataframe(
            display_df.head(1000),
            use_container_width=True,
            hide_index=True
        )
        st.download_button(
            "Download filtered records",
            data=display_df.to_csv(index=False).encode("utf-8"),
            file_name="routeranker_filtered_records.csv",
            mime="text/csv",
            key=key + "_download"
        )


def show_missing(path):

    if path:
        folder = os.path.dirname(path)
        filename = display_file_name(path)
        st.warning(
            "The required file was not found: " +
            os.path.join(folder, filename)
        )
    else:
        st.warning("The required file was not found.")


# ==========================================================
# 5. DISCOVER PROJECT OUTPUTS
# ==========================================================

main_df = load_csv(MAIN_DATASET)

module4_df, module4_path = discover_dataset(
    ["final_clustering_dataset"],
    MODULE4_DIRS
)

module5_files = find_csv_files(MODULE5_DIR)
module6_files = [
    path for path in find_csv_files(MODULE6_DIR)
    if "priority_route_overlap_analysis" not in os.path.basename(path).lower()
]

kmeans_df, kmeans_path = load_first_matching(
    module5_files,
    ["kmeans_clustered_dataset"]
)

dbscan_df, dbscan_path = load_first_matching(
    module5_files,
    ["dbscan_clustered_dataset"]
)

prediction_candidates = [
    path for path in module6_files
    if any(
        word in os.path.basename(path).lower()
        for word in ["prediction", "assignment"]
    )
]

prediction_df, prediction_path = load_first_matching(
    prediction_candidates,
    [
        "route_level_model_predictions",
        "route_level_cluster_assignments",
        "existing_record_inference_demo"
    ]
)

agreement_df, agreement_path = load_first_matching(
    module6_files,
    ["prediction_agreement"]
)

# Support both Module 3 folder names used in the project workspace.
MODULE3_SEARCH_DIRS = [
    MODULE3_DIR,
    os.path.join(PROJECT_ROOT, "module3_eda")
]

module3_image_dirs = []
for module3_root in MODULE3_SEARCH_DIRS:
    module3_image_dirs.extend([
        module3_root,
        os.path.join(module3_root, "outputs"),
        os.path.join(module3_root, "figures"),
        os.path.join(module3_root, "visualizations"),
        os.path.join(module3_root, "plots")
    ])

module3_images = find_image_files(module3_image_dirs)


def find_module3_image(filename):
    """Find a named Module 3 EDA image in any project Module 3 output folder."""
    target = filename.casefold()

    for image_path in find_image_files(MODULE3_SEARCH_DIRS):
        if os.path.basename(image_path).casefold() == target:
            return image_path

    return None


# ==========================================================
# 6. HOME PAGE
# ==========================================================

def home_page():

    st.markdown("""
        <div class="home-brand-banner">
        </div>
    """, unsafe_allow_html=True)

    page_header(
        "AI-Powered Public Transit Route Optimization",
        "Explore GTFS data, route characteristics, machine-learning results, and optimization scenarios."
    )

    st.markdown("""
        <div class="info-panel">
            <b>Welcome to RouteRanker.</b><br>
            An integrated transit analytics platform for exploring
            GTFS route features, scheduled services, machine-learning
            clusters, model predictions, and optimization scenarios.
        </div>
    """, unsafe_allow_html=True)

    if main_df.empty:
        show_missing(MAIN_DATASET)
        return

    city_column = get_city_column(main_df)
    trip_column = get_trip_column(main_df)
    stop_column = get_stop_column(main_df)

    total_routes = len(main_df)

    total_cities = (
        main_df[city_column].nunique()
        if city_column else 0
    )

    total_trips = (
        pd.to_numeric(main_df[trip_column], errors="coerce").sum()
        if trip_column else 0
    )

    total_stops = (
        pd.to_numeric(main_df[stop_column], errors="coerce").sum()
        if stop_column else 0
    )

    section_title("Network Overview")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "Route Records",
            fmt_number(total_routes),
            "Across the available GTFS dataset"
        )

    with c2:
        metric_card(
            "Cities Covered",
            fmt_number(total_cities),
            "Cities represented in the dataset"
        )

    with c3:
        metric_card(
            "Scheduled Trips",
            fmt_number(total_trips),
            "Scheduled service records aggregated by route"
        )

    with c4:
        metric_card(
            "Route-Level Stop Counts",
            fmt_number(total_stops),
            "Sum of route-level distinct-stop counts"
        )

    summary = city_summary(main_df)

    if not summary.empty:

        section_title("Public Transit Network by City")

        col1, col2 = st.columns([1.5, 1])

        with col1:

            fig = px.bar(
                summary,
                x=summary.columns[0],
                y="Route Count",
                color="Route Count",
                text="Route Count",
                title="Route Records Across Cities",
                color_continuous_scale="Blues"
            )

            fig.update_traces(textposition="outside")

            st.plotly_chart(
                chart_layout(fig),
                use_container_width=True
            )

        with col2:

            fig = px.pie(
                summary,
                names=summary.columns[0],
                values="Route Count",
                hole=0.55,
                title="Share of Route Records by City"
            )

            st.plotly_chart(
                chart_layout(fig),
                use_container_width=True
            )

    section_title("Project Development Journey")

    modules = [
        (
            "Module 1",
            "GTFS Data Collection",
            "Data sourcing, collection, and understanding of transit feeds."
        ),
        (
            "Module 2",
            "GTFS Feature Engineering",
            "Route-level data preparation and feature extraction."
        ),
        (
            "Module 3",
            "Exploratory Data Analysis",
            "Statistical analysis, distributions, and visual exploration."
        ),
        (
            "Module 4",
            "Clustering Dataset Preparation",
            "Feature selection, encoding, and scaling."
        ),
        (
            "Module 5",
            "Machine Learning Development",
            "K-Means, DBSCAN, Random Forest, and XGBoost."
        ),
        (
            "Module 6",
            "Inference and Optimization",
            "Predictions, route investigation, and simulated scenarios."
        ),
        (
            "Module 7",
            "Interactive Dashboard",
            "Interactive visual analytics and result exploration."
        )
    ]

    cols = st.columns(3)

    for index, module in enumerate(modules):

        with cols[index % 3]:

            st.markdown("""
                <div class="module-card">
                    <div class="module-number">{}</div>
                    <div class="module-name">{}</div>
                    <div class="module-description">{}</div>
                </div>
            """.format(
                module[0],
                module[1],
                module[2]
            ), unsafe_allow_html=True)


# ==========================================================
# 7. DATASET OVERVIEW
# ==========================================================

def dataset_overview_page():

    page_header(
        "Dataset Overview",
        "Explore the Module 2 engineered route-level GTFS dataset."
    )

    if main_df.empty:
        show_missing(MAIN_DATASET)
        return

    df = main_df.copy()
    city_column = get_city_column(df)

    if city_column:

        cities = sorted(df[city_column].dropna().astype(str).unique().tolist())

        selected_city = st.selectbox(
            "Filter dataset by city",
            ["All Cities"] + cities,
            key="dataset_city_filter"
        )

        df = filter_by_city(df, city_column, selected_city).copy()

    show_kpis(df)

    section_title("Dataset Feature Analysis")

    numeric_df = df.select_dtypes(include=["number"])

    if not numeric_df.empty:

        chosen_feature = st.selectbox(
            "Choose a numerical feature",
            numeric_df.columns.tolist(),
            key="dataset_feature_select"
        )

        left, right = st.columns(2)

        with left:

            fig = px.histogram(
                df,
                x=chosen_feature,
                nbins=30,
                title="Distribution of " + str(chosen_feature),
                color_discrete_sequence=["#2563EB"]
            )

            st.plotly_chart(
                chart_layout(fig),
                use_container_width=True
            )

        with right:

            fig = px.box(
                df,
                y=chosen_feature,
                title="Spread and Outliers: " + str(chosen_feature),
                color_discrete_sequence=["#0F766E"]
            )

            st.plotly_chart(
                chart_layout(fig),
                use_container_width=True
            )

    section_title("Feature Completeness")

    missing_df = pd.DataFrame({
        "Feature": df.columns,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (df.isnull().mean().values * 100).round(2)
    }).sort_values("Missing Percentage", ascending=False)

    if (missing_df["Missing Values"] > 0).any():

        fig = px.bar(
            missing_df[missing_df["Missing Values"] > 0].head(20),
            x="Missing Percentage",
            y="Feature",
            orientation="h",
            title="Features with Missing Values",
            color="Missing Percentage",
            color_continuous_scale="Blues"
        )

        st.plotly_chart(
            chart_layout(fig, 450),
            use_container_width=True
        )

    else:

        st.success("The selected Module 2 dataset has no missing values.")

    section_title("Module 2 Dataset Records")
    show_records(df, "dataset_overview_records")



# ==========================================================
# 8. EXPLORATORY DATA ANALYSIS
# ==========================================================


def eda_page():

    page_header(
        "Exploratory Data Analysis",
        "Explore public transit route distributions, scheduled trips, "
        "stops, route characteristics, and feature relationships."
    )

    if main_df.empty:
        show_missing(MAIN_DATASET)
        return

    all_cities_df = main_df.copy()
    df = all_cities_df.copy()

    city_column = get_city_column(df)
    route_column = get_route_column(df)
    trip_column = get_trip_column(df)
    stop_column = get_stop_column(df)
    length_column = get_length_column(df)

    # ------------------------------------------------------
    # CITY SELECTION
    # ------------------------------------------------------

    selected_city = "All Cities"

    if city_column:

        cities = sorted(
            df[city_column].dropna().astype(str).unique().tolist()
        )

        selected_city = st.selectbox(
            "Select City",
            ["All Cities"] + cities,
            key="eda_city_filter"
        )

        if selected_city != "All Cities":
            df = filter_by_city(
                df,
                city_column,
                selected_city
            ).copy()

    # Existing dataset overview metrics
    show_kpis(df)

    # ------------------------------------------------------
    # OVERALL NETWORK ANALYSIS
    # ------------------------------------------------------

    if selected_city == "All Cities":

        section_title("Overall Network Analysis")

        if city_column and route_column:

            route_summary = (
                all_cities_df
                .dropna(subset=[city_column, route_column])
                .groupby(city_column)[route_column]
                .nunique()
                .reset_index(name="Total Routes")
                .sort_values("Total Routes", ascending=False)
            )

            if not route_summary.empty:

                fig = px.bar(
                    route_summary,
                    x=city_column,
                    y="Total Routes",
                    title="Total Routes Across Cities",
                    text="Total Routes",
                    color="Total Routes",
                    color_continuous_scale="Blues"
                )

                fig.update_traces(
                    textposition="outside",
                    cliponaxis=False
                )

                st.plotly_chart(
                    chart_layout(fig, 420),
                    use_container_width=True
                )

        if city_column and stop_column:

            stops_data = all_cities_df.copy()

            stops_data[stop_column] = pd.to_numeric(
                stops_data[stop_column],
                errors="coerce"
            )

            stops_summary = (
                stops_data
                .dropna(subset=[city_column, stop_column])
                .groupby(city_column)[stop_column]
                .sum()
                .reset_index(name="Total Route-Level Stops")
                .sort_values(
                    "Total Route-Level Stops",
                    ascending=False
                )
            )

            if not stops_summary.empty:

                fig = px.bar(
                    stops_summary,
                    x=city_column,
                    y="Total Route-Level Stops",
                    title="Total Route-Level Stops Across Cities",
                    text="Total Route-Level Stops",
                    color="Total Route-Level Stops",
                    color_continuous_scale="Teal"
                )

                fig.update_traces(
                    textposition="outside",
                    cliponaxis=False
                )

                st.plotly_chart(
                    chart_layout(fig, 420),
                    use_container_width=True
                )
    
    
    
    # ======================================================
    # TOP 10 ROUTES BY SCHEDULED TRIPS
    # CITY-WISE INTERACTIVE HORIZONTAL BAR GRAPH
    # ======================================================

    section_title("Top 10 Routes by Scheduled Trips")

    st.caption(
        "Explore and compare the ten busiest scheduled routes "
        "for each city."
    )

    if city_column and route_column and trip_column:

        # --------------------------------------------------
        # CITY SELECTION
        # --------------------------------------------------

        preferred_cities = [
            "Bengaluru",
            "Chennai",
            "Delhi",
            "Hyderabad",
            "Kochi",
            "Mumbai",
            "Pune"
        ]

        city_lookup = {
            str(city).strip().casefold(): str(city).strip()
            for city in all_cities_df[city_column].dropna().unique()
        }

        available_cities = [
            city_lookup[city.casefold()]
            for city in preferred_cities
            if city.casefold() in city_lookup
        ]

        if available_cities:

            selected_eda_city = st.selectbox(
                "Select City",
                available_cities,
                key="eda_top10_city"
            )

            # --------------------------------------------------
            # FILTER SELECTED CITY
            # --------------------------------------------------

            top_routes_df = all_cities_df[
                all_cities_df[city_column]
                .astype(str)
                .str.strip()
                .str.casefold()
                == selected_eda_city.casefold()
            ].copy()

            top_routes_df[trip_column] = pd.to_numeric(
                top_routes_df[trip_column],
                errors="coerce"
            )

            top_routes_df[route_column] = (
                top_routes_df[route_column]
                .astype(str)
                .str.strip()
            )

            top_routes_df = top_routes_df.dropna(
                subset=[trip_column]
            )

            top_routes_df = top_routes_df[
                (top_routes_df[route_column] != "")
                & (
                    top_routes_df[route_column]
                    .str.casefold() != "nan"
                )
            ]

            # --------------------------------------------------
            # ROUTE-LEVEL AGGREGATION
            # --------------------------------------------------

            top_routes = (
                top_routes_df
                .groupby(route_column, as_index=False)[trip_column]
                .max()
                .rename(columns={
                    route_column: "Route",
                    trip_column: "Scheduled Trips"
                })
                .sort_values(
                    "Scheduled Trips",
                    ascending=False
                )
                .head(10)
            )

            top_routes["Route"] = (
                top_routes["Route"].astype(str)
            )

            # --------------------------------------------------
            # INTERACTIVE HORIZONTAL BAR GRAPH
            # --------------------------------------------------

            if not top_routes.empty:

                fig = px.bar(
                    top_routes,
                    x="Scheduled Trips",
                    y="Route",
                    orientation="h",
                    color="Scheduled Trips",
                    color_continuous_scale="Blues",
                    text="Scheduled Trips",
                    title=(
                        "Top 10 Routes by Scheduled Trips - "
                        + selected_eda_city
                    ),
                    hover_data={
                        "Route": True,
                        "Scheduled Trips": ":,.0f"
                    }
                )

                fig.update_traces(
                    texttemplate="%{x:,.0f}",
                    textposition="outside",
                    cliponaxis=False,
                    textfont=dict(
                        family="Arial",
                        size=12,
                        color="#1F2937"
                    ),
                    marker=dict(
                        line=dict(
                            color="#1E40AF",
                            width=0.5
                        )
                    ),
                    hovertemplate=(
                        "<b>Route ID:</b> %{y}<br>"
                        "<b>Scheduled Trips:</b> %{x:,.0f}"
                        "<extra></extra>"
                    )
                )

                # --------------------------------------------------
                # CHART APPEARANCE
                # --------------------------------------------------

                fig.update_layout(
                    height=540,
                    showlegend=False,
                    coloraxis_showscale=False,

                    plot_bgcolor="#FFFFFF",
                    paper_bgcolor="#FFFFFF",

                    font=dict(
                        family="Arial",
                        size=13,
                        color="#1F2937"
                    ),

                    title=dict(
                        font=dict(
                            size=19,
                            color="#111827"
                        ),
                        x=0.5,
                        xanchor="center"
                    ),

                    xaxis=dict(
                        title=dict(
                            text="Number of scheduled trips",
                            font=dict(
                                size=14,
                                color="#111827"
                            )
                        ),
                        tickfont=dict(
                            size=12,
                            color="#374151"
                        ),
                        showgrid=True,
                        gridcolor="#E5E7EB",
                        zeroline=False,
                        rangemode="tozero"
                    ),

                    yaxis=dict(
                        title=dict(
                            text="Route ID",
                            font=dict(
                                size=14,
                                color="#111827"
                            )
                        ),
                        tickfont=dict(
                            size=12,
                            color="#111827"
                        ),
                        categoryorder="array",
                        categoryarray=(
                            top_routes["Route"].tolist()[::-1]
                        ),
                        showgrid=False,
                        automargin=True
                    ),

                    margin=dict(
                        l=90,
                        r=55,
                        t=75,
                        b=65
                    ),

                    hoverlabel=dict(
                        bgcolor="#1E3A8A",
                        font=dict(
                            color="#FFFFFF",
                            size=13
                        )
                    )
                )

                # --------------------------------------------------
                # DISPLAY INTERACTIVE GRAPH
                # --------------------------------------------------

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={
                        "displayModeBar": True,
                        "responsive": True,
                        "scrollZoom": True
                    }
                )

            else:

                st.info(
                    "No scheduled route data is available for "
                    + selected_eda_city
                )

        else:

            st.warning(
                "No supported city records were found."
            )

    else:

        st.warning(
            "Required city, route, or scheduled-trip columns "
            "were not found in the dataset."
        )

    # ------------------------------------------------------
    # SCHEDULED TRIPS ANALYSIS
    # ------------------------------------------------------

    if trip_column:

        section_title("Scheduled Trips Analysis")

        trips = pd.to_numeric(
            df[trip_column],
            errors="coerce"
        ).dropna()

        if not trips.empty:

            col1, col2 = st.columns(2)

            with col1:

                fig = px.histogram(
                    pd.DataFrame({
                        "Scheduled Trips": trips
                    }),
                    x="Scheduled Trips",
                    nbins=35,
                    title="Distribution of Scheduled Trips",
                    color_discrete_sequence=["#2563EB"]
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )

            with col2:

                fig = px.box(
                    pd.DataFrame({
                        "Scheduled Trips": trips
                    }),
                    y="Scheduled Trips",
                    title="Scheduled Trips - Spread and Outliers",
                    color_discrete_sequence=["#0F766E"]
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )

            st.dataframe(
                trips.describe().to_frame(
                    "Scheduled Trips"
                ).round(2),
                use_container_width=True
            )

    # ------------------------------------------------------
    # ROUTE STOP ANALYSIS
    # ------------------------------------------------------

    if stop_column:

        section_title("Route Stop Analysis")

        stops = pd.to_numeric(
            df[stop_column],
            errors="coerce"
        ).dropna()

        if not stops.empty:

            col1, col2 = st.columns(2)

            with col1:

                fig = px.histogram(
                    pd.DataFrame({
                        "Distinct Stops": stops
                    }),
                    x="Distinct Stops",
                    nbins=30,
                    title="Distribution of Distinct Stops per Route",
                    color_discrete_sequence=["#0891B2"]
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )

            with col2:

                fig = px.box(
                    pd.DataFrame({
                        "Distinct Stops": stops
                    }),
                    y="Distinct Stops",
                    title="Distinct Stops - Outlier Analysis"
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )

    # ------------------------------------------------------
    # ROUTE LENGTH ANALYSIS
    # ------------------------------------------------------

    if length_column:

        section_title("Route Length Analysis")

        lengths = pd.to_numeric(
            df[length_column],
            errors="coerce"
        ).dropna()

        if not lengths.empty:

            col1, col2 = st.columns(2)

            with col1:

                fig = px.histogram(
                    pd.DataFrame({
                        "Route Length (km)": lengths
                    }),
                    x="Route Length (km)",
                    nbins=30,
                    title="Distribution of Route Length",
                    color_discrete_sequence=["#7C3AED"]
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )

            with col2:

                fig = px.box(
                    pd.DataFrame({
                        "Route Length (km)": lengths
                    }),
                    y="Route Length (km)",
                    title="Route Length - Outlier Analysis"
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )

    # ------------------------------------------------------
    # SCHEDULED TRIPS VS STOPS
    # ------------------------------------------------------

    
    # ------------------------------------------------------
    # RELATIONSHIP BETWEEN SCHEDULED TRIPS AND STOPS
    # ------------------------------------------------------

    if trip_column and stop_column:

        section_title(
            "Relationship Between Scheduled Trips and Stops"
        )

        relation = df[
            [trip_column, stop_column]
        ].copy()

        relation[trip_column] = pd.to_numeric(
            relation[trip_column],
            errors="coerce"
        )

        relation[stop_column] = pd.to_numeric(
            relation[stop_column],
            errors="coerce"
        )

        relation = relation.dropna(
            subset=[trip_column, stop_column]
        )

        if not relation.empty:

            fig = px.scatter(
                relation,
                x=stop_column,
                y=trip_column,
                title="Scheduled Trips vs Distinct Stops",
                labels={
                    stop_column: "Distinct Stops per Route",
                    trip_column: "Scheduled Trips per Route"
                },
                opacity=0.65,
                color_discrete_sequence=["#2563EB"],
                render_mode="svg"
            )

            fig.update_traces(
                marker=dict(size=8)
            )

            fig.update_layout(
                hovermode="closest"
            )

            st.plotly_chart(
                chart_layout(fig, height=470),
                use_container_width=True,
                config={
                    "displayModeBar": False,
                    "responsive": True
                }
            )

            st.caption(
                "Each point represents one route. The chart compares "
                "scheduled trips with distinct stops. Scheduled trips "
                "represent planned services, not passenger ridership."
            )

        else:

            st.info(
                "No valid scheduled-trip and distinct-stop records "
                "are available for this selection."
            )

    # ------------------------------------------------------
    # DATA QUALITY - MISSING VALUES
    # ------------------------------------------------------

    section_title("Data Quality - Missing Values")

    missing_df = pd.DataFrame({
        "Feature": df.columns,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2)
    })

    missing_df = missing_df[
        missing_df["Missing Values"] > 0
    ].sort_values(
        "Missing Percentage",
        ascending=False
    )

    if missing_df.empty:

        st.success(
            "No missing values were found in the selected dataset."
        )

    else:

        fig = px.bar(
            missing_df.head(20),
            x="Missing Percentage",
            y="Feature",
            orientation="h",
            color="Missing Percentage",
            title="Features with Highest Missing Percentage",
            color_continuous_scale="Reds"
        )

        fig.update_layout(
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            chart_layout(fig, 500),
            use_container_width=True
        )

        st.dataframe(
            missing_df,
            use_container_width=True,
            hide_index=True
        )

    # ------------------------------------------------------
    # NUMERICAL FEATURE CORRELATION
    # ------------------------------------------------------

    section_title("Numerical Feature Correlation")

    numeric_df = df.select_dtypes(
        include=["number"]
    )

    if numeric_df.shape[1] >= 2:

        corr = numeric_df.corr()

        if corr.shape[0] > 18:

            selected_features = (
                corr.abs()
                .sum()
                .sort_values(ascending=False)
                .head(18)
                .index
            )

            corr = corr.loc[
                selected_features,
                selected_features
            ]

        fig = go.Figure(
            data=go.Heatmap(
                z=corr.values,
                x=corr.columns.astype(str),
                y=corr.index.astype(str),
                colorscale="RdBu",
                zmin=-1,
                zmax=1,
                colorbar=dict(
                    title="Correlation"
                )
            )
        )

        fig.update_layout(
            title="Correlation Matrix of Numerical Features",
            height=600,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(
                color="#6B7280",
                size=12
            ),
            margin=dict(
                l=100,
                r=40,
                t=60,
                b=100
            )
        )

        fig.update_xaxes(
            tickfont=dict(
                color="#6B7280",
                size=11
            ),
            automargin=True
        )

        fig.update_yaxes(
            tickfont=dict(
                color="#6B7280",
                size=11
            ),
            automargin=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ------------------------------------------------------
    # DATASET RECORDS
    # ------------------------------------------------------

    section_title("EDA Dataset Records")

    show_records(
        df,
        "eda_records"
    )

# ==========================================================
# 9. ROUTE ANALYSIS
# ==========================================================


def route_analysis_page():

    page_header(
        "Route Analysis",
        "Analyze route characteristics, scheduled service frequency, "
        "route stops, route length, and headway patterns."
    )

    if main_df.empty:
        show_missing(MAIN_DATASET)
        return

    df = main_df.copy()

    city_column = get_city_column(df)

    # ------------------------------------------------------
    # CITY FILTER
    # ------------------------------------------------------

    if city_column:

        cities = sorted(
            df[city_column].dropna().astype(str).unique().tolist()
        )

        selected_city = st.selectbox(
            "Select City",
            ["All Cities"] + cities,
            key="route_city"
        )

        df = filter_by_city(
            df,
            city_column,
            selected_city
        ).copy()

    if df.empty:

        st.warning(
            "No route records are available for this selection."
        )

        return

    show_kpis(df)

    trip_column = get_trip_column(df)
    stop_column = get_stop_column(df)
    length_column = get_length_column(df)

    headway_column = get_column(
        df,
        [
            "average_headway",
            "avg_headway",
            "headway_minutes",
            "mean_headway"
        ]
    )

    route_column = get_route_column(df)

    # ------------------------------------------------------
    # SCHEDULED TRIPS AND ROUTE STOPS
    # ------------------------------------------------------

    if trip_column and stop_column:

        section_title("Scheduled Trips and Route Stops")

        plot_df = df.copy()

        plot_df[trip_column] = pd.to_numeric(
            plot_df[trip_column],
            errors="coerce"
        )

        plot_df[stop_column] = pd.to_numeric(
            plot_df[stop_column],
            errors="coerce"
        )

        if length_column:
            plot_df[length_column] = pd.to_numeric(
                plot_df[length_column],
                errors="coerce"
            )

        plot_df = plot_df.dropna(
            subset=[trip_column, stop_column]
        )

        if not plot_df.empty:

            hover_columns = [
                column for column in [
                    route_column,
                    city_column,
                    length_column
                ]
                if column
                and column in plot_df.columns
                and column not in [trip_column, stop_column]
            ]

            # Avoid coloring every point by city when only one city is selected.
            color_column = (
                city_column
                if city_column and selected_city == "All Cities"
                else None
            )

            fig = px.scatter(
                plot_df,
                x=stop_column,
                y=trip_column,
                color=color_column,
                hover_data=hover_columns,
                title="Relationship Between Route Stops and Scheduled Trips",
                labels={
                    stop_column: "Distinct Stops per Route",
                    trip_column: "Scheduled Trips per Route"
                },
                opacity=0.7,
                render_mode="svg"
            )

            fig.update_traces(
                marker=dict(size=8)
            )

            fig.update_layout(
                hovermode="closest"
            )

            st.plotly_chart(
                chart_layout(fig, height=520),
                use_container_width=True
            )

            st.caption(
                "Each point represents one route. Hover over a point "
                "to inspect its route ID, city, scheduled trips, "
                "and available route characteristics. Scheduled trips "
                "represent planned services, not passenger ridership."
            )

        else:

            st.info(
                "No valid scheduled-trip and route-stop values "
                "are available for this selection."
            )

    else:

        st.warning(
            "The dataset does not contain both scheduled-trip "
            "and distinct-stop columns."
        )

    # ------------------------------------------------------
    # ROUTE LENGTH DISTRIBUTION
    # ------------------------------------------------------

    if length_column:

        section_title("Route Length Distribution")

        length_df = df.copy()

        length_df[length_column] = pd.to_numeric(
            length_df[length_column],
            errors="coerce"
        )

        length_df = length_df.dropna(
            subset=[length_column]
        )

        if not length_df.empty:

            fig = px.histogram(
                length_df,
                x=length_column,
                nbins=30,
                title="Distribution of Route Length",
                color_discrete_sequence=["#7C3AED"]
            )

            st.plotly_chart(
                chart_layout(fig, height=430),
                use_container_width=True
            )

        else:

            st.info(
                "No valid route-length values are available."
            )

    # ------------------------------------------------------
    # HEADWAY CHARACTERISTICS
    # ------------------------------------------------------

    if headway_column:

        section_title("Headway Characteristics")

        headway_values = pd.to_numeric(
            df[headway_column],
            errors="coerce"
        ).dropna()

        if not headway_values.empty:

            c1, c2, c3 = st.columns(3)

            with c1:
                st.metric(
                    "Average Headway",
                    fmt_number(headway_values.mean())
                )

            with c2:
                st.metric(
                    "Median Headway",
                    fmt_number(headway_values.median())
                )

            with c3:
                st.metric(
                    "Maximum Headway",
                    fmt_number(headway_values.max())
                )

            headway_plot_df = pd.DataFrame({
                "Headway (minutes)": headway_values
            })

            fig = px.histogram(
                headway_plot_df,
                x="Headway (minutes)",
                nbins=30,
                title="Distribution of Headway Values",
                color_discrete_sequence=["#0891B2"]
            )

            st.plotly_chart(
                chart_layout(fig, height=430),
                use_container_width=True
            )

        else:

            st.info(
                "No valid headway values are available for this selection."
            )

    else:

        st.info(
            "A headway feature was not found in the selected dataset."
        )

    # ------------------------------------------------------
    # ROUTE RECORDS
    # ------------------------------------------------------

    section_title("Route Records")

    show_records(
        df,
        "route_analysis"
    )



# ==========================================================
# 10. CLUSTERING RESULTS
# ==========================================================

def clustering_page():

    page_header(
        "Clustering Results",
        "Explore K-Means and DBSCAN clustering outputs."
    )

    if hasattr(st, "segmented_control"):

        algorithm = st.segmented_control(
            "Choose clustering algorithm",
            ["K-Means", "DBSCAN"],
            default="K-Means",
            key="clustering_algorithm"
        )

    else:

        algorithm = st.selectbox(
            "Choose clustering algorithm",
            ["K-Means", "DBSCAN"],
            key="clustering_algorithm_fallback"
        )

    if algorithm == "K-Means":

        df = kmeans_df
        source_path = kmeans_path

    else:

        df = dbscan_df
        source_path = dbscan_path

    if df.empty:

        st.warning(
            algorithm + " clustered dataset was not found."
        )

        return

    # Dataset filename caption intentionally removed.

    cluster_column = get_column(
        df,
        [
            "cluster",
            "kmeans_cluster",
            "dbscan_cluster",
            "cluster_label"
        ]
    )

    if not cluster_column:

        st.warning(
            "Could not identify the cluster label column."
        )

        show_records(df, "cluster_records")
        return

    cluster_values = df[cluster_column].astype(str)

    summary = (
        cluster_values.value_counts()
        .rename_axis("Cluster")
        .reset_index(name="Route Count")
    )

    noise_count = cluster_values.isin(
        ["-1", "Noise", "noise"]
    ).sum()

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Route Records",
            fmt_number(len(df))
        )

    with c2:
        st.metric(
            "Clusters / Labels",
            fmt_number(df[cluster_column].nunique())
        )

    with c3:
        st.metric(
            "Noise Records",
            fmt_number(noise_count)
        )

    section_title("Cluster Distribution")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            summary,
            x="Cluster",
            y="Route Count",
            color="Cluster",
            text="Route Count",
            title=algorithm + " Cluster Sizes"
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    with col2:

        fig = px.pie(
            summary,
            names="Cluster",
            values="Route Count",
            hole=0.45,
            title="Proportion of Routes by Cluster"
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    city_column = get_city_column(df)

    if city_column:

        section_title("Cluster Distribution Across Cities")

        city_cluster = (
            df.groupby([city_column, cluster_column])
            .size()
            .reset_index(name="Route Count")
        )

        fig = px.bar(
            city_cluster,
            x=city_column,
            y="Route Count",
            color=cluster_column,
            barmode="stack",
            title="City-Wise Cluster Distribution"
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    section_title("Cluster Summary")

    st.dataframe(
        summary,
        use_container_width=True
    )

    show_records(df, "clustered_dataset")


# ==========================================================
# 11. MODEL PREDICTIONS AND MODULE 6 OUTPUT EXPLORER
# ==========================================================

def show_model_predictions():

    page_header(
        "Model Predictions and Investigation Outputs",
        "Explore actual prediction, route investigation, overlap, "
        "frequency, and optimization output files."
    )

    predictions_dir = os.path.join(
        MODULE6_DIR,
        "outputs",
        "predictions"
    )

    # Discover all Module 6 output CSV files.
    all_output_files = find_csv_files(MODULE6_DIR)

    if not all_output_files:

        st.warning(
            "No Module 6 output CSV files were found."
        )

        return

    # Exclude only the large overlap-analysis file that was previously
    # intentionally excluded from the general optimization explorer.
    # The Model Predictions page can now include broader investigation files.

    usable_files = all_output_files

    def classify_prediction_output(path):

        name = os.path.basename(path).lower()

        if "overlap" in name:
            return "Route Overlap Investigation"

        if "investigation" in name:
            return "Route Investigation"

        if "prediction_agreement" in name:
            return "Prediction Agreement"

        if "prediction" in name or "assignment" in name:
            return "Model Predictions"

        if "frequency" in name or "headway" in name:
            return "Frequency Analysis"

        if "merge" in name:
            return "Route Merging"

        if "split" in name:
            return "Route Splitting"

        if "simulated" in name or "simulation" in name or "scenario" in name:
            return "Simulation"

        if "cluster" in name or "profile" in name:
            return "Cluster Analysis"

        return "Others"

    categorized = {}

    for path in usable_files:

        category_name = classify_prediction_output(path)

        categorized.setdefault(
            category_name,
            []
        ).append(path)

    # Output counts

    section_title("Available Prediction Results")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Output Files",
        fmt_number(len(usable_files))
    )

    c2.metric(
        "Prediction Files",
        fmt_number(
            len(categorized.get("Model Predictions", []))
        )
    )

    c3.metric(
        "Investigation Files",
        fmt_number(
            len(categorized.get("Route Investigation", [])) +
            len(categorized.get("Route Overlap Investigation", []))
        )
    )

    c4.metric(
        "Optimization Files",
        fmt_number(
            len(categorized.get("Route Merging", [])) +
            len(categorized.get("Route Splitting", [])) +
            len(categorized.get("Frequency Analysis", [])) +
            len(categorized.get("Simulation", []))
        )
    )

    # Select category

    section_title("Explore Output Files")

    category_options = [
        "All Categories"
    ] + sorted(categorized.keys())

    selected_category = st.selectbox(
        "Select output category",
        category_options,
        key="model_output_category"
    )

    if selected_category == "All Categories":

        available_files = usable_files

    else:

        available_files = categorized.get(
            selected_category,
            []
        )

    if not available_files:

        st.info(
            "No output files are available in this category."
        )

        return

    # File selector: show filename without .csv.
    selected_path = st.selectbox(
        "Select an output file",
        available_files,
        format_func=display_file_name,
        key="model_output_file"
    )

    selected_df = load_csv(selected_path)

    if selected_df.empty:

        st.warning(
            "The selected output file is empty or could not be read."
        )

        return

    # Show filename without .csv.
    st.caption(
        "Selected output: " + display_file_name(selected_path)
    )

    # Data overview

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "Records",
        fmt_number(len(selected_df))
    )

    m2.metric(
        "Features",
        fmt_number(len(selected_df.columns))
    )

    m3.metric(
        "Missing Values",
        fmt_number(selected_df.isnull().sum().sum())
    )

    # City filter

    city_column = get_city_column(selected_df)

    if city_column:

        city_values = sorted(
            selected_df[city_column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_city = st.selectbox(
            "Filter output by city",
            ["All Cities"] + city_values,
            key="model_output_city_filter"
        )

        display_df = filter_by_city(
            selected_df,
            city_column,
            selected_city
        ).copy()

    else:

        display_df = selected_df.copy()

        st.caption(
            "This output does not contain a city field."
        )

    # Route selector

    route_column = get_route_column(display_df)

    if route_column:

        route_options = sorted(
            display_df[route_column]
            .dropna()
            .astype(str)
            .str.strip()
            .unique()
            .tolist()
        )

        selected_route = st.selectbox(
            "Search route ID",
            ["All Routes"] + route_options,
            key="model_output_route_filter"
        )

        if selected_route != "All Routes":

            display_df = display_df[
                display_df[route_column]
                .astype(str)
                .str.strip() == selected_route
            ].copy()

    # Search

    search_text = st.text_input(
        "Search within the selected output",
        placeholder="Search route ID, city, status, recommendation, or cluster...",
        key="model_output_search"
    ).strip()

    if search_text:

        mask = display_df.astype(str).apply(
            lambda column: column.str.contains(
                re.escape(search_text),
                case=False,
                na=False,
                regex=True
            )
        ).any(axis=1)

        display_df = display_df.loc[mask]

    # Table

    section_title("Selected Output Records")

    st.caption(
        "Showing {:,} matching records out of {:,}.".format(
            len(display_df),
            len(selected_df)
        )
    )

    st.dataframe(
        display_df.head(2000),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download selected output",
        data=display_df.to_csv(index=False).encode("utf-8"),
        file_name=os.path.basename(selected_path),
        mime="text/csv",
        key="model_output_download"
    )

    # Numeric analysis

    numeric_columns = display_df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = [
        column
        for column in display_df.columns
        if column not in numeric_columns
        and display_df[column].nunique(dropna=True) <= 30
    ]

    if numeric_columns:

        section_title("Output Data Analysis")

        selected_metric = st.selectbox(
            "Select numerical feature",
            numeric_columns,
            key="model_output_numeric_feature"
        )

        if categorical_columns:

            selected_group = st.selectbox(
                "Group numerical values by",
                categorical_columns,
                key="model_output_group_feature"
            )

            grouped = (
                display_df.groupby(
                    selected_group,
                    dropna=False
                )[selected_metric]
                .sum()
                .reset_index()
                .sort_values(
                    selected_metric,
                    ascending=False
                )
                .head(30)
            )

            fig = px.bar(
                grouped,
                x=selected_group,
                y=selected_metric,
                color=selected_metric,
                text=selected_metric,
                title=str(selected_metric) +
                " by " + str(selected_group),
                color_continuous_scale="Blues"
            )

            fig.update_traces(
                texttemplate="%{text:,.2f}",
                textposition="outside",
                cliponaxis=False
            )

            fig.update_layout(
                xaxis_tickangle=-30
            )

            st.plotly_chart(
                chart_layout(fig, 470),
                use_container_width=True
            )

        else:

            fig = px.histogram(
                display_df,
                x=selected_metric,
                nbins=25,
                title="Distribution of " + str(selected_metric)
            )

            st.plotly_chart(
                chart_layout(fig, 430),
                use_container_width=True
            )

    


# ==========================================================
# 12. ROUTE OPTIMIZATION
# ==========================================================

def optimization_page():

    page_header(
        "Route Optimization",
        "Explore Module 6 route splitting, merging, frequency recommendations, and simulated network outputs."
    )

    usable_files = [
        path for path in module6_files
        if "priority_route_overlap_analysis" not in os.path.basename(path).lower()
    ]

    if not usable_files:

        st.warning(
            "No readable Module 6 output CSV files were found."
        )

        return

    def classify_file(path):

        name = os.path.basename(path).lower()

        if "merge" in name or "overlap" in name:
            return "Merge"

        if "split" in name:
            return "Split"

        if "frequency" in name or "headway" in name:
            return "Frequency"

        if (
            "simulated" in name
            or "simulation" in name
            or "scenario" in name
            or "current_vs" in name
        ):
            return "Simulation"

        if "prediction" in name or "assignment" in name:
            return "Prediction"

        if "investigation" in name:
            return "Investigation"

        return "Other"

    categorized = {}

    for path in usable_files:

        categorized.setdefault(
            classify_file(path),
            []
        ).append(path)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Merge Outputs",
        fmt_number(len(categorized.get("Merge", [])))
    )

    c2.metric(
        "Split Outputs",
        fmt_number(len(categorized.get("Split", [])))
    )

    c3.metric(
        "Frequency Outputs",
        fmt_number(len(categorized.get("Frequency", [])))
    )

    c4.metric(
        "Simulation Outputs",
        fmt_number(len(categorized.get("Simulation", [])))
    )

    section_title("Select Optimization Output")

    category = st.selectbox(
        "Output category",
        ["All Categories"] + sorted(categorized.keys()),
        key="optimization_category_select"
    )

    available_files = (
        usable_files
        if category == "All Categories"
        else categorized.get(category, [])
    )

    selected_path = st.selectbox(
        "Choose output file",
        available_files,
        format_func=display_file_name,
        key="optimization_file_select"
    )

    df = load_csv(selected_path)

    if df.empty:

        st.warning(
            "The selected output file is empty or could not be read."
        )

        return

    st.caption(
        "Selected output: " + display_file_name(selected_path)
    )

    city_column = get_city_column(df)

    if city_column:

        cities = sorted(
            df[city_column].dropna().astype(str).unique().tolist()
        )

        selected_city = st.selectbox(
            "Filter by city",
            ["All Cities"] + cities,
            key="optimization_city_filter"
        )

        display_df = filter_by_city(
            df,
            city_column,
            selected_city
        ).copy()

    else:

        display_df = df.copy()

        st.info(
            "This output file does not contain a city field, "
            "so a city filter is not applicable to this file."
        )

    if display_df.empty:

        st.warning(
            "No rows match the selected city."
        )

        return

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "Records",
        fmt_number(len(display_df))
    )

    m2.metric(
        "Features",
        fmt_number(len(display_df.columns))
    )

    m3.metric(
        "Missing Values",
        fmt_number(display_df.isnull().sum().sum())
    )

    section_title("Find a Route in This Output")

    route_column = get_route_column(display_df)

    if route_column:

        route_options = sorted(
            display_df[route_column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        chosen_route = st.selectbox(
            "Search route ID",
            ["All Routes"] + route_options,
            key="optimization_route_suggestion"
        )

        if chosen_route != "All Routes":

            display_df = display_df[
                display_df[route_column].astype(str) == chosen_route
            ].copy()

    else:

        st.caption(
            "No route ID column is present in this selected output."
        )

    free_search = st.text_input(
        "Search output values",
        placeholder="Search route ID, recommendation, status, or value...",
        key="optimization_free_search"
    ).strip()

    if free_search:

        mask = display_df.astype(str).apply(
            lambda col: col.str.contains(
                re.escape(free_search),
                case=False,
                na=False,
                regex=True
            )
        ).any(axis=1)

        display_df = display_df.loc[mask]

    section_title("Optimization Visual Analysis")

    numeric_cols = display_df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_cols = [
        col
        for col in display_df.columns
        if col not in numeric_cols
        and display_df[col].nunique(dropna=True) <= 30
    ]

    scenario_col = next(
        (
            c for c in categorical_cols
            if any(
                k in c.lower()
                for k in [
                    "scenario",
                    "network",
                    "status",
                    "recommendation",
                    "category",
                    "action",
                    "city"
                ]
            )
        ),
        None
    )

    if len(numeric_cols) >= 2 and scenario_col:

        chosen_metrics = st.multiselect(
            "Choose metrics to compare",
            numeric_cols,
            default=numeric_cols[:min(4, len(numeric_cols))],
            key="optimization_comparison_metrics"
        )

        if chosen_metrics:

            plot_df = (
                display_df.groupby(
                    scenario_col,
                    dropna=False
                )[chosen_metrics]
                .sum()
                .reset_index()
            )

            long_df = plot_df.melt(
                id_vars=scenario_col,
                var_name="Metric",
                value_name="Value"
            )

            fig = px.bar(
                long_df,
                x=scenario_col,
                y="Value",
                color="Metric",
                barmode="group",
                title="Optimization Metrics by " + str(scenario_col)
            )

            st.plotly_chart(
                chart_layout(fig, 480),
                use_container_width=True
            )

    elif numeric_cols and categorical_cols:

        selected_metric = st.selectbox(
            "Numerical measure",
            numeric_cols,
            key="optimization_numeric_measure"
        )

        selected_group = st.selectbox(
            "Group results by",
            categorical_cols,
            key="optimization_group_field"
        )

        grouped = (
            display_df.groupby(
                selected_group,
                dropna=False
            )[selected_metric]
            .sum()
            .reset_index()
        )

        grouped = grouped.sort_values(
            selected_metric,
            ascending=False
        ).head(30)

        fig = px.bar(
            grouped,
            x=selected_group,
            y=selected_metric,
            color=selected_metric,
            text=selected_metric,
            title=str(selected_metric) +
            " by " + str(selected_group),
            color_continuous_scale="Blues"
        )

        fig.update_layout(
            xaxis_tickangle=-30
        )

        st.plotly_chart(
            chart_layout(fig, 470),
            use_container_width=True
        )

    elif categorical_cols:

        selected_group = st.selectbox(
            "Count records by",
            categorical_cols,
            key="optimization_category_count_field"
        )

        counts = (
            display_df[selected_group]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .head(30)
            .reset_index()
        )

        counts.columns = [
            selected_group,
            "Records"
        ]

        fig = px.bar(
            counts,
            x=selected_group,
            y="Records",
            color="Records",
            text="Records",
            title="Record Count by " + str(selected_group)
        )

        fig.update_layout(
            xaxis_tickangle=-30
        )

        st.plotly_chart(
            chart_layout(fig, 450),
            use_container_width=True
        )

    elif numeric_cols:

        selected_metric = st.selectbox(
            "Numerical measure",
            numeric_cols,
            key="optimization_numeric_only"
        )

        fig = px.histogram(
            display_df,
            x=selected_metric,
            nbins=25,
            title="Distribution of " + str(selected_metric)
        )

        st.plotly_chart(
            chart_layout(fig, 430),
            use_container_width=True
        )

    else:

        st.info(
            "No suitable categorical or numerical fields are available for a chart in this output."
        )

    section_title("Optimization Output Records")

    st.caption(
        "Showing {:,} of {:,} records in the selected output after filters.".format(
            len(display_df),
            len(df)
        )
    )

    st.dataframe(
        display_df.head(1000),
        use_container_width=True,
        height=430,
        hide_index=True
    )

    st.download_button(
        "Download filtered output",
        data=display_df.to_csv(index=False).encode("utf-8"),
        file_name=os.path.basename(selected_path),
        mime="text/csv",
        key="optimization_filtered_download"
    )


# ==========================================================
# 13. METRICS COMPARISON
# ==========================================================

def metrics_page():

    page_header(
        "Metrics Comparison",
        "Compare saved model evaluation results and clustering performance."
    )

    if not module5_files:

        st.warning(
            "Module 5 CSV files were not found."
        )

        return

    keywords = [
        "comparison",
        "metrics",
        "evaluation",
        "performance",
        "model_results",
        "cluster_metrics"
    ]

    comparison_files = [
        path for path in module5_files
        if any(
            keyword in os.path.basename(path).lower()
            for keyword in keywords
        )
    ]

    if not comparison_files:

        st.warning(
            "No comparison or evaluation CSV files were found."
        )

        st.write(
            "Available Module 5 files:"
        )

        for path in module5_files:
            st.write(display_file_name(path))

        return

    selected_path = st.selectbox(
        "Select metrics file",
        comparison_files,
        format_func=display_file_name,
        key="metrics_file"
    )

    df = load_csv(selected_path)

    if df.empty:

        st.warning(
            "Selected file is empty."
        )

        return

    st.caption(
        "Output file: " + display_file_name(selected_path)
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    numeric_columns = df.select_dtypes(
        include=["number"]
    ).columns.tolist()

    category_column = next(
        (
            column for column in df.columns
            if column not in numeric_columns
        ),
        None
    )

    if numeric_columns and category_column:

        selected_metric = st.selectbox(
            "Select metric to compare",
            numeric_columns,
            key="metric_column"
        )

        fig = px.bar(
            df,
            x=category_column,
            y=selected_metric,
            color=category_column,
            text=selected_metric,
            title="Comparison of " + str(selected_metric)
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    st.download_button(
        "Download Metrics",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=os.path.basename(selected_path),
        mime="text/csv"
    )


# ==========================================================
# 14. ABOUT PROJECT
# ==========================================================

def about_page():

    page_header(
        "About RouteRanker",
        "AI-Powered Public Transit Route Optimization"
    )

    st.markdown("""
    ## Project Overview

    RouteRanker is a GTFS-based public transit analytics project.
    It combines data preparation, exploratory analysis,
    unsupervised clustering, supervised model development,
    inference, and route optimization investigation.

    The purpose is to analyze route-level characteristics and
    explore data-driven approaches for understanding and
    improving public transit network structures.

    ## Project Modules

    | Module | Implementation |
    |---|---|
    | Module 1 | GTFS Data Collection and Understanding |
    | Module 2 | GTFS Feature Engineering |
    | Module 3 | Exploratory Data Analysis |
    | Module 4 | Clustering Dataset Preparation |
    | Module 5 | Machine Learning Model Development |
    | Module 6 | Model Inference and Route Optimization |
    | Module 7 | Interactive Analytics Dashboard |

    ## Technologies

    - Python
    - Pandas and NumPy
    - Scikit-learn
    - XGBoost
    - Matplotlib
    - Plotly
    - Streamlit
    - GTFS data

    ## Machine Learning Algorithms

    - K-Means Clustering
    - DBSCAN Clustering
    - Random Forest
    - XGBoost

    ## Dashboard Capabilities

    - Dataset overview
    - Interactive exploratory data analysis
    - Route characteristics analysis
    - Clustering visualization
    - Model prediction and investigation output analysis
    - Route optimization output exploration
    - Model metrics comparison
    """)

    st.markdown("""
        <div class="warning-panel">
            <b>Data limitation:</b><br>
            GTFS scheduled trips describe planned services.
            They do not directly represent passenger demand,
            actual ridership, or overcrowding.
        </div>
    """, unsafe_allow_html=True)


# ==========================================================
# 15. SIDEBAR
# ==========================================================

with st.sidebar:

    st.markdown("""
        <div style="
            display:flex;
            align-items:center;
            gap:12px;
            padding:10px 5px 22px 5px;
        ">
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div style="
            font-size:12px;
            font-weight:700;
            color:#334155 !important;
            margin:8px 0 10px 5px;
        ">
            MAIN MENU
        </div>
    """, unsafe_allow_html=True)

    selected_page = option_menu(
        menu_title=None,

        options=[
            "Home",
            "Dataset Overview",
            "Exploratory Data Analysis",
            "Route Analysis",
            "Clustering Results",
            "Model Predictions",
            "Route Optimization",
            "Metrics Comparison",
            "About Project"
        ],

        icons=[
            "grid-1x2-fill",
            "database",
            "bar-chart-line",
            "bus-front",
            "diagram-3",
            "cpu",
            "gear-wide-connected",
            "graph-up-arrow",
            "info-circle"
        ],

        default_index=0,
        orientation="vertical",

        styles={
            "container": {
                "padding": "5px",
                "background-color": "#FFFFFF"
            },

            "icon": {
                "color": "#64748B",
                "font-size": "16px"
            },

            "nav-link": {
                "font-size": "13px",
                "font-weight": "500",
                "text-align": "left",
                "margin": "4px 0",
                "padding": "10px 12px",
                "border-radius": "8px",
                "color": "#334155",
                "background-color": "#FFFFFF"
            },

            "nav-link-selected": {
                "background-color": "#DBEAFE",
                "color": "#1D4ED8",
                "font-size": "13px",
                "font-weight": "700"
            }
        }
    )

    st.markdown("""
        <div style="
            margin-top:30px;
            padding:14px;
            background:#F8FAFC;
            border:1px solid #E2E8F0;
            border-radius:10px;
        ">
        </div>
    """, unsafe_allow_html=True)


# ==========================================================
# 16. PAGE ROUTING
# ==========================================================

if selected_page == "Home":

    home_page()

elif selected_page == "Dataset Overview":

    dataset_overview_page()

elif selected_page == "Exploratory Data Analysis":

    eda_page()

elif selected_page == "Route Analysis":

    route_analysis_page()

elif selected_page == "Clustering Results":

    clustering_page()

elif selected_page == "Model Predictions":

    show_model_predictions()

elif selected_page == "Route Optimization":

    optimization_page()

elif selected_page == "Metrics Comparison":

    metrics_page()

elif selected_page == "About Project":

    about_page()


# ==========================================================
# 17. FOOTER
# ==========================================================

st.markdown("---")

st.markdown("""
    <div style="
        text-align:center;
        color:#64748B;
        font-size:11px;
        padding:10px;
    ">
        <b style="color:#1E40AF;">
            RouteRanker
        </b>
        | AI-Powered Public Transit Route Optimization
        <br>
        Module 7 · Analytics Dashboard
    </div>
""", unsafe_allow_html=True)
