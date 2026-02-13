import pandas as pd
import streamlit as st
import plotly.express as px

# ------------------------------------------------------------
st.set_page_config(
    page_title="Price Comparison",
    layout="wide"
)

st.title("Price Comparison – Internal vs Market")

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


#Make Scroll Bars Bigger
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
# Load data
df = pd.read_csv("stream_data.csv")

# ------------------------------------------------------------
# Basic cleaning
df["PricePerLitre"] = pd.to_numeric(df["PricePerLitre"], errors="coerce")
df["CanSize"] = df["CanSize"].astype(str)

def extract_color(desc):
    if pd.isna(desc):
        return "NO_COLOR"

    desc = str(desc).upper()

    colors = [
        "BLACK", "WHITE", "RED", "BLUE", "GREEN", "YELLOW",
        "ORANGE", "BROWN", "GREY", "GRAY",
        "PEARL", "SILVER", "ALUMINIUM", "ALUMINUM",
        "GOLD", "BRONZE", "COPPER", "VIOLET", "PURPLE"
    ]

    for c in colors:
        if c in desc:
            return c

    return "NO_COLOR"

df["ColorSearch"] = df["ProductDescription"].apply(extract_color)

# Ensure numeric
df["PricePerCan"] = pd.to_numeric(df.get("PricePerCan"), errors="coerce")
df["CanSize"] = pd.to_numeric(df["CanSize"], errors="coerce")

# Recalculate PricePerLitre where missing
df["PricePerLitre"] = df["PricePerLitre"].fillna(
    df["PricePerCan"] / df["CanSize"]
)

# Now drop rows that STILL cannot be calculated
df = df[df["PricePerLitre"].notna()].copy()

# ------------------------------------------------------------
# Creating Market Role (Internal vs Competitor)
df["MarketRole"] = df["Source"].apply(
    lambda x: "Internal" if str(x).strip().upper().startswith("FABULA") else "Competitor"
)

# ------------------------------------------------------------
# Market Scope Toggle (controls which rows appear everywhere)
st.sidebar.subheader("Market Scope")

scope_option = st.sidebar.radio(
    "Compare Prices Against:",
    options=[
        "External Competitors Only",
        "Internal (FABULA) Only",
        "Internal + Competitors"
    ],
    index=0
)

df_scope = df.copy()

if scope_option == "External Competitors Only":
    df_scope = df_scope[df_scope["MarketRole"] == "Competitor"].copy()
elif scope_option == "Internal (FABULA) Only":
    df_scope = df_scope[df_scope["MarketRole"] == "Internal"].copy()
# else: Internal + Competitors → no filtering

# ------------------------------------------------------------
# Sidebar Filters
st.sidebar.header("Filter Comparison Data")

Category = st.sidebar.multiselect(
    "Category",
    sorted(df_scope["Category"].dropna().unique())
)

SubCategory = st.sidebar.multiselect(
    "SubCategory",
    sorted(df_scope["SubCategory"].dropna().unique())
)

ProductDescription = st.sidebar.multiselect(
    "ProductDescription",
    sorted(df_scope["ProductDescription"].dropna().unique())
)

ProductDescSearch = st.sidebar.text_input(
    "Search Product Description (keywords)",
    placeholder="e.g. black, pearl, primer"
)

ColorSearch = st.sidebar.multiselect(
    "Color",
    sorted(df_scope["ColorSearch"].dropna().unique())
)

CanSize = st.sidebar.multiselect(
    "Can Size",
    sorted(df_scope["CanSize"].dropna().unique())
)

source_label = (
    "Source (Competitors)"
    if scope_option == "External Competitors Only"
    else "Source (Internal)"
    if scope_option == "Internal (FABULA) Only"
    else "Source (Internal + Competitors)"
)

Source = st.sidebar.multiselect(
    source_label,
    sorted(df_scope["Source"].dropna().unique())
)

