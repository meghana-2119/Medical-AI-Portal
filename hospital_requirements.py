import streamlit as st
from groq import Groq
from thefuzz import process, fuzz
import json

# --- 1. SETUP ---
st.set_page_config(page_title="Med-Review AI", layout="wide")

# Database of doctors in your hospital system
DOCTOR_DATABASE = ["Dr. Smith", "Dr. Johnson", "Dr. Williams", "Dr. Gregory House"]

# Initialize Groq Client
client = Groq(api_key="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")

# --- 2. CORE LOGIC ---
def extract_and_verify(text):
    """Handles AI extraction and database verification."""
    prompt = f"""
    Extract data from this medical review into JSON:
    {{
      "Sentiment": "Positive/Negative",
      "Date": "YYYY-MM-DD",
      "Doctor_name": "Extract the doctor's name here",
      "Summary": "1-sentence summary"
    }}
    Review: "{text}"
    """
    
    response = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.3-70b-versatile",
        response_format={"type": "json_object"}
    )
    data = json.loads(response.choices[0].message.content)
    
    # Fuzzy match extracted name against our DOCTOR_DATABASE
    raw_name = data.get("Doctor_name", "N/A")
    match, score = process.extractOne(raw_name, DOCTOR_DATABASE, scorer=fuzz.token_sort_ratio)
    
    verified_name = match if score >= 80 else "Unknown"
    status = "Verified ✅" if score >= 80 else "N/A"
    
    return data, verified_name, status

# --- 3. UI LAYOUT ---
st.title("🩺 Medical Review Intelligence Portal")
st.markdown("### B.Tech Project: AI-Driven Clinical Data Extraction")

# Default review for easier testing
default_val = "I saw Dr. Smith on January 15th, 2026, but the experience was terrible because the waiting time was over two hours."
user_input = st.text_area("Paste review here:", value=default_val, height=150)

if st.button("Run Extraction", key="run_main_extraction"):
    if user_input:
        with st.spinner("Processing..."):
            res_json, v_name, v_status = extract_and_verify(user_input)
            
            # --- 4. COLOR-CODED METRICS ---
            col1, col2 = st.columns(2)
            sentiment = res_json.get("Sentiment", "N/A")
            
            with col1:
                st.write("**Sentiment Analysis**")
                # Red for Negative, Green for Positive
                if sentiment == "Negative":
                    st.error(f"### {sentiment}")
                elif sentiment == "Positive":
                    st.success(f"### {sentiment}")
                else:
                    st.info(f"### {sentiment}")

            with col2:
                st.write("**Doctor Status**")
                st.info(f"### {v_status}")
            
            st.write(f"**Verified Name:** {v_name}")
            st.json(res_json)

            # --- 5. REPORT GENERATION ---
            report_text = f"""
MEDICAL REVIEW EXTRACTION REPORT
--------------------------------
Date of Visit: {res_json.get('Date', 'N/A')}
Sentiment: {res_json.get('Sentiment', 'N/A')}
Doctor: {v_name}
Status: {v_status}

Summary:
{res_json.get('Summary', 'N/A')}
--------------------------------
"""
            st.download_button(
                label="📄 Download Analysis Report",
                data=report_text,
                file_name=f"Report_{res_json.get('Date', 'today')}.txt",
                mime="text/plain",
                key="download_report_action"
            )
            
            # Show a success message after download availability
            st.toast("Extraction Complete! Report is ready for download.")
    else:
        st.warning("Please paste a review first.")