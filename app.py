import streamlit as st
from dotenv import load_dotenv
from datetime import datetime

from agents import (
    FeedbackAgent,
    GeminiTranslationAgent,
    ParsingAgent,
    RuleBasedTranslationAgent,
    ValidationAgent,
)

load_dotenv()

# ----------------- Streamlit App -----------------

st.set_page_config(page_title="SAS to PySpark Agentic Converter", layout="wide")
st.title("SAS to PySpark Agentic Converter")

# Initialize session logs if not present
if "logs" not in st.session_state:
    st.session_state.logs = []

# Tabs: Convert | History
tabs = st.tabs(["Convert", "History"])

with tabs[0]:
    # Upload SAS file
    uploaded_file = st.file_uploader("Upload your SAS script (.sas) file:", type=["sas"])

    if uploaded_file:
        sas_input = uploaded_file.read().decode("utf-8")
        st.text_area("SAS Code", sas_input, height=200)

        if st.button("Convert Code"):
            if not sas_input.strip():
                st.warning("Please upload a valid SAS script.")
            else:
                with st.spinner("Running all agents..."):
                    # Instantiate agents
                    parser = ParsingAgent()
                    rule_translator = RuleBasedTranslationAgent()
                    gemini_translator = GeminiTranslationAgent()
                    validator = ValidationAgent()
                    feedback = FeedbackAgent()

                    # Agent processing
                    parsed = parser.parse(sas_input)
                    rule_code = validator.validate(rule_translator.translate(parsed))
                    gemini_code = validator.validate(gemini_translator.translate(sas_input))
                    feedback_rule = feedback.collect_feedback(rule_code)
                    feedback_gemini = feedback.collect_feedback(gemini_code)

                # Save session log
                st.session_state.logs.append({
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "sas_code": sas_input,
                    "rule_output": "\n".join(rule_code),
                    "gemini_output": "\n".join(gemini_code),
                    "agent_used": "Both",
                    "file_name": uploaded_file.name
                })

                # Multi-Agent Comparison View
                st.subheader("Multi-Agent Comparison")
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("### Rule-Based Agent Output")
                    st.code("\n".join(rule_code), language="python")
                    st.info(feedback_rule)

                with col2:
                    st.markdown("### Gemini Agent Output")
                    st.code("\n".join(gemini_code), language="python")
                    st.info(feedback_gemini)

                # Save result to file
                final_code = "\n".join(gemini_code)
                filename = f"pyspark_translated_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
                st.download_button("Download PySpark Code", final_code, file_name=filename, mime="text/x-python")

with tabs[1]:
    st.subheader("Conversion History")

    if st.session_state.logs:
        for idx, log in enumerate(reversed(st.session_state.logs), 1):
            with st.expander(f"Session {idx}: {log['timestamp']} - {log['file_name']}"):
                st.markdown("**Input (SAS):**")
                st.code(log["sas_code"], language="sas")

                st.markdown("**Rule-based Output:**")
                st.code(log["rule_output"], language="python")

                st.markdown("**Gemini Output:**")
                st.code(log["gemini_output"], language="python")
    else:
        st.info("No past sessions yet. Start converting!")
