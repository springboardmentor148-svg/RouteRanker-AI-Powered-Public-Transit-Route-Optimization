import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def _empty(df):
    if df.empty:
        st.warning("No data is loaded yet. Add your real dataset to the data/ folder or upload a CSV/Excel file in the sidebar.")
        return True
    return False

def _find_col(df, words):
    for col in df.columns:
        name = str(col).lower().replace(" ", "_")
        if any(word in name for word in words):
            return col
    return None

def show_home(df, source):
    st.header("Project overview")
    st.write(
        "RouteRanker brings transit data, exploratory analysis, clustering, model predictions "
        "and simulated route-optimization results into one interface."
    )
    st.info("This dashboard displays actual values found in your files. It does not invent passenger counts, predictions or optimization improvements.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Dataset records", f"{len(df):,}" if not df.empty else "—")
    c2.metric("Features / columns", f"{len(df.columns):,}" if not df.empty else "—")
    c3.metric("Data source", "Uploaded" if source != "No dataset found" and "data/" not in source else ("Project file" if not df.empty else "Missing"))
    st.subheader("Dashboard workflow")
    st.markdown("1. Load the dataset  \n2. Explore data and route characteristics  \n3. Inspect K-Means / DBSCAN clusters  \n4. Review Random Forest / XGBoost predictions  \n5. Examine proposed optimization scenarios  \n6. Compare current and simulated metrics")

def show_dataset(df):
    st.header("Dataset overview")
    if _empty(df): return
    a, b, c = st.columns(3)
    a.metric("Rows", f"{len(df):,}")
    b.metric("Columns", f"{len(df.columns):,}")
    c.metric("Missing cells", f"{int(df.isna().sum().sum()):,}")
    st.subheader("Data preview")
    st.dataframe(df.head(100), use_container_width=True)
    st.subheader("Column names and data types")
    info = pd.DataFrame({"Column": df.columns.astype(str), "Data type": df.dtypes.astype(str).values,
                         "Missing values": df.isna().sum().values})
    st.dataframe(info, use_container_width=True)
    st.subheader("Descriptive statistics")
    st.dataframe(df.describe(include="all").transpose(), use_container_width=True)

def show_eda(df):
    st.header("Exploratory data analysis")
    if _empty(df): return
    numeric = df.select_dtypes(include="number").columns.tolist()
    categorical = df.select_dtypes(exclude="number").columns.tolist()
    if numeric:
        chosen = st.selectbox("Choose a numeric feature", numeric)
        st.plotly_chart(px.histogram(df, x=chosen, title=f"Distribution of {chosen}", marginal="box"), use_container_width=True)
        if len(numeric) >= 2:
            x = st.selectbox("X-axis", numeric, index=0, key="eda_x")
            y = st.selectbox("Y-axis", numeric, index=1, key="eda_y")
            st.plotly_chart(px.scatter(df, x=x, y=y, title=f"{y} vs {x}"), use_container_width=True)
        if len(numeric) >= 2:
            corr = df[numeric].corr(numeric_only=True)
            st.plotly_chart(px.imshow(corr, text_auto=".2f", aspect="auto", title="Numeric feature correlation"), use_container_width=True)
    else:
        st.info("No numeric columns are available for numeric charts.")
    if categorical:
        cat = st.selectbox("Categorical feature", categorical)
        counts = df[cat].astype(str).value_counts().head(20).rename_axis(cat).reset_index(name="records")
        st.plotly_chart(px.bar(counts, x=cat, y="records", title=f"Top values in {cat}"), use_container_width=True)

def show_route_analysis(df):
    st.header("Route analysis")
    if _empty(df): return
    route_col = _find_col(df, ["route_id", "route", "line_id"])
    if route_col is None:
        st.warning("A route identifier column was not detected. Rename your route identifier column to route_id, or use the table below to inspect available fields.")
        st.dataframe(df.head(100), use_container_width=True); return
    route_counts = df[route_col].astype(str).value_counts().rename_axis("Route").reset_index(name="Records")
    st.metric("Unique routes", int(df[route_col].nunique()))
    st.dataframe(route_counts, use_container_width=True)
    st.plotly_chart(px.bar(route_counts.head(30), x="Route", y="Records", title="Records per route"), use_container_width=True)
    selected = st.selectbox("Inspect a route", route_counts["Route"].tolist())
    st.dataframe(df[df[route_col].astype(str) == selected], use_container_width=True)

