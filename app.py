import streamlit as st
import pandas as pd
from parser import extract_text_from_pdf
from extractor import extract_criteria, extract_bidder_info, evaluate

st.set_page_config(page_title="Tender Evaluation AI", layout="wide")

st.title("📄 AI Tender Evaluation System")

tender_file = st.file_uploader("📌 Upload Tender PDF", type=["pdf"])
bidder_files = st.file_uploader("📂 Upload Bidder PDFs", type=["pdf"], accept_multiple_files=True)

if st.button("🚀 Run Evaluation"):
    if tender_file and bidder_files:

        st.success("Processing documents...")

        tender_text = extract_text_from_pdf(tender_file)
        criteria = extract_criteria(tender_text)

        for bidder in bidder_files:
            st.divider()
            st.subheader(f"🏢 {bidder.name}")

            bidder_text = extract_text_from_pdf(bidder)
            bidder_data = extract_bidder_info(bidder_text)

            results = evaluate(criteria, bidder_data)

            # Overall status
            status = results["overall_status"]

            if status == "Eligible":
                st.success(f"✅ Overall Status: {status}")
            elif status == "Not Eligible":
                st.error(f"❌ Overall Status: {status}")
            else:
                st.warning(f"⚠️ Overall Status: {status}")

            # Table
            df = pd.DataFrame(results["details"])

            st.subheader("📊 Detailed Evaluation")
            st.dataframe(df, use_container_width=True)

            # Explanation
            with st.expander("🔍 Detailed Explanation"):
                for row in results["details"]:
                    st.write(f"""
                    **Criterion:** {row['criterion']}  
                    **Expected:** {row['expected']}  
                    **Actual:** {row['actual']}  
                    **Status:** {row['status']}  
                    **Reason:** {row['reason']}  
                    **Confidence:** {row['confidence']}%
                    """)