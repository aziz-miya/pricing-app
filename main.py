# ------------------------------------------------------------------------
# Import Libraries
import pandas as pd
import plotly.express as px
import streamlit as st

# ------------------------------------------------------------------------
st.set_page_config(
    page_title="Fabula Price Checker",
    page_icon=":bar_chart:",
    layout="wide"
)

# ------------------------------------------------------------
st.markdown("""
<style>

/* ================================
   STREAMLIT DATAFRAME TOOLBAR
   (Download / Search / Fullscreen)
   ================================ */

/* Target the toolbar container */
[data-testid="stDataFrame"] button {
    transform: scale(1.6);
    margin: 0 6px !important;
}

/* Make icons brighter */
[data-testid="stDataFrame"] svg {
    width: 22px !important;
    height: 22px !important;
    fill: #e2e8f0 !important;
}

/* Hover effect */
[data-testid="stDataFrame"] button:hover {
    background-color: rgba(56, 189, 248, 0.2) !important;
    border-radius: 8px;
}

/* Active click feedback */
[data-testid="stDataFrame"] button:active {
    transform: scale(1.5);
}

[data-testid="stDataFrame"] {
    padding-top: 6px;
}

</style>
""", unsafe_allow_html=True)


# Make Scroll Bars Bigger
st.markdown(
    """
    <style>
    /* Make Streamlit scrollbars bigger */
    ::-webkit-scrollbar {
        height: 16px;
        width: 16px;
    }

    ::-webkit-scrollbar-track {
        background: #020617;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb {
        background-color: #475569;
        border-radius: 10px;
        border: 3px solid #020617;
    }

    ::-webkit-scrollbar {
    height: 20px;
    width: 20px;
    }

    ::-webkit-scrollbar-thumb {
    background-color: #38bdf8;
    }

    ::-webkit-scrollbar-thumb:hover {
        background-color: #94a3b8;
    }
    </style>
    """,
    unsafe_allow_html=True
)


