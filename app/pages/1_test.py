import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Import Inputs", page_icon="📂", layout="wide")

data = st.session_state.get("data", pd.DataFrame())

formats = {
    "millions": lambda x: f"{x / 1e6:.1f}m",
    "default": lambda x: f"{x:.2f}",
    "thousands": lambda x: f"{x / 1e3:.1f}k",
    "billions": lambda x: f"{x / 1e9:.2f}b",
}

st.sidebar.selectbox(
    "Select a format for displaying the figures below",
    options=list(formats.keys()),
    key="selected_format_1",
)

pivot_data_year = data.pivot_table(
    index="UWY",
    columns="Reserving Class Code",
    values="GGWP",
    aggfunc="sum",
).fillna(0)

st.markdown("## Filter Data")
st.multiselect(
    "Select a column to filter",
    pivot_data_year.columns,
    key="filter_columns",
    # on_change=st.rerun,
    default=[field for field in pivot_data_year.columns if not field.startswith("DC")],
)

st.select_slider(
    "Select a range of values",
    options=range(
        int(pivot_data_year.index.min()), int(pivot_data_year.index.max()) + 1
    ),
    value=(int(pivot_data_year.index.min()), int(pivot_data_year.index.max())),
    key="value_range",
    # on_change=st.rerun,
)

st.markdown("## Data Visualization")

if st.session_state.filter_columns:
    # filtered_data = pivot_data_year[st.session_state.filter_columns][
    #     pivot_data_year[st.session_state.filter_columns].notnull().all(axis=1)
    #     & (pivot_data_year.index >= st.session_state.value_range[0])
    #     & (pivot_data_year.index <= st.session_state.value_range[1])
    # ]
    # st.dataframe(filtered_data)
    # st.bar_chart(filtered_data)
    # st.line_chart(filtered_data)

    data_month = data.rename(columns={"Policy Underwriting Month": "UWM"}).copy()
    pivot_data_month = data_month.pivot_table(
        index=["UWY", "UWM"],
        columns="Reserving Class Code",
        values="GGWP",
        aggfunc="sum",
    ).fillna(0)

    filtered_data_month = pivot_data_month[st.session_state.filter_columns][
        (
            pivot_data_month.index.get_level_values("UWY")
            >= st.session_state.value_range[0]
        )
        & (
            pivot_data_month.index.get_level_values("UWY")
            <= st.session_state.value_range[1]
        )
    ]
    filtered_data_month.reset_index(inplace=True)
    st.dataframe(
        filtered_data_month.style.format(
            {
                col: formats[st.session_state.get("selected_format_1", "millions")]
                for col in filtered_data_month.columns
                if col not in ["UWY", "UWM"]
            }
        ),
        width="stretch",
    )

st.selectbox(
    "Select a year",
    options=list(pivot_data_year.index.unique()),
    key="selected_year_1",
)

LOBS = {
    "Energy": ["ENCON", "ENOFF", "ENONS", "ENOTH"],
    "Property": ["DCPRO", "PRTOT"],
    "Life": ["LIMED", "LIIND", "LIMLT", "LISHT"],
}

st.multiselect(
    "Select the Line of Business you want to display",
    ["Energy", "Property", "Life"],
    key="selected_lob_1",
    default=["Energy", "Property", "Life"],
)

selected_lobs = [
    field for key in st.session_state.get("selected_lob_1", []) for field in LOBS[key]
]

chart_data = (
    pivot_data_month[selected_lobs][
        pivot_data_month[selected_lobs].notnull().all(axis=1)
        & (
            pivot_data_month.index.get_level_values("UWY")
            == st.session_state.selected_year_1
        )
    ]
    .groupby(level=0)
    .cumsum()
)

chart_data = chart_data.stack().reset_index()
chart_data.columns = ["UWY", "UWM", "Reserving Class Code", "Cumulative GGWP"]


fig = px.line(
    chart_data,
    x="UWM",
    y="Cumulative GGWP",
    color="Reserving Class Code",
    title="Cumulative GGWP by UWM and Reserving Class Code",
)

st.plotly_chart(fig)

fig = px.area(
    chart_data,
    x="UWM",
    y="Cumulative GGWP",
    color="Reserving Class Code",
    title="Cumulative GGWP by UWM and Reserving Class Code",
)

st.plotly_chart(fig)
