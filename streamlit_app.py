import streamlit as st
import pandas as pd
import altair as alt
import numpy as np

st.set_page_config(
    page_title="Tokyo Airbnb Listings Dashboard",
    page_icon="🏙️",
    layout="wide"
)

st.title("Tokyo Airbnb Listings Dashboard")

st.write(
    "This dashboard explores host responsiveness, pricing patterns, and availability "
    "in Tokyo Airbnb listings using the Inside Airbnb dataset."
)

@st.cache_data
def load_data():
    df = pd.read_csv("data/tokyo_airbnb_listings.csv")
    return df

def clean_data(df):
    df = df.copy()

    # Clean price column
    df["price_clean"] = (
        df["price"]
        .replace(r"[\¥$,]", "", regex=True)
    )
    df["price_clean"] = pd.to_numeric(df["price_clean"], errors="coerce")

    # Superhost label
    df["superhost_status"] = df["host_is_superhost"].map({
        "t": "Superhost",
        "f": "Non-superhost"
    })

    # Response time grouping
    def response_group(x):
        if x == "within an hour":
            return "Within an hour"
        elif x == "within a few hours":
            return "Within a few hours"
        elif x in ["within a day", "a few days or more"]:
            return "Within a day or longer"
        else:
            return np.nan

    df["response_time_grouped"] = df["host_response_time"].apply(response_group)

    # Guest capacity grouping
    def capacity_group(x):
        if pd.isna(x):
            return np.nan
        elif x <= 2:
            return "1-2 guests"
        elif x <= 4:
            return "3-4 guests"
        elif x <= 6:
            return "5-6 guests"
        else:
            return "7+ guests"

    df["capacity_group"] = df["accommodates"].apply(capacity_group)

    return df

df = load_data()
df = clean_data(df)

st.sidebar.header("Filters")

room_types = sorted(df["room_type"].dropna().unique())

selected_room_types = st.sidebar.multiselect(
    "Select room type",
    options=room_types,
    default=room_types
)

price_max = int(df["price_clean"].quantile(0.99))

selected_price_range = st.sidebar.slider(
    "Select price range (JPY)",
    min_value=0,
    max_value=price_max,
    value=(0, price_max),
    step=1000
)

filtered_df = df[
    (df["room_type"].isin(selected_room_types)) &
    (df["price_clean"].between(selected_price_range[0], selected_price_range[1]))
]

col1, col2, col3 = st.columns(3)

col1.metric("Total Listings", f"{len(filtered_df):,}")
col2.metric("Median Price", f"¥{filtered_df['price_clean'].median():,.0f}")
col3.metric("Median Availability", f"{filtered_df['availability_90'].median():.0f} days")

with st.expander("View dataset preview"):
    st.dataframe(filtered_df.head())
    st.write(f"Number of listings: {len(filtered_df):,}")


st.header("1. Host Response Time and Communication Scores")

host_summary = (
    filtered_df
    .dropna(subset=[
    "response_time_grouped",
    "superhost_status",
    "review_scores_communication"
    ])
    .groupby(["response_time_grouped", "superhost_status"])
    .agg(
        avg_communication_score=("review_scores_communication", "mean"),
        listing_count=("review_scores_communication", "count")
    )
    .reset_index()
)

response_order = [
    "Within an hour",
    "Within a few hours",
    "Within a day or longer"
]

host_chart = alt.Chart(host_summary).mark_bar(size=40).encode(
    x=alt.X(
        "response_time_grouped:N",
        title="Host Response Time",
        sort=response_order,
        axis  = alt.Axis(
            labelAngle = 0,
            labelLimit =220,
            labelPadding = 10,
            titlePadding = 25
            )
    ),
    y=alt.Y(
        "avg_communication_score:Q",
        title="Average Communication Score",
        scale=alt.Scale(domain=[4.5, 5.0])
    ),
    y2=alt.Y2(datum=4.5),
    color=alt.Color(
        "superhost_status:N",
        title="Host Type",
        scale=alt.Scale(
            domain=["Non-superhost", "Superhost"],
            range=["#B8A7D9", "#F7AFC3"]
        )
    ),
    xOffset=alt.XOffset("superhost_status:N"),
    tooltip=[
        alt.Tooltip("response_time_grouped:N", title="Response Time"),
        alt.Tooltip("superhost_status:N", title="Host Type"),
        alt.Tooltip("avg_communication_score:Q", title="Avg Communication Score", format=".2f"),
        alt.Tooltip("listing_count:Q", title="Number of Listings")
    ]
).properties(
    height=420,
    padding = {'bottom':40}
)

st.altair_chart(host_chart, use_container_width=True)