# ------------------------------------------------------------
# Apply filters (IMPORTANT: start from df_scope, not df)
df_filtered = df_scope.copy()

if Category:
    df_filtered = df_filtered[df_filtered["Category"].isin(Category)]
if SubCategory:
    df_filtered = df_filtered[df_filtered["SubCategory"].isin(SubCategory)]
if ProductDescription:
    df_filtered = df_filtered[df_filtered["ProductDescription"].isin(ProductDescription)]
if ProductDescSearch:
    df_filtered = df_filtered[
        df_filtered["ProductDescription"].str.contains(ProductDescSearch, case=False, na=False)
    ]
if ColorSearch:
    df_filtered = df_filtered[df_filtered["ColorSearch"].isin(ColorSearch)]
if CanSize:
    df_filtered = df_filtered[df_filtered["CanSize"].isin(CanSize)]
if Source:
    df_filtered = df_filtered[df_filtered["Source"].isin(Source)]

if df_filtered.empty:
    st.warning("No results match your selected scope and filters. Please widen your filters.")
    st.stop()

# ------------------------------------------------------------
# Detect Market Roles in current filtered dataset (for wording)
roles_present = (
    df_filtered["MarketRole"]
    .dropna()
    .unique()
    .tolist()
)

if set(roles_present) == {"Competitor"}:
    comparison_scope = "competitor_only"
elif set(roles_present) == {"Internal"}:
    comparison_scope = "internal_only"
else:
    comparison_scope = "mixed"

# ------------------------------------------------------------
# Comparison Mode Toggle
st.sidebar.markdown("---")
comparison_mode = st.sidebar.radio(
    "Comparison Mode",
    ["Overall", "Like-for-Like"],
    horizontal=True
)

# ------------------------------------------------------------
# SMART PRICE REFERENCE (MyPrice)
st.subheader("Price Reference")

MyPrice = None
price_reference_label = ""

# CASE 1: External Competitors Only
if scope_option == "External Competitors Only":
    MyPrice = st.number_input(
        "Enter Your Intended Price per Litre (R)",
        min_value=0.0,
        step=0.1,
        format="%.2f"
    )
    if MyPrice == 0:
        st.info("Please enter your price to perform the comparison.")
        st.stop()
    price_reference_label = "Manual price input"

# CASE 2: Internal (FABULA) Only
elif scope_option == "Internal (FABULA) Only":
    st.caption("Select a FABULA product to use as the pricing baseline.")

    internal_df = df_filtered[df_filtered["MarketRole"] == "Internal"].copy()
    if internal_df.empty:
        st.warning("No internal FABULA products available for baseline comparison.")
        st.stop()

    internal_df["BaselineLabel"] = (
        internal_df["Source"].astype(str).str.strip() + " → " +
        internal_df["SubCategory"].astype(str) + " | " +
        internal_df["CanSize"].astype(str) + "L | R" +
        internal_df["PricePerLitre"].round(2).astype(str) + "/L"
    )

    baseline_choice = st.selectbox(
        "FABULA Baseline Product",
        sorted(internal_df["BaselineLabel"].unique())
    )

    baseline_row = internal_df[internal_df["BaselineLabel"] == baseline_choice].iloc[0]
    MyPrice = float(baseline_row["PricePerLitre"])
    price_reference_label = f"Baseline: {baseline_choice}"

    st.success(f"Baseline price set to R {MyPrice:,.2f} per litre")

