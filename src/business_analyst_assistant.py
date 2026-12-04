
import os
import pandas as pd
import streamlit as st


def render_business_analyst_assistant(
    orders,
    items,
    filtered_orders,
    outputs_dir
):
    st.divider()
    st.header("🤖 Business Analyst Assistant")

    st.caption(
        "Ask supported business questions and explore data-backed findings "
        "from the Revenue Recovery Command Center."
    )

    if filtered_orders.empty:
        st.warning("No orders match the current dashboard filters.")
        return

    visible_order_ids = filtered_orders["order_id"].unique()

    visible_items = items[
        items["order_id"].isin(visible_order_ids)
    ].copy()

    visible_customers = filtered_orders[
        "customer_id"
    ].dropna().unique()

    questions = [
        "Select a business question...",
        "Give me an overall business summary",
        "Which categories have the highest refunds?",
        "What are the main return reasons?",
        "How is delivery performance?",
        "Which payment method is most commonly used?",
        "How are customers segmented?",
        "How many customers have high recovery priority?",
        "What business actions should management consider?"
    ]

    selected_question = st.selectbox(
        "Choose a business question",
        questions,
        key="business_analyst_question"
    )

    custom_question = st.text_input(
        "Or type your own question",
        placeholder="Example: Which category has the highest refund amount?",
        key="business_analyst_custom_question"
    )

    question = (
        custom_question.strip()
        if custom_question.strip()
        else selected_question
    )

    if question == questions[0] or not question:
        st.info("Select or enter a question to get started.")
        return

    q = question.lower()

    st.subheader("Business Analyst Response")

    # 1. Overall business summary
    if any(word in q for word in ["overall", "summary", "business summary"]):
        total_orders = filtered_orders["order_id"].nunique()
        total_customers = filtered_orders["customer_id"].nunique()
        order_value = filtered_orders["order_value"].sum()
        amount_paid = filtered_orders["amount_paid"].sum()
        refunds = visible_items["refund_amount"].sum()

        c1, c2, c3 = st.columns(3)
        c1.metric("Orders", f"{total_orders:,}")
        c2.metric("Customers", f"{total_customers:,}")
        c3.metric("Order Value", f"₹{order_value:,.0f}")

        c4, c5 = st.columns(2)
        c4.metric("Amount Paid", f"₹{amount_paid:,.0f}")
        c5.metric("Recorded Refunds", f"₹{refunds:,.0f}")

        st.success(
            f"The filtered business data contains {total_orders:,} orders "
            f"from {total_customers:,} customers. Recorded refunds are "
            f"₹{refunds:,.0f}. These are historical recorded amounts, "
            "not confirmed recoverable revenue."
        )

    # 2. Refunds by category
    elif "refund" in q or "category" in q:
        if "category" not in visible_items.columns:
            st.warning("Category information is unavailable.")
            return

        result = (
            visible_items.groupby("category")["refund_amount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )

        st.dataframe(result, use_container_width=True, hide_index=True)

        if not result.empty:
            top = result.iloc[0]
            st.success(
                f"{top['category']} has the highest recorded refund "
                f"amount: ₹{top['refund_amount']:,.0f}."
            )
            st.info(
                "Management action: investigate product quality, "
                "seller performance and return reasons in this category."
            )

    # 3. Return reasons
    elif "return" in q or "reason" in q:
        result = (
            visible_items["return_reason"]
            .dropna()
            .value_counts()
            .head(10)
            .rename_axis("Return Reason")
            .reset_index(name="Count")
        )

        if result.empty:
            st.info("No return-reason records are available.")
        else:
            st.dataframe(result, use_container_width=True, hide_index=True)
            st.success(
                f"The most common recorded return reason is "
                f"{result.iloc[0]['Return Reason']}."
            )

    # 4. Delivery performance
    elif "delivery" in q or "late" in q:
        delivery_data = filtered_orders[
            filtered_orders["is_late_delivery"].notna()
        ]

        if delivery_data.empty:
            st.info("No delivery records are available.")
        else:
            late_orders = delivery_data["is_late_delivery"].astype(bool).sum()
            total = len(delivery_data)
            rate = late_orders / total * 100

            c1, c2, c3 = st.columns(3)
            c1.metric("Orders with Delivery Data", f"{total:,}")
            c2.metric("Late Orders", f"{late_orders:,}")
            c3.metric("Late Delivery Rate", f"{rate:.2f}%")

            st.success(
                f"{rate:.2f}% of orders with delivery data were late."
            )
            st.info(
                "Management action: review courier performance, "
                "regional delivery delays and promised delivery timelines."
            )

    # 5. Payment methods
    elif "payment" in q:
        result = (
            filtered_orders["payment_method"]
            .value_counts()
            .rename_axis("Payment Method")
            .reset_index(name="Orders")
        )

        st.dataframe(result, use_container_width=True, hide_index=True)

        if not result.empty:
            st.success(
                f"{result.iloc[0]['Payment Method']} is the most commonly "
                "used payment method in the filtered data."
            )

    # 6. Customer segmentation
    elif "segment" in q:
        path = os.path.join(outputs_dir, "customer_segments.csv")

        if not os.path.exists(path):
            st.warning("Customer segmentation output was not found.")
            return

        df = pd.read_csv(path)
        df = df[df["customer_id"].isin(visible_customers)]

        if "segment" not in df.columns:
            st.warning("Segment labels are unavailable in the output.")
            return

        result = (
            df["segment"]
            .value_counts()
            .rename_axis("Customer Segment")
            .reset_index(name="Customers")
        )

        st.dataframe(result, use_container_width=True, hide_index=True)
        st.success(
            f"{len(df):,} segmented customers match the current filters."
        )

    # 7. Recovery priority
    elif "priority" in q or "recovery" in q:
        path = os.path.join(
            outputs_dir,
            "customer_recovery_priority.csv"
        )

        if not os.path.exists(path):
            st.warning("Recovery priority output was not found.")
            return

        df = pd.read_csv(path)
        df = df[df["customer_id"].isin(visible_customers)]

        result = (
            df["priority"]
            .value_counts()
            .reindex(["High", "Medium", "Low"], fill_value=0)
            .rename_axis("Priority")
            .reset_index(name="Customers")
        )

        st.dataframe(result, use_container_width=True, hide_index=True)

        high_count = int(
            (df["priority"] == "High").sum()
        )

        st.success(
            f"{high_count:,} customers are classified as High Priority "
            "in the current filtered data."
        )

        st.caption(
            "Priority is based on historical RFM behaviour. "
            "It is not a prediction of customer response or revenue recovery."
        )

    # 8. Business recommendations
    elif any(word in q for word in ["action", "recommend", "management"]):
        refunds = (
            visible_items.groupby("category")["refund_amount"]
            .sum()
            .sort_values(ascending=False)
        )

        delivery_data = filtered_orders[
            filtered_orders["is_late_delivery"].notna()
        ]

        st.markdown("**Recommended areas for management review**")

        if not refunds.empty:
            st.write(
                f"1. Investigate refund patterns in **{refunds.index[0]}**, "
                f"the highest-refund category in the filtered data."
            )

        if not delivery_data.empty:
            late_rate = (
                delivery_data["is_late_delivery"].astype(bool).mean() * 100
            )
            st.write(
                f"2. Review delivery operations. The late-delivery rate "
                f"is **{late_rate:.2f}%**."
            )

        st.write(
            "3. Review High Priority customers for suitable retention "
            "campaigns before allocating recovery resources."
        )

        st.write(
            "4. Investigate unusual orders manually. An anomaly flag "
            "does not establish fraud or an error."
        )

    else:
        st.warning(
            "I could not match that question to a supported analysis. "
            "Try asking about revenue, refunds, returns, delivery, "
            "payment, customer segments or recovery priority."
        )

    st.caption(
        "Assistant type: rule-based analytical Q&A. "
        "Responses are generated from the loaded business data and "
        "existing analysis outputs; they are not generated by an external LLM."
    )