st.caption(
"Superhosts tend to receive higher communication scores across response-time groups. "
"Scores are generally high overall, so small differences should be interpreted carefully."
)

st.header("2. Median Price by Room Type and Guest Capacity")

price_df = filtered_df.dropna(
    subset=["price_clean", "room_type", "capacity_group"]
).copy()

# Remove extreme price outliers for readability
price_df = price_df[
    price_df["price_clean"] <= price_df["price_clean"].quantile(0.99)
]

min_count = st.slider(
    "Minimum listings per price group",
    min_value=1,
    max_value=100,
    value=20,
    step=1
)

price_summary = (
    price_df
    .groupby(["capacity_group", "room_type"])
    .agg(
        median_price=("price_clean", "median"),
        listing_count=("price_clean", "count")
    )
    .reset_index()
)

price_summary = price_summary[
    price_summary["listing_count"] >= min_count
]

capacity_order = ["1-2 guests", "3-4 guests", "5-6 guests", "7+ guests"]

base = alt.Chart(price_summary).encode(
    x=alt.X(
        "capacity_group:N",
        title="Guest Capacity",
        sort=capacity_order,
        axis=alt.Axis(labelAngle=0)
    ),
    y=alt.Y(
        "room_type:N",
        title="Room Type"
    )
)

heatmap = base.mark_rect().encode(
    color=alt.Color(
        "median_price:Q",
        title="Median Price (JPY)",
        scale=alt.Scale(
            range=["#EEF2F6", "#A7C7E7", "#5B6FA6", "#1F2A5C"]
        )
    ),
    tooltip=[
        alt.Tooltip("capacity_group:N", title="Guest Capacity"),
        alt.Tooltip("room_type:N", title="Room Type"),
        alt.Tooltip("median_price:Q", title="Median Price (JPY)", format=",.0f"),
        alt.Tooltip("listing_count:Q", title="Number of Listings")
    ]
)

labels = base.mark_text(
    fontSize=11,
    fontWeight="bold"
).encode(
    text=alt.Text("median_price:Q", format=",.0f"),
    color=alt.condition(
        alt.datum.median_price > 20000,
        alt.value("white"),
        alt.value("#222222")
    )
)

price_chart = (heatmap + labels).properties(
    height=340
)

st.altair_chart(price_chart, use_container_width=True)

st.caption(
    "Median price generally increases with guest capacity. "
    "Blank cells may appear when a room type and capacity group has fewer listings than the selected minimum count."
)

st.header("3. Availability in the Next 90 Days by Room Type")

availability_df = filtered_df.dropna(
    subset=["availability_90", "room_type"]
).copy()

availability_bins = st.slider(
    "Number of bins for availability histogram",
    min_value=10,
    max_value=40,
    value=20,
    step=5
)

room_type_select = alt.selection_point(
    fields=["room_type"],
    empty="all"
)

room_type_bar = alt.Chart(availability_df).mark_bar().encode(
    x=alt.X(
        "count():Q",
        title="Number of Listings"
    ),
    y=alt.Y(
        "room_type:N",
        title="Room Type",
        sort="-x"
    ),
    color=alt.condition(
        room_type_select,
        alt.Color(
            "room_type:N",
            legend=None,
            scale=alt.Scale(
                domain=["Entire home/apt", "Private room", "Hotel room", "Shared room"],
                range=["#5B6FA6", "#B8A7D9", "#F7AFC3", "#8EC6A5"]
            )
        ),
        alt.value("#D9D9D9")
    ),
    tooltip=[
        alt.Tooltip("room_type:N", title="Room Type"),
        alt.Tooltip("count():Q", title="Number of Listings")
    ]
).add_params(
    room_type_select
).properties(
    height=220,
    title="Click a Room Type"
)

availability_hist = alt.Chart(availability_df).mark_bar(
    color="#5B6FA6"
).encode(
    x=alt.X(
        "availability_90:Q",
        bin=alt.Bin(maxbins=availability_bins),
        title="Available Days in Next 90 Days"
    ),
    y=alt.Y(
        "count():Q",
        title="Number of Listings"
    ),
    tooltip=[
        alt.Tooltip("count():Q", title="Number of Listings")
    ]
).transform_filter(
    room_type_select
).properties(
    height=330,
    title="Availability Distribution for Selected Room Type"
)

linked_availability_chart = alt.vconcat(
    room_type_bar,
    availability_hist
).resolve_scale(
    color="independent"
)

st.altair_chart(linked_availability_chart, use_container_width=True)

st.caption(
    "Click a room type in the top chart to update the availability histogram below. "
    "This linked view helps compare how availability patterns differ by listing type. "
    "Low availability may reflect strong booking activity, host calendar restrictions, or both."
)