# CASE 3: Internal + Competitors
else:
    price_reference_mode = st.radio(
        "Choose Price Reference",
        options=["Manual Price", "Use FABULA Product as Baseline"],
        horizontal=True
    )

    if price_reference_mode == "Manual Price":
        MyPrice = st.number_input(
            "Enter Your Intended Price per Litre (R)",
            min_value=0.0,
            step=0.1,
            format="%.2f"
        )
        if MyPrice == 0:
            st.info("Please enter your price to perform the comparison.")
            st.stop()
        price_reference_label = "Manual price input"

    else:
        internal_df = df_filtered[df_filtered["MarketRole"] == "Internal"].copy()
        if internal_df.empty:
            st.warning("No internal FABULA products available for baseline comparison.")
            st.stop()

        internal_df["BaselineLabel"] = (
            internal_df["Source"].astype(str).str.strip() + " → " +
            internal_df["SubCategory"].astype(str) + " | " +
            internal_df["CanSize"].astype(str) + "L | R" +
            internal_df["PricePerLitre"].round(2).astype(str) + "/L"
        )

        baseline_choice = st.selectbox(
            "FABULA Baseline Product",
            sorted(internal_df["BaselineLabel"].unique())
        )

        baseline_row = internal_df[internal_df["BaselineLabel"] == baseline_choice].iloc[0]
        MyPrice = float(baseline_row["PricePerLitre"])
        price_reference_label = f"Baseline: {baseline_choice}"

        st.success(f"Baseline price set to R {MyPrice:,.2f} per litre")

# ------------------------------------------------------------
# ------------------------------------------------------------
# Safe defaults for optional UX features
enable_baseline_filter = False
price_band = None
#---------------------------------------------------------------
# Context Banner (Scope + Reference)
st.markdown(
    f"""
    <div style="
        background-color:#020617;
        padding:14px 18px;
        border-radius:10px;
        border-left:6px solid #22c55e;
        margin-bottom:10px;
    ">
        <b>Scope:</b> {scope_option}<br>
        <b>Price Reference:</b> {price_reference_label}
        {f"<br><b>Baseline Filter:</b> ± R {int(price_band)} / L" if enable_baseline_filter else ""}
    </div>
    """,
    unsafe_allow_html=True
)
# ------------------------------------------------------------
# Baseline Quick Filter
st.subheader("🎯 Baseline Quick Filter")

enable_baseline_filter = st.checkbox(
    "Show only items close to the baseline price",
    value=False
)

price_band = None

if enable_baseline_filter:
    price_band = st.slider(
        "Price range around baseline (R per litre)",
        min_value=1.0,
        max_value=1500.0,
        value=10.0,
        step=1.0
    )

    st.caption(
        f"Showing items priced within ± R {price_band:.0f} / L of the baseline price "
        f"(R {MyPrice:,.2f})"
    )
# ------------------------------------------------------------
# Comparison logic
df_compare = df_filtered.copy()
df_compare["MyPrice"] = MyPrice

# ------------------------------------------------------------
# Apply Baseline Quick Filter (if enabled)
if enable_baseline_filter and price_band is not None:
    df_compare = df_compare[
        df_compare["PricePerLitre"].between(
            MyPrice - price_band,
            MyPrice + price_band
        )
    ].copy()

    if df_compare.empty:
        st.warning(
            f"No items found within ± R {price_band:.0f} / L of the baseline price."
        )
        st.stop()

# Identify baseline row (for UX + table)
df_compare["IsBaseline"] = df_compare["PricePerLitre"] == MyPrice
df_compare["Baseline"] = df_compare["IsBaseline"].apply(lambda x: "⭐ Baseline" if x else "")

# % Difference
df_compare["A vs You (%)"] = (
    (df_compare["PricePerLitre"] - df_compare["MyPrice"])
    / df_compare["MyPrice"]
) * 100

# Rand Difference
df_compare["A vs You (R)"] = df_compare["PricePerLitre"] - df_compare["MyPrice"]

# Pricing status (neutral language)
df_compare["PricingStatus"] = df_compare["A vs You (R)"].apply(
    lambda r: "Market Higher" if r > 0 else "You Higher" if r < 0 else "Price Same"
)

# ------------------------------------------------------------
# Narrative labels based on comparison scope
if comparison_scope == "competitor_only":
    market_label = "external competitors"
    you_label = "your entered price"
    positioning_label = "external market benchmarking"
