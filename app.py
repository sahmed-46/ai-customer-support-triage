import pandas as pd
import streamlit as st

from src.triage import triage_ticket
from src.utils import (
    triage_result_to_dict,
    save_single_result,
    save_batch_results,
    find_ticket_column
)


st.set_page_config(
    page_title="AI Customer Support Case Triage",
    page_icon="🎧",
    layout="wide"
)


st.title("🎧 AI Customer Support Case Triage")

st.write(
    "Paste a customer support ticket or upload a CSV file. "
    "The AI will categorize the issue, assign priority, detect sentiment, route the case, "
    "and suggest a response."
)


tab1, tab2, tab3 = st.tabs(
    ["Single Ticket", "Batch CSV Triage", "About Project"]
)


with tab1:
    st.header("Single Ticket Triage")

    example_ticket = "My order hasn't arrived and nobody is responding."

    ticket_text = st.text_area(
        "Customer Ticket",
        value=example_ticket,
        height=180
    )

    if st.button("Triage Ticket", type="primary"):
        if not ticket_text.strip():
            st.warning("Please enter a customer ticket.")
        else:
            try:
                with st.spinner("Analyzing ticket..."):
                    result = triage_ticket(ticket_text)
                    save_path = save_single_result(ticket_text, result)

                st.success("Ticket triaged successfully.")

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Category", result.category)

                with col2:
                    st.metric("Priority", result.priority)

                with col3:
                    st.metric("Sentiment", result.sentiment)

                with col4:
                    st.metric("Route To", result.route_to)

                st.subheader("Detected Language")
                st.write(result.detected_language)

                st.subheader("Translated Ticket")
                st.write(result.translated_ticket)

                st.subheader("Summary")
                st.write(result.summary)

                st.subheader("Human Review Required")
                if result.requires_human_review:
                    st.error("Yes — human review is required.")
                else:
                    st.success("No — standard handling is acceptable.")

                st.subheader("Suggested Response")
                st.write(result.suggested_response)

                st.info(f"Saved result to `{save_path}`")

            except Exception as e:
                st.error(f"Something went wrong: {e}")


with tab2:
    st.header("Batch CSV Triage")

    st.write(
        "Upload a CSV file containing customer tickets. "
        "The app will try to find the ticket text column automatically."
    )

    uploaded_file = st.file_uploader(
        "Upload CSV",
        type=["csv"]
    )

    max_rows = st.number_input(
        "Maximum rows to process",
        min_value=1,
        max_value=100,
        value=10,
        step=1
    )

    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)

        st.subheader("CSV Preview")
        st.dataframe(df.head())

        detected_ticket_column = find_ticket_column(df)

        if detected_ticket_column:
            st.success(f"Detected ticket column: `{detected_ticket_column}`")
        else:
            st.warning("Could not automatically detect the ticket column.")

        ticket_column = st.selectbox(
            "Select ticket text column",
            options=df.columns,
            index=list(df.columns).index(detected_ticket_column)
            if detected_ticket_column in df.columns
            else 0
        )

        if st.button("Run Batch Triage", type="primary"):
            try:
                rows_to_process = df.head(max_rows)
                results = []

                progress_bar = st.progress(0)

                for index, row in rows_to_process.iterrows():
                    ticket = str(row[ticket_column])

                    if not ticket.strip() or ticket.lower() == "nan":
                        continue

                    result = triage_ticket(ticket)
                    result_dict = triage_result_to_dict(ticket, result)

                    result_dict["source_row"] = index
                    results.append(result_dict)

                    progress = len(results) / len(rows_to_process)
                    progress_bar.progress(progress)

                if not results:
                    st.warning("No valid tickets were processed.")
                else:
                    results_df = pd.DataFrame(results)
                    save_path = save_batch_results(results)

                    st.success("Batch triage completed.")

                    st.subheader("Batch Results")
                    st.dataframe(results_df)

                    st.download_button(
                        label="Download Results CSV",
                        data=results_df.to_csv(index=False),
                        file_name="triage_results.csv",
                        mime="text/csv"
                    )

                    st.info(f"Saved batch results to `{save_path}`")

            except Exception as e:
                st.error(f"Something went wrong during batch triage: {e}")


with tab3:
    st.header("About This Project")

    st.markdown(
        """
        This project demonstrates an AI-powered customer support case triage workflow.

        The system takes unstructured customer messages and turns them into structured support cases.

        It uses AI to:

        - Detect the ticket language
        - Translate the ticket meaning into English
        - Categorize the issue
        - Assign priority
        - Detect sentiment
        - Route the case to the correct team
        - Generate a suggested agent response

        It also uses rule-based automation for high-risk cases such as fraud, chargebacks, legal threats, or manager escalations.

        This project is conceptually related to Salesforce Service Cloud, Einstein Case Classification, and Agentforce-style support automation.
        """
    )