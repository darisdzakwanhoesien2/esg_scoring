import streamlit as st
import json
from modules.scoring import compute_score
from modules.utils import save_uploaded_file

st.set_page_config(page_title="ESG Compliance App", layout="centered")

st.title("🌱 ESG Compliance Evaluation")
st.markdown("Evaluate your organization's ESG compliance using structured questions.")

# Load question data
with open("data/questions.json", "r") as f:
    questions = json.load(f)

responses = []

# Iterate through ESG dimensions
for dimension, q_list in questions.items():
    st.subheader(f"📘 {dimension} Dimension")

    for q in q_list:
        st.write(f"**{q['question']}**")
        answer = st.radio(f"Select answer for {q['id']}", ["Yes", "No"], key=q['id'])
        uploaded = False

        if answer == "Yes":
            upload = st.file_uploader("Upload supporting document (optional)", key=f"{q['id']}_upload")
            if upload:
                save_uploaded_file(upload, q['id'])
                uploaded = True

        responses.append({
            "id": q["id"],
            "answer": answer,
            "uploaded": uploaded,
            "weight": q["weight"]
        })

st.markdown("---")

if st.button("Compute ESG Compliance Score"):
    final_score = compute_score(responses)
    st.success(f"✅ Your ESG Compliance Score: **{final_score}/100**")

    if final_score >= 80:
        st.balloons()
        st.info("Excellent ESG compliance! 🌿")
    elif final_score >= 50:
        st.warning("Moderate compliance. Some areas need improvement.")
    else:
        st.error("Low compliance. Immediate ESG improvements recommended.")
