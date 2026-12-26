import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl Analysis",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl Analysis")
st.subheader("Business Performance Dashboard")

st.markdown("""
Analysis of Zippto's Night Owl grocery delivery initiative.
Night hours: 12 AM – 4 AM IST.
""")

# Executive Overview
st.header("Executive Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Delivered Orders", "316,981")
col2.metric("Night Orders", "29,343")
col3.metric("Night Average GMV", "₹475.08")
col4.metric("Repeat Customer Rate", "85.72%")

# City Performance
st.header("City Performance")

city_data = pd.DataFrame({
    "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
    "GMV": [
        32123771.74,
        29164027.49,
        17017372.66,
        16815852.52
    ]
})

fig_city = px.bar(
    city_data,
    x="City",
    y="GMV",
    title="GMV by City",
    text_auto=".2s"
)

st.plotly_chart(fig_city, use_container_width=True)

# Night vs Day
st.header("Night vs Day Performance")

performance = pd.DataFrame({
    "Metric": [
        "Average GMV per Order",
        "On-time Delivery (%)",
        "Contribution per Order (₹)",
        "Refund Rate (%)"
    ],
    "Night": [475.08, 80.31, -21.52, 2.72],
    "Day": [575.30, 66.58, 97.17, 1.81]
})

st.dataframe(performance, use_container_width=True)

fig_comparison = px.bar(
    performance,
    x="Metric",
    y=["Night", "Day"],
    barmode="group",
    title="Night vs Day Comparison"
)

st.plotly_chart(fig_comparison, use_container_width=True)

# Experiment Analysis
st.header("Free Delivery Experiment")

col1, col2, col3 = st.columns(3)

col1.metric("Control Orders/User", "0.6501")
col2.metric("Treatment Orders/User", "0.7467")
col3.metric("Overall Lift", "+14.85%")

st.write("95% Confidence Interval: 10.09% to 19.83%")
st.write("Welch's t-test p-value: 1.66 × 10⁻¹⁰")
st.write("Final-week lift: -0.03%")

# Recommendations
st.header("Business Recommendations")

st.markdown("""
1. Improve night-time contribution margins before expansion.
2. Investigate high night-time costs, particularly in Hyderabad.
3. Reduce night-time refunds.
4. Use targeted promotions instead of universal free delivery.
5. Monitor long-term profitability before expanding Night Owl.
""")

st.success("Zippto Night Owl Analysis completed.")
st.caption("Data Analyst Build Assignment | December 2026")