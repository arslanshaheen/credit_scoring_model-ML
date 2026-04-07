# whatsapp:+923495074463
#arslanhunzai1999@gmail.com

import io
import os
import sqlite3
from dataclasses import dataclass
from typing import Optional

import pandas as pd
import streamlit as st


@dataclass
class LoadedData:
    df: pd.DataFrame
    source_label: str


st.set_page_config(
    page_title="Credit Scoring — Data Viewer",
    page_icon="📊",
    layout="wide",
)


def _nice_bytes(n: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if n < 1024:
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def load_excel_or_csv(uploaded) -> LoadedData:
    name = uploaded.name
    raw = uploaded.read()
    buf = io.BytesIO(raw)

    if name.lower().endswith((".xlsx", ".xlsm", ".xls")):
        df = pd.read_excel(buf)
        return LoadedData(df=df, source_label=f"Excel: {name} ({_nice_bytes(len(raw))})")

    if name.lower().endswith(".csv"):
        # Try utf-8 first, then fallback.
        try:
            df = pd.read_csv(io.StringIO(raw.decode("utf-8")))
        except UnicodeDecodeError:
            df = pd.read_csv(io.StringIO(raw.decode("latin-1")))
        return LoadedData(df=df, source_label=f"CSV: {name} ({_nice_bytes(len(raw))})")

    raise ValueError("Unsupported file type. Please upload .xlsx or .csv")


def load_sqlite(uploaded, query: str) -> LoadedData:
    # Streamlit UploadedFile is not a filesystem path; we need bytes.
    raw = uploaded.read()
    tmp_path = os.path.join(st.session_state.get("_tmp_dir", "."), "__uploaded__.sqlite")
    with open(tmp_path, "wb") as f:
        f.write(raw)

    con = sqlite3.connect(tmp_path)
    try:
        df = pd.read_sql_query(query, con)
    finally:
        con.close()

    return LoadedData(
        df=df,
        source_label=f"SQLite: {uploaded.name} ({_nice_bytes(len(raw))}) | query: {query}",
    )


def target_explanation_block(df: pd.DataFrame) -> None:
    st.subheader("TARGET meaning (Good/Bad)")
    st.write(
        "Many credit datasets use `TARGET` where **1 = Bad (default/late)** and **0 = Good**. "
        "But some assignments swap this. Use the controls below to set what `1` means for your project."
    )

    if "TARGET" not in df.columns:
        st.info("No `TARGET` column found in this file.")
        return

    col1, col2 = st.columns([1, 2])
    with col1:
        one_means = st.radio(
            "In your assignment, `TARGET = 1` means",
            options=["Bad credit", "Good credit"],
            index=0,
            horizontal=False,
        )
    with col2:
        mapping = {1: "Bad credit", 0: "Good credit"} if one_means == "Bad credit" else {1: "Good credit", 0: "Bad credit"}
        st.markdown(
            f"**Current mapping:** `1 → {mapping[1]}`, `0 → {mapping[0]}`\n\n"
            "This mapping is used only for display text below (it does not change your data)."
        )

    # Distribution
    vc = df["TARGET"].value_counts(dropna=False)
    dist = (
        vc.rename_axis("TARGET")
        .reset_index(name="count")
        .assign(label=lambda d: d["TARGET"].map(mapping).fillna("Unknown"))
    )

    st.write("Class distribution")
    st.dataframe(dist, use_container_width=True, hide_index=True)
    st.bar_chart(dist.set_index("label")["count"])


def summarize_df(df: pd.DataFrame) -> None:
    st.subheader("Quick summary")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows", f"{len(df):,}")
    c2.metric("Columns", f"{df.shape[1]:,}")
    c3.metric("Missing cells", f"{int(df.isna().sum().sum()):,}")
    c4.metric("Duplicate rows", f"{int(df.duplicated().sum()):,}")

    with st.expander("Column types"):
        types = (
            pd.DataFrame({"column": df.columns, "dtype": [str(t) for t in df.dtypes]})
            .sort_values("column")
            .reset_index(drop=True)
        )
        st.dataframe(types, use_container_width=True, hide_index=True)

    with st.expander("Missing values by column"):
        miss = (
            df.isna()
            .sum()
            .rename("missing_count")
            .to_frame()
            .assign(missing_pct=lambda d: (d["missing_count"] / len(df)).fillna(0.0))
            .reset_index(names="column")
            .sort_values(["missing_count", "column"], ascending=[False, True])
        )
        st.dataframe(miss, use_container_width=True, hide_index=True)


def render_table(df: pd.DataFrame) -> None:
    st.subheader("Data table")
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        search = st.text_input("Search (filters rows containing text)", value="")
    with col2:
        max_rows = st.number_input("Max rows to show", min_value=50, max_value=5000, value=500, step=50)
    with col3:
        show_cols = st.multiselect("Columns", options=list(df.columns), default=list(df.columns))

    view = df.copy()
    if show_cols:
        view = view[show_cols]

    if search.strip():
        s = search.strip().lower()
        mask = view.astype(str).apply(lambda row: row.str.lower().str.contains(s, na=False)).any(axis=1)
        view = view.loc[mask]

    st.dataframe(view.head(int(max_rows)), use_container_width=True)


st.title("Credit Scoring — Upload & View Data")
st.caption("Upload an Excel/CSV (or SQLite) file and view the dataset cleanly in your browser.")

tab_file, tab_sql = st.tabs(["Upload Excel/CSV", "Upload SQLite (optional)"])

loaded: Optional[LoadedData] = None

with tab_file:
    uploaded = st.file_uploader("Upload an Excel or CSV file", type=["xlsx", "xls", "xlsm", "csv"])
    if uploaded is not None:
        if st.button("Load file", type="primary"):
            try:
                loaded = load_excel_or_csv(uploaded)
                st.session_state["loaded_df"] = loaded.df
                st.session_state["source_label"] = loaded.source_label
            except Exception as e:
                st.error(str(e))

with tab_sql:
    st.write("If you have a SQLite database file (`.sqlite` / `.db`), upload it and run a query.")
    uploaded_db = st.file_uploader("Upload SQLite DB", type=["sqlite", "db"], key="sqlite_uploader")
    query = st.text_area("SQL query", value="SELECT * FROM your_table_name LIMIT 1000;")
    if uploaded_db is not None:
        if st.button("Run query", type="primary", key="run_query"):
            try:
                loaded = load_sqlite(uploaded_db, query=query)
                st.session_state["loaded_df"] = loaded.df
                st.session_state["source_label"] = loaded.source_label
            except Exception as e:
                st.error(str(e))


df = st.session_state.get("loaded_df")
source_label = st.session_state.get("source_label")

if df is None:
    st.info("Upload a file above, then click **Load file** (or **Run query**).")
else:
    st.success(f"Loaded: {source_label}")
    summarize_df(df)
    target_explanation_block(df)
    render_table(df)