def show_clustering(main_df, kmeans_df, dbscan_df):
    st.header("Route clustering results")
    st.caption("Clusters are groups of similar records. A cluster label does not automatically mean efficient or inefficient.")
    for label, result in [("K-Means", kmeans_df), ("DBSCAN", dbscan_df)]:
        st.subheader(label)
        if result.empty:
            st.info(f"No saved {label} output found. Export your previous module's result as "
                    f"{'kmeans_results.csv' if label == 'K-Means' else 'dbscan_results.csv'} into outputs/.")
            continue
        cluster_col = _find_col(result, ["cluster", "label"])
        if cluster_col:
            options = ["All"] + sorted(result[cluster_col].dropna().astype(str).unique().tolist())
            selected = st.selectbox(f"Filter {label} cluster", options, key=f"{label}_filter")
            view = result if selected == "All" else result[result[cluster_col].astype(str) == selected]
            st.dataframe(view, use_container_width=True)
            counts = result[cluster_col].astype(str).value_counts().rename_axis("Cluster").reset_index(name="Records")
            st.plotly_chart(px.bar(counts, x="Cluster", y="Records", title=f"{label} cluster sizes"), use_container_width=True)
            if label == "DBSCAN" and (result[cluster_col].astype(str) == "-1").any():
                st.caption("DBSCAN label -1 is commonly used for noise points; confirm this convention in your saved output.")
        else:
            st.warning(f"Could not detect a cluster column in the {label} output.")
            st.dataframe(result.head(100), use_container_width=True)

def show_predictions(main_df, pred_df):
    st.header("Machine-learning predictions")
    if pred_df.empty:
        st.info("No saved prediction output found. Export real predictions from your trained Random Forest / XGBoost workflow to outputs/predictions.csv. Do not type sample predictions here.")
        return
    st.dataframe(pred_df, use_container_width=True)
    route_col = _find_col(pred_df, ["route_id", "route"])
    pred_cols = [c for c in pred_df.columns if any(x in str(c).lower() for x in ["prediction", "predicted", "class", "category"])]
    if route_col and pred_cols:
        route = st.selectbox("Select route / record", pred_df[route_col].astype(str).unique().tolist())
        row = pred_df[pred_df[route_col].astype(str) == route]
        st.write("Prediction fields")
        st.dataframe(row[[route_col] + pred_cols], use_container_width=True)
    else:
        st.caption("The file is shown as provided. Include route_id and prediction/category columns to enable route-level selection.")
    score_cols = [c for c in pred_df.columns if any(x in str(c).lower() for x in ["probability", "confidence", "score"])]
    if score_cols:
        st.caption("Scores below are shown exactly as saved by the model pipeline.")
        st.dataframe(pred_df[score_cols], use_container_width=True)

def show_optimization(opt_df):
    st.header("Route optimization suggestions")
    st.caption("Suggestions are proposed or simulated scenarios, not confirmed real-world improvements.")
    if opt_df.empty:
        st.info("No optimization output found. Export the actual Module 6 suggestions to outputs/optimization_suggestions.csv.")
        st.markdown("Suggested output columns: suggestion_type, route_id, related_route_id, current_frequency, proposed_frequency, reason, estimated_impact.")
        return
    type_col = _find_col(opt_df, ["suggestion_type", "action", "recommendation", "optimization"])
    if type_col:
        types = ["All"] + sorted(opt_df[type_col].dropna().astype(str).unique().tolist())
        choice = st.selectbox("Suggestion type", types)
        view = opt_df if choice == "All" else opt_df[opt_df[type_col].astype(str) == choice]
        st.dataframe(view, use_container_width=True)
    else:
        st.warning("Suggestion type column not detected; showing all available output.")
        st.dataframe(opt_df, use_container_width=True)

def show_comparison(main_df, comparison_df):
    st.header("Current vs simulated optimized results")
    st.caption("Only compare metrics calculated by your project. Fewer routes or trips alone does not prove better service.")
    if not comparison_df.empty:
        st.dataframe(comparison_df, use_container_width=True)
        metric_col = _find_col(comparison_df, ["metric", "name"])
        current_col = _find_col(comparison_df, ["current", "before"])
        optimized_col = _find_col(comparison_df, ["optimized", "proposed", "after", "simulated"])
        if metric_col and current_col and optimized_col:
            long_df = comparison_df.melt(id_vars=metric_col, value_vars=[current_col, optimized_col],
                                         var_name="Scenario", value_name="Value")
            st.plotly_chart(px.bar(long_df, x=metric_col, y="Value", color="Scenario", barmode="group",
                                   title="Current vs simulated metrics"), use_container_width=True)
        return
    st.info("No comparison output found. Export Module 6 metrics to outputs/metrics_comparison.csv.")
    st.write("Recommended columns: metric, current_value, optimized_value. Include service coverage / stops retained where available.")

def show_about():
    st.header("About RouteRanker")
    st.write("RouteRanker is an AI-assisted public transit route analysis project for identifying patterns and examining possible route changes.")
    st.markdown("""
**Technology stack**
- Python and Pandas for data handling
- Streamlit for the dashboard
- Plotly for interactive visualizations
- Scikit-learn / XGBoost models from earlier modules

**Important limitations**
- Passenger counts and overcrowding must be supported by actual data.
- Cluster labels describe similarity, not service quality by themselves.
- Model outputs must come from trained models or saved inference results.
- Optimization outputs are simulations and require operational validation.
""")