elif comparison_scope == "internal_only":
    market_label = "internal FABULA brands"
    you_label = "your entered price"
    positioning_label = "internal brand positioning"
else:
    market_label = "internal FABULA brands and external competitors"
    you_label = "your entered price"
    positioning_label = "internal vs external market positioning"

# Executive tooltip text (aligned language)
df_compare["Exec Insight"] = df_compare["A vs You (R)"].apply(
    lambda x:
        f"R {abs(x):,.2f} more per litre than {you_label}"
        if x > 0 else
        f"R {abs(x):,.2f} cheaper per litre than {you_label}"
        if x < 0 else
        f"Matches {you_label}"
)

# ------------------------------------------------------------
# KPIs (Counts)
higher_count = (df_compare["PricingStatus"] == "Market Higher").sum()
lower_count = (df_compare["PricingStatus"] == "You Higher").sum()
same_count = (df_compare["PricingStatus"] == "Price Same").sum()

avg_rand_diff = df_compare["A vs You (R)"].mean()

st.subheader("Price Comparison Summary")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Market Higher", higher_count)
k2.metric("You Higher", lower_count)
k3.metric("Price Same", same_count)
k4.metric("Avg Rand Difference (R/L)", f"R {avg_rand_diff:,.2f}")

# ------------------------------------------------------------
# Executive Pricing Story / Insight Box (MODE + METRIC AWARE)
if comparison_mode == "Like-for-Like":

    if len(SubCategory) != 1:
        st.info(
            "ℹ️ Like-for-Like compares similar products only. "
            "Please select exactly ONE SubCategory to continue."
        )
        st.stop()

    df_lfl = df_compare[df_compare["SubCategory"] == SubCategory[0]].copy()

    if df_lfl.empty:
        st.warning("No like-for-like results found for the selected SubCategory.")
        st.stop()

    typical_rand_diff = df_lfl["A vs You (R)"].median()

    if typical_rand_diff < 0:
        headline = "🟠 Market Cheaper (Like-for-Like)"
        summary = (
            f"On a like-for-like basis, <b>{market_label}</b> are typically cheaper than "
            f"<b>{you_label}</b> by <b>R {abs(typical_rand_diff):,.2f} per litre</b>."
        )
    elif typical_rand_diff > 0:
        headline = "🟢 You Are Cheaper (Like-for-Like)"
        summary = (
            f"On a like-for-like basis, <b>{you_label}</b> is typically cheaper than "
            f"<b>{market_label}</b> by <b>R {typical_rand_diff:,.2f} per litre</b>."
        )
    else:
        headline = "🟡 Price Parity (Like-for-Like)"
        summary = (
            f"On a like-for-like basis, pricing is broadly aligned between "
            f"<b>{you_label}</b> and <b>{market_label}</b>."
        )

    context = (
        "This view excludes cross-product comparisons and reflects an apples-to-apples "
        "position suitable for direct pricing decisions."
    )

else:
    typical_rand_diff = df_compare["A vs You (R)"].median()
    headline = f"📊 Overall Market Position ({positioning_label.title()})"
    summary = (
        f"When all filtered products are considered together, the typical (median) "
        f"difference is <b>R {typical_rand_diff:,.2f} per litre</b> relative to "
        f"<b>{you_label}</b>."
    )
    context = (
        "This overall view is exploratory and may include a mix of product types and "
        "specifications. Use Like-for-Like for decision-grade comparisons."
    )

st.markdown(
    f"""
    <div style="
        background-color:#111827;
        padding:20px;
        border-radius:10px;
        border-left:6px solid #6366f1;
        margin-top:20px;
        margin-bottom:20px;
    ">
        <h3 style="margin-top:0;">{headline}</h3>
        <p>{summary}</p>
        <p style="color:#9ca3af;font-size:0.9em;">{context}</p>
    </div>
    """,
    unsafe_allow_html=True
)

# ------------------------------------------------------------
# Supporting Pricing Assessment
avg_pct_diff = df_compare["A vs You (%)"].mean() if not df_compare.empty else 0

