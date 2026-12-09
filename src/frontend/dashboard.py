
import os
import requests
import pandas as pd
import streamlit as st
import plotly.express as px

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Education Statistics",
    page_icon="📚",
    layout="wide"
)


def get_data():
    response = requests.get(
        f"{API_URL}/records",
        timeout=30
    )
    response.raise_for_status()
    return pd.DataFrame(response.json())


st.title("Global Education Completion Rates")
st.write(
    "Analyzing education completion rates across "
    "countries, years, and genders."
)

st.caption("Data source: World Bank Open Data")

try:
    df = get_data()

except requests.RequestException:
    st.error("Unable to connect to the FastAPI server.")
    st.stop()

if df.empty:
    st.warning("No education records available.")
    st.stop()


# Sidebar filters
st.sidebar.header("Dashboard Filters")

countries = sorted(df["country"].unique())

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    countries,
    default=[
        country for country in
        ["United States", "Ghana", "Afghanistan"]
        if country in countries
    ]
)

years = sorted(df["year"].unique())

year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=int(min(years)),
    max_value=int(max(years)),
    value=(int(min(years)), int(max(years)))
)

education_level = st.sidebar.selectbox(
    "Education Level",
    ["Primary", "Lower Secondary"]
)

search = st.sidebar.text_input("Search Country")

filtered = df[
    df["year"].between(year_range[0], year_range[1])
].copy()

if selected_countries:
    filtered = filtered[
        filtered["country"].isin(selected_countries)
    ]

if search:
    filtered = filtered[
        filtered["country"].str.contains(
            search, case=False, regex=False
        )
    ]

if filtered.empty:
    st.warning("No records match your filters.")
    st.stop()

if education_level == "Primary":
    total = "primary_total"
    male = "primary_male"
    female = "primary_female"
    gap = "primary_gender_gap"

else:
    total = "secondary_total"
    male = "secondary_male"
    female = "secondary_female"
    gap = "secondary_gender_gap"


# Summary metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Records",
    len(filtered)
)

col2.metric(
    "Countries",
    filtered["country"].nunique()
)

col3.metric(
    "Average Completion",
    f"{filtered[total].mean():.2f}%"
    if filtered[total].notna().any() else "N/A"
)

col4.metric(
    "Missing Values",
    int(filtered[total].isna().sum())
)

st.caption(
    "Averages are based on available country-year "
    "records and are not population-weighted."
)


# Completion rates over time
st.subheader("Education Completion Over Time")

line_data = filtered.dropna(subset=[total])

line_chart = px.line(
    line_data.sort_values("year"),
    x="year",
    y=total,
    color="country",
    markers=True,
    labels={
        "year": "Year",
        total: "Completion Rate (%)",
        "country": "Country"
    }
)

st.plotly_chart(line_chart, use_container_width=True)


# Country comparison
st.subheader("Completion Rates by Country")

comparison_year = st.selectbox(
    "Comparison Year",
    sorted(filtered["year"].unique(), reverse=True)
)

year_data = filtered[
    filtered["year"] == comparison_year
]

bar_chart = px.bar(
    year_data.dropna(subset=[total]),
    x="country",
    y=total,
    color="country",
    labels={
        "country": "Country",
        total: "Completion Rate (%)"
    }
)

st.plotly_chart(bar_chart, use_container_width=True)


# Gender comparison
st.subheader("Male vs. Female Completion Rates")

gender_data = year_data.dropna(
    subset=[male, female]
)

gender_chart = px.bar(
    gender_data,
    x="country",
    y=[male, female],
    barmode="group",
    labels={
        "country": "Country",
        "value": "Completion Rate (%)",
        "variable": "Gender"
    }
)

st.plotly_chart(
    gender_chart,
    use_container_width=True
)


# Gender disparity
st.subheader("Gender Completion Gap")

gap_chart = px.bar(
    gender_data,
    x="country",
    y=gap,
    color="country",
    labels={
        "country": "Country",
        gap: "Gender Gap (Percentage Points)"
    }
)

st.plotly_chart(gap_chart, use_container_width=True)

st.caption(
    "Positive values indicate higher male completion "
    "rates. Negative values indicate higher female rates."
)


# Ethical data practices
st.subheader("Ethical Data Practices")

st.write(
    "This application uses aggregated country-level "
    "data without personally identifiable information."
)

st.write(
    "Missing values are preserved instead of being "
    "replaced with zero. Gender comparisons only "
    "include records where both values are available."
)

st.write(
    "Completion rates can exceed 100% because of "
    "the World Bank indicator calculation method."
)

missing = filtered[
    [total, male, female]
].isnull().sum().reset_index()

missing.columns = ["Indicator", "Missing Records"]

st.dataframe(missing, hide_index=True)

st.caption(
    "Missing observations may introduce reporting bias. "
    "Results should not be treated as representative "
    "of countries without sufficient data."
)


# Data table and export
st.subheader("Education Statistics Data")

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    label="Download Filtered Data",
    data=filtered.to_csv(index=False),
    file_name="education_statistics.csv",
    mime="text/csv"
)