st.markdown("""
<style>

/* ================================
   GLOBAL PLOTLY MODEBAR STYLING
   ================================ */

/* Make all modebar buttons bigger */
.modebar-btn {
    transform: scale(1.4);
    margin: 0 6px !important;
}

/* Icon color */
.modebar-btn path {
    fill: #e2e8f0 !important;
}

/* Active button */
.modebar-btn.active path {
    fill: #38bdf8 !important;
}

/* Hover glow */
.modebar-btn:hover {
    background-color: rgba(56, 189, 248, 0.18) !important;
    border-radius: 6px;
}

/* Modebar background */
.modebar {
    background-color: rgba(2, 6, 23, 0.7) !important;
    padding: 6px 8px !important;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------

st.sidebar.success("Fabula Price Engine Checker")

# ------------------------------------------------------------------------
# Load Data (CSV)
PricingList_df = pd.read_csv("stream_data.csv")

# ------------------------------------------------------------------------
# ---- NORMALISE DATA (CRITICAL) ----

PricingList_df["CanSize"] = PricingList_df["CanSize"].astype(str).str.strip()

PricingList_df["EffectivePrice"] = pd.to_numeric(
    PricingList_df["EffectivePrice"], errors="coerce"
)

PricingList_df["PricePerLitre"] = pd.to_numeric(
    PricingList_df["PricePerLitre"], errors="coerce"
)

PricingList_df["Source"] = (
    PricingList_df["Source"]
    .astype(str)
    .str.strip()
)

# ---- DERIVE PRICING FIELDS  ----

PricingList_df["PricePerCan"] = pd.to_numeric(
    PricingList_df["PricePerCan"], errors="coerce"
)

PricingList_df["CanSize"] = pd.to_numeric(
    PricingList_df["CanSize"], errors="coerce"
)

PricingList_df["EffectivePrice"] = PricingList_df["EffectivePrice"].fillna(
    PricingList_df["PricePerCan"]
)

PricingList_df["PricePerLitre"] = (
    PricingList_df["EffectivePrice"] / PricingList_df["CanSize"]
)

# ------------------------------------------------------------------------
# ---- Sidebar Filters ----

# ------------------------------------------------------------------------
# ---- Sidebar Filters ----
st.sidebar.header("Choose A Filter:")

ProductCode = st.sidebar.multiselect(
    "ProductCode",
    PricingList_df["ProductCode"].dropna().unique()
)

Category = st.sidebar.multiselect(
    "Category",
    PricingList_df["Category"].dropna().unique()
)

SubCategory = st.sidebar.multiselect(
    "SubCategory",
    PricingList_df["SubCategory"].dropna().unique()
)

ProductDescription = st.sidebar.multiselect(
    "ProductDescription",
    PricingList_df["ProductDescription"].dropna().unique()
)

ProductDescSearch = st.sidebar.text_input(
    "Search Product Description (keywords)",
    placeholder="e.g. black, pearl, primer"
)

ColorSearch = st.sidebar.multiselect(
    "ColorSearch",
    PricingList_df["ColorSearch"].dropna().unique()
)

CanSize = st.sidebar.multiselect(
    "Can Size",
    sorted(PricingList_df["CanSize"].dropna().unique())
)

PricePerCan = st.sidebar.multiselect(
    "PricePerCan",
    PricingList_df["PricePerCan"].dropna().unique()
)

# ---- Effective Price Slider ----
price_series = PricingList_df["EffectivePrice"].dropna()

if price_series.empty:
    st.sidebar.warning("Effective Price data not available")
    EffectivePriceRange = (None, None)
else:
    min_price = float(price_series.min())
    max_price = float(price_series.max())

    EffectivePriceRange = st.sidebar.slider(
        "Effective Price Range",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price),
        step=1.0
    )


# ---- Price Per Litre Slider ----
ppl_series = PricingList_df["PricePerLitre"].dropna()

if ppl_series.empty:
    st.sidebar.warning("Price per Litre data not available")
    PricePerLitreRange = (None, None)
else:
    min_ppl = float(ppl_series.min())
    max_ppl = float(ppl_series.max())

    PricePerLitreRange = st.sidebar.slider(
        "Price Per Litre Range",
        min_value=min_ppl,
        max_value=max_ppl,
        value=(min_ppl, max_ppl),
        step=1.0
    )


Type = st.sidebar.multiselect(
    "Type",
    PricingList_df["Type"].dropna().unique()
)

Source = st.sidebar.multiselect(
    "Source",
    PricingList_df["Source"].dropna().unique()
)

# ------------------------------------------------------------------------
# ---- Apply Filters ----
df_selection = PricingList_df.copy()

if ProductCode:
    df_selection = df_selection[df_selection["ProductCode"].isin(ProductCode)]
if Category:
    df_selection = df_selection[df_selection["Category"].isin(Category)]
if SubCategory:
    df_selection = df_selection[df_selection["SubCategory"].isin(SubCategory)]
if ProductDescription:
    df_selection = df_selection[df_selection["ProductDescription"].isin(ProductDescription)]
if ProductDescSearch:
    df_selection = df_selection[
        df_selection["ProductDescription"]
        .str.contains(ProductDescSearch, case=False, na=False)
    ]
if ColorSearch:
    df_selection = df_selection[df_selection["ColorSearch"].isin(ColorSearch)]
if CanSize:
    df_selection = df_selection[df_selection["CanSize"].isin(CanSize)]
if PricePerCan:
    df_selection = df_selection[df_selection["PricePerCan"].isin(PricePerCan)]

if EffectivePriceRange != (None, None):
    df_selection = df_selection[
        df_selection["EffectivePrice"].between(*EffectivePriceRange)
    ]


df_selection = df_selection[
    df_selection["PricePerLitre"].between(*PricePerLitreRange)
]

if Type:
    df_selection = df_selection[df_selection["Type"].isin(Type)]
if Source:
    df_selection = df_selection[df_selection["Source"].isin(Source)]

# ------------------------------------------------------------------------
# ---- Main Page ----
st.title("Fabula Price Checker Dashboard")

if df_selection.empty:
    st.warning("No data found for the selected filters.")
    st.stop()

# ---- Data Table ----
st.subheader("Filtered Results")
st.dataframe(df_selection, use_container_width=True)

# ---- KPIs / Summary ----
st.markdown("---")
colA, colB, colC = st.columns(3)

colA.metric("Items Listed", len(df_selection))
eff_min = df_selection["EffectivePrice"].min()
eff_max = df_selection["EffectivePrice"].max()

ppl_min = df_selection["PricePerLitre"].min()
ppl_max = df_selection["PricePerLitre"].max()

colB.metric(
    "Effective Price Range",
    f"{eff_min:,.2f} – {eff_max:,.2f}"
)

colC.metric(
    "Price per Litre Range",
    f"{ppl_min:,.2f} – {ppl_max:,.2f}"
)


# ------------------------------------------------------------------------
# ---- Charts Section ----
st.markdown("---")
st.header("Analytics Overview")

def bar_chart(series, title, xlabel):
    counts = series.value_counts().reset_index()
    counts.columns = [xlabel, "Count"]
    fig = px.bar(
        counts,
        x=xlabel,
        y="Count",
        title=title,
        color=xlabel,
        template="plotly_dark"
    )
    fig.update_layout(xaxis_tickangle=-30)
    return fig

# ---- FIRST: Color Chart (PROMINENT) ----
st.subheader("Color Distribution")

color_counts = df_selection["ColorSearch"].value_counts().reset_index()
color_counts.columns = ["Colors", "Count"]

fig_colors = px.bar(
    color_counts,
    x="Colors",
    y="Count",
    title="Count of Unique Colors",
    color="Colors",
    template="plotly_dark"
)

fig_colors.update_traces(marker_color="steelblue")
fig_colors.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_colors, use_container_width=True)

# ---- SECOND: Other Charts in Columns ----
st.subheader("Breakdown by Attributes")

left, right = st.columns(2)

with left:
    st.plotly_chart(
        bar_chart(df_selection["Category"], "Categories", "Category"),
        use_container_width=True
    )
    st.plotly_chart(
        bar_chart(df_selection["SubCategory"], "Sub Categories", "Sub Category"),
        use_container_width=True
    )

with right:
    st.plotly_chart(
        bar_chart(
            df_selection["CanSize"].astype(str),
            "Can Sizes",
            "Can Size"
        ),
        use_container_width=True
    )
    st.plotly_chart(
        bar_chart(df_selection["Source"], "Sources", "Source"),
        use_container_width=True
    )