pricing_status = (
    "🟢 Competitive"
    if avg_rand_diff > -100
    else "🟠 Premium"
    if avg_rand_diff > -400
    else "🔴 High-Risk Premium"
)

st.markdown(
    f"""
    <div style="
        background-color:#111827;
        padding:20px;
        border-radius:10px;
        border-left:6px solid #6366f1;
        margin-top:20px;
        margin-bottom:20px;
    ">
    <h3 style="margin-top:0;">📊 Price Comparison Insight</h3>

    <p>
    At <b>R {MyPrice:,.2f} per litre</b>, this view compares you against <b>{market_label}</b>.
    </p>

    <p>
    Average position: <b>R {avg_rand_diff:,.2f} per litre</b> vs <b>{you_label}</b>
    (<b>{avg_pct_diff:.2f}%</b>).
    </p>

    <ul>
        <li><b>{higher_count}</b> items priced higher than {you_label}</li>
        <li><b>{lower_count}</b> items priced cheaper than {you_label}</li>
        <li><b>{same_count}</b> items matching {you_label}</li>
    </ul>

    <h4>🔎 Pricing Assessment</h4>
    <p>Your current pricing position is classified as:</p>
    <h3>{pricing_status}</h3>
    </div>
    """,
    unsafe_allow_html=True
)

# ------------------------------------------------------------
# Charts
price_df = (
    df_compare
    .groupby("Source", as_index=False)
    .agg({"PricePerLitre": "median", "MyPrice": "median"})
)

st.subheader("Source Comparison")

chart_df = (
    df_compare.groupby("Source", as_index=False)
    .agg({"A vs You (R)": "mean", "A vs You (%)": "mean"})
    .sort_values("A vs You (R)", ascending=False)
)

chart_df["A vs You (%)"] = chart_df["A vs You (%)"].clip(-200, 200)

left, right = st.columns(2)

fig_r = px.bar(
    chart_df,
    x="Source",
    y="A vs You (R)",
    title="Average Price Difference (R per Litre)",
    template="plotly_dark",
    text="A vs You (R)"
)
fig_r.update_traces(texttemplate="R %{text:,.2f}", textposition="outside")
fig_r.add_hline(
    y=0,
    line_dash="dash",
    line_color="#FFFFFF",
    line_width=3,
    layer="above",
    annotation_text=f"Your Price (R {MyPrice:,.2f})",
    annotation_position="top left",
    annotation_font_color="white",
    annotation_bgcolor="rgba(0,0,0,0.6)"
)
fig_r.update_layout(xaxis_tickangle=-30)
left.plotly_chart(fig_r, use_container_width=True)

fig_p = px.bar(
    chart_df,
    x="Source",
    y="A vs You (%)",
    title="Average Price Difference (%)",
    template="plotly_dark",
    text="A vs You (%)"
)
fig_p.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
fig_p.add_hline(
    y=0,
    line_dash="dash",
    line_color="#FFFFFF",
    line_width=3,
    layer="above",
    annotation_text="Your Price (0%)",
    annotation_position="top left",
    annotation_font_color="white",
    annotation_bgcolor="rgba(0,0,0,0.6)"
)
fig_p.update_layout(xaxis_tickangle=-30)
right.plotly_chart(fig_p, use_container_width=True)

st.subheader("Prices shown are Rand per litre. Lower values represent better value.")

fig_abs = px.bar(
    price_df,
    x="Source",
    y=["PricePerLitre", "MyPrice"],
    barmode="group",
    template="plotly_dark",
    labels={"value": "Rand per Litre (R)", "variable": "Price Type"}
)
fig_abs.update_layout(legend_title_text="", xaxis_tickangle=-30)
fig_abs.update_traces(texttemplate="R %{y:,.2f}", textposition="outside")
st.plotly_chart(fig_abs, use_container_width=True)

