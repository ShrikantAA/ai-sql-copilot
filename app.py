import streamlit as st
from queries import (
    run_query,
    QUERY_KPIS,
    QUERY_CATEGORY_PERF,
    QUERY_TOP_PRODUCTS,
    QUERY_MONTHLY_GROWTH,
    QUERY_DISCOUNT_IMPACT,
    QUERY_REGIONAL_PERF,
)
from copilot import ask_copilot

# 1. Page configuration (must be the very first Streamlit command)
st.set_page_config(
    page_title="AI-Powered BI & SQL Copilot",
    layout="wide",
)

# 2. Header
st.title("AI-Powered Business Intelligence & SQL Copilot")
st.caption("Explore Superstore sales analytics or ask plain-English questions backed by SQLite.")

# 3. Create the two main tabs
tab1, tab2 = st.tabs(["Executive Dashboard", "AI SQL Copilot"])

# --- TAB 1: EXECUTIVE ANALYTICS DASHBOARD ---
with tab1:
    kpis = run_query(QUERY_KPIS).iloc[0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Sales", f"${kpis['total_sales']:,.0f}")
    col2.metric("Total Profit", f"${kpis['total_profit']:,.0f}")
    col3.metric("Total Orders", f"{int(kpis['total_orders']):,}")
    col4.metric("Profit Margin", f"{kpis['profit_margin_pct']:.2f}%")

    st.divider()

    left, right = st.columns(2)
    with left:
        st.subheader("Sales vs. Profit by Category")
        cat_df = run_query(QUERY_CATEGORY_PERF)
        st.bar_chart(cat_df.set_index("category")[["total_sales", "total_profit"]])

    with right:
        st.subheader("Monthly Sales Trend")
        monthly_df = run_query(QUERY_MONTHLY_GROWTH)
        st.line_chart(monthly_df.set_index("year_month")["total_sales"])

    left2, right2 = st.columns(2)
    with left2:
        st.subheader("Total Profit by Discount Tier")
        disc_df = run_query(QUERY_DISCOUNT_IMPACT)
        st.bar_chart(disc_df.set_index("discount_tier")["total_profit"])

    with right2:
        st.subheader("Regional Performance & AOV")
        reg_df = run_query(QUERY_REGIONAL_PERF)
        st.dataframe(reg_df, hide_index=True)

    st.subheader("Top 3 Most Profitable Products per Category")
    top_df = run_query(QUERY_TOP_PRODUCTS)
    st.dataframe(top_df, hide_index=True)

# --- TAB 2: AI SQL COPILOT ---
with tab2:
    st.subheader("Ask Your Database in Plain English")
    st.caption(
        "Try asking: 'Which sub-category lost the most money?' or "
        "'Show top 5 customers by total sales in the West region.'"
    )

    with st.form("copilot_form"):
        user_question = st.text_input(
            "Enter your business question:",
            placeholder="e.g., Which product category made the highest total profit?",
        )
        submitted = st.form_submit_button("Ask Copilot")

    if submitted:
        if not user_question.strip():
            st.warning("Please enter a question first.")
        else:
            with st.spinner("Generating SQL, checking safety rules, and querying database..."):
                result = ask_copilot(user_question)

            if result["error"]:
                st.error(result["error"])
            else:
                st.success(result["summary"])
                st.dataframe(result["df"], hide_index=True)

            with st.expander("View Generated SQL Query"):
                st.code(result["sql"], language="sql")