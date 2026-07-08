from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
print("API Key Loaded:", api_key is not None)

client = OpenAI(api_key=api_key)


import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Flight Price Analytics Dashboard", layout="wide")

st.title("✈ Flight Price Analytics Dashboard")

@st.cache_data
def load_data():
    return pd.read_csv("data/flights.csv")

data = load_data()

st.subheader("Dataset Preview")
st.dataframe(data)

st.sidebar.header("Filters")

airlines = st.sidebar.multiselect(
    "Airline",
    sorted(data["Airline"].unique()),
    default=sorted(data["Airline"].unique())
)

months = st.sidebar.multiselect(
    "Journey Month",
    sorted(data["Journey_Month"].unique()),
    default=sorted(data["Journey_Month"].unique())
)

filtered = data[
    data["Airline"].isin(airlines) &
    data["Journey_Month"].isin(months)
]

c1, c2, c3 = st.columns(3)
c1.metric("Flights", len(filtered))
c2.metric("Average Price", f"₹{filtered['Price'].mean():.0f}")
c3.metric("Max Price", f"₹{filtered['Price'].max():.0f}")

st.subheader("Filtered Data")
st.dataframe(filtered)

st.subheader("Average Price by Airline")
fig1 = px.bar(
    filtered.groupby("Airline", as_index=False)["Price"].mean(),
    x="Airline",
    y="Price"
)
st.plotly_chart(fig1, use_container_width=True)

st.subheader("Flights by Source")
fig2 = px.pie(filtered, names="Source")
st.plotly_chart(fig2, use_container_width=True)

st.subheader("Price vs Duration")
fig3 = px.scatter(
    filtered,
    x="Duration_Hours",
    y="Price",
    color="Airline",
    hover_data=["Source","Destination","Total_Stops"]
)
st.plotly_chart(fig3, use_container_width=True)

st.subheader("Average Price by Month")
fig4 = px.line(
    filtered.groupby("Journey_Month", as_index=False)["Price"].mean(),
    x="Journey_Month",
    y="Price",
    markers=True
)
st.plotly_chart(fig4, use_container_width=True)
# ======================================================
# 🤖 FlightGPT - Smart Travel Assistant (Offline AI)
# ======================================================

st.markdown("---")
st.header("🤖 FlightGPT - Smart Travel Assistant")

st.write("Ask questions like:")
st.markdown("""
- Which is the cheapest airline from Delhi to Mumbai?
- Which is the most expensive airline from Mumbai to Goa?
- Which is the fastest flight from Delhi to Bangalore?
- Compare airlines from Delhi to Mumbai
- Suggest the best flight from Chennai to Kolkata
- What is the average price from Delhi to Mumbai?
""")

question = st.text_input("Ask your question")

if st.button("Analyze"):

    q = question.lower().strip()

    # Detect source and destination
    source = None
    destination = None

    if "from" in q and "to" in q:

        src_text = q.split("from")[1].split("to")[0].strip()
        dest_text = q.split("to")[1].strip()

        for city in data["Source"].unique():
            if city.lower() == src_text:
                source = city
                break

        for city in data["Destination"].unique():
            if city.lower() == dest_text:
                destination = city
                break

    # Filter flights
    if source and destination:
        flights = data[
            (data["Source"] == source) &
            (data["Destination"] == destination)
        ]
    else:
        flights = data.copy()

    if flights.empty:
        st.error("No flights found for that route.")
    else:

        if "cheapest" in q or "lowest" in q:

            flight = flights.loc[flights["Price"].idxmin()]

            st.success(f"""
### 💰 Cheapest Flight

Airline: **{flight['Airline']}**

Route: **{flight['Source']} → {flight['Destination']}**

Price: **₹{flight['Price']}**

Duration: **{flight['Duration_Hours']} hrs**

Stops: **{flight['Total_Stops']}**
""")

        elif "expensive" in q or "highest" in q:

            flight = flights.loc[flights["Price"].idxmax()]

            st.success(f"""
### 💸 Most Expensive Flight

Airline: **{flight['Airline']}**

Route: **{flight['Source']} → {flight['Destination']}**

Price: **₹{flight['Price']}**

Duration: **{flight['Duration_Hours']} hrs**

Stops: **{flight['Total_Stops']}**
""")

        elif "fastest" in q:

            flight = flights.loc[flights["Duration_Hours"].idxmin()]

            st.success(f"""
### ⚡ Fastest Flight

Airline: **{flight['Airline']}**

Route: **{flight['Source']} → {flight['Destination']}**

Duration: **{flight['Duration_Hours']} hrs**

Price: **₹{flight['Price']}**
""")

        elif "average" in q:

            st.success(f"""
### 📊 Average Price

Average Fare: **₹{flights['Price'].mean():.2f}**
""")

        elif "compare" in q:

            comparison = flights.groupby("Airline").agg(
                Average_Price=("Price", "mean"),
                Average_Duration=("Duration_Hours", "mean")
            )

            st.subheader("✈ Airline Comparison")
            st.dataframe(comparison)

        elif "suggest" in q or "recommend" in q:

            cheapest = flights.loc[flights["Price"].idxmin()]
            fastest = flights.loc[flights["Duration_Hours"].idxmin()]

            st.success(f"""
## ✈ FlightGPT Recommendation

💰 Cheapest Airline:
**{cheapest['Airline']}**

Price: ₹{cheapest['Price']}

---

⚡ Fastest Airline:
**{fastest['Airline']}**

Duration: {fastest['Duration_Hours']} hrs

Price: ₹{fastest['Price']}

---

Choose **{cheapest['Airline']}** if your priority is saving money.

Choose **{fastest['Airline']}** if your priority is reaching faster.
""")

        else:

            st.info("""
Try asking:

• Which is the cheapest airline from Delhi to Mumbai?

• Which is the most expensive airline from Mumbai to Chennai?

• Which is the fastest flight from Delhi to Bangalore?

• Compare airlines from Mumbai to Chennai

• Suggest the best flight from Delhi to Goa
""")