# ------------------------------------------------------------
# Executive Table
st.subheader("Detailed Comparison Results")

best_value_price = df_compare["PricePerLitre"].min()
df_compare["BestValue"] = df_compare["PricePerLitre"].apply(
    lambda x: "🏆 Best Value" if x == best_value_price else ""
)

base_cols = [
    "Baseline",
    "BestValue",
    "Category",
    "SubCategory",
    "ProductDescription",
    "ColorSearch",
    "CanSize",
    "PricePerLitre",
    "MyPrice",
    "A vs You (R)",
    "A vs You (%)",
    "Source",
    "PricingStatus",
    "Exec Insight"
]

optional_cols = [c for c in ["DescriptionSearch"] if c in df_compare.columns]
cols_to_show = []
for c in base_cols:
    cols_to_show.append(c)
    if c == "ColorSearch" and optional_cols:
        cols_to_show.extend(optional_cols)

df_output = df_compare[cols_to_show].rename(columns={
    "SubCategory": "Product",
    "ProductDescription": "Description",
    "Source": "Source Name"
})

df_output["A vs You (R)"] = df_output["A vs You (R)"].apply(lambda x: f"R {x:,.2f}")
df_output["A vs You (%)"] = df_output["A vs You (%)"].apply(lambda x: f"{x:.2f}%")

def highlight_rands(val):
    val = float(val.replace("R", "").replace(",", ""))
    if val > 0:
        return "background-color:#d4f4dd;color:#0f5132"   # Green
    elif val < 0:
        return "background-color:#f8d7da;color:#842029"   # Red
    else:
        return "background-color:#fff3cd;color:#664d03"   # Amber

def highlight_baseline_row(row):
    return ["background-color:#0b1220;" if row.get("Baseline") == "⭐ Baseline" else "" for _ in row]

styled_df = (
    df_output.style
    .applymap(highlight_rands, subset=["A vs You (R)"])
    .apply(highlight_baseline_row, axis=1)
)

st.dataframe(styled_df, use_container_width=True)

# ------------------------------------------------------------
# Comparison Scope Card
def bullet_list_with_counts(series, suffix=""):
    counts = series.dropna().value_counts().sort_index()
    return "".join([
        f"<li>{idx}{suffix} <span style='color:#9ca3af;'>({cnt})</span></li>"
        for idx, cnt in counts.items()
    ])

scope_categories = df_compare["Category"]
scope_subcats = df_compare["SubCategory"]
scope_sources = df_compare["Source"]
scope_cansizes = df_compare["CanSize"]

st.markdown(
    f"""
    <div style="
        background-color:#111827;
        padding:20px;
        border-radius:10px;
        border-left:6px solid #38bdf8;
        margin-top:20px;
        margin-bottom:20px;
    ">
    <h3 style="margin-top:0;">🔎 Comparison Scope (Based on Displayed Results)</h3>
    <p style="color:#9ca3af;margin-top:-8px;">
        Scope mode: <b>{scope_option}</b>
    </p>

    <b>All Categories Displayed</b>
    <ul>{bullet_list_with_counts(scope_categories)}</ul>

    <b>All SubCategories Displayed</b>
    <ul>{bullet_list_with_counts(scope_subcats)}</ul>

    <b>All Sources Displayed</b>
    <ul>{bullet_list_with_counts(scope_sources)}</ul>

    <b>All Can Sizes Displayed</b>
    <ul>{bullet_list_with_counts(scope_cansizes, " L")}</ul>
    </div>
    """,
    unsafe_allow_html=True
)

# ------------------------------------------------------------
# Export
st.subheader("Export Comparison Results")

export_df = df_compare.copy()
export_df["A vs You (%)"] = export_df["A vs You (%)"].round(2)
export_df["A vs You (R)"] = export_df["A vs You (R)"].round(2)

csv = export_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Comparison as Excel (CSV)",
    data=csv,
    file_name="price_comparison_results.csv",
    mime="text/csv"
)