import pandas as pd
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/compare"

st.set_page_config(
    page_title="AI Procurement Automation",
    page_icon="📊",
    layout="wide"
)

st.title("AI Procurement Automation")

st.write(
    "Upload supplier quotations and compare prices "
    "with AI-powered recommendations."
)

uploaded_files = st.file_uploader(
    "Upload supplier quotation PDFs",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_files:
    st.subheader("Uploaded Quotations")

    for file in uploaded_files:
        st.write(f"📄 {file.name}")

    st.success(f"{len(uploaded_files)} file(s) uploaded successfully.")

    if len(uploaded_files) >= 2:

        if st.button("Compare Quotations"):

            files = [
                (
                    "files",
                    (file.name, file.getvalue(), "application/pdf")
                )
                for file in uploaded_files
            ]

            with st.spinner("Analyzing supplier quotations..."):

                try:
                    response = requests.post(
                        API_URL,
                        files=files,
                        timeout=300
                    )

                    
                    if response.status_code == 200:
                        result = response.json()

                        st.success("Comparison completed successfully!")

                        # AI Recommendation
                        analysis = result["analysis"]

                        st.subheader("AI Supplier Recommendation")

                        st.success(
                            f"Recommended Supplier: {analysis['recommended_supplier']}"
                        )

                        st.write(analysis["reasoning"])

                        # Key financial metrics
                        st.subheader("Financial Overview")

                        col1, col2, col3 = st.columns(3)

                        recommended = next(
                            (
                                supplier
                                for supplier in result["comparison"]
                                if supplier["supplier"] == analysis["recommended_supplier"]
                            ),
                            None
                        )

                        if recommended:
                            col1.metric(
                                "Recommended Quotation",
                                f"AED {recommended['total_amount']:,.2f}"
                            )

                        col2.metric(
                            "Potential Savings",
                            f"AED {float(analysis['cost_savings']):,.2f}"
                        )

                        col3.metric(
                            "Suppliers Compared",
                            result["files_processed"]
                        )

                        # Supplier Comparison Table
                        st.subheader("Supplier Comparison")

                        comparison_df = pd.DataFrame(result["comparison"])

                        display_columns = [
                            "supplier",
                            "total_amount",
                            "delivery_days",
                            "payment_terms",
                            "validation_status"
                        ]

                        display_df = comparison_df[display_columns].rename(
                            columns={
                                "supplier": "Supplier",
                                "total_amount": "Total Price (AED)",
                                "delivery_days": "Delivery",
                                "payment_terms": "Payment Terms",
                                "validation_status": "Validation"
                            }
                        )

                        st.dataframe(
                            display_df,
                            use_container_width=True,
                            hide_index=True
                        )

                        # Trade-offs and considerations
                        st.subheader("Trade-offs")

                        for trade_off in analysis["trade_offs"]:
                            st.write(f"- {trade_off}")

                        st.subheader("Considerations")

                        for consideration in analysis["considerations"]:
                            st.write(f"- {consideration}")

                    else:
                        st.error(f"Backend error: {response.text}")

                except requests.exceptions.RequestException as exc:
                    st.error(f"Unable to connect to backend: {exc}")

    else:
        st.warning("Please upload at least two quotation PDFs.")
