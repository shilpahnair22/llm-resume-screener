"""
app.py
-------
Streamlit interface for the LLM-Powered Resume Screening System.

Run with:
    streamlit run app.py
"""

import streamlit as st
from resume_parser import extract_resume_text
from llm_scorer import score_resume, DEFAULT_MODEL

st.set_page_config(
    page_title="LLM Resume Screening System",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 LLM-Powered Resume Screening System")
st.caption(
    "Score resumes against job descriptions using a local LLM. "
    "Get a match score, missing skills, and an explanation — all offline."
)

with st.sidebar:
    st.header("⚙️ Settings")
    model_name = st.text_input(
        "Ollama model name",
        value=DEFAULT_MODEL,
        help="Must match a model you've pulled with `ollama pull <model>`, e.g. llama3.1, mistral, phi3",
    )
    st.markdown("---")
    st.markdown(
        "**Setup checklist**\n"
        "1. Install [Ollama](https://ollama.com)\n"
        "2. Run `ollama pull llama3.1`\n"
        "3. Run `ollama serve` (if not already running)\n"
        "4. Come back here and evaluate a resume"
    )

col1, col2 = st.columns(2)

with col1:
    st.subheader("📄 Resume")
    uploaded_file = st.file_uploader(
        "Upload resume (PDF, DOCX, or TXT)", type=["pdf", "docx", "txt"]
    )
    resume_text_manual = st.text_area(
        "...or paste resume text directly",
        height=200,
        placeholder="Paste resume content here if you don't want to upload a file",
    )

with col2:
    st.subheader("💼 Job Description")
    job_description = st.text_area(
        "Paste the job description here",
        height=320,
        placeholder="Paste the full job description text here",
    )

evaluate_clicked = st.button("🚀 Evaluate Resume", type="primary", use_container_width=True)

if evaluate_clicked:
    # Resolve resume text: uploaded file takes priority over manual paste
    resume_text = None
    error = None

    if uploaded_file is not None:
        try:
            resume_text = extract_resume_text(uploaded_file)
        except ValueError as e:
            error = str(e)
    elif resume_text_manual.strip():
        resume_text = resume_text_manual.strip()
    else:
        error = "Please upload a resume file or paste resume text."

    if not job_description.strip():
        error = "Please paste a job description."

    if error:
        st.error(error)
    else:
        with st.spinner("Analyzing resume against job description..."):
            try:
                result = score_resume(job_description, resume_text, model=model_name)
            except RuntimeError as e:
                st.error(str(e))
                result = None

        if result:
            st.markdown("---")
            st.subheader("📊 Results")

            score = result["score"]
            score_col, gauge_col = st.columns([1, 3])

            with score_col:
                st.metric("Match Score", f"{score}/100")

            with gauge_col:
                if score >= 75:
                    st.success("Strong match")
                elif score >= 50:
                    st.warning("Partial match — some gaps to address")
                else:
                    st.error("Weak match — significant gaps")
                st.progress(score / 100)

            exp_col, skills_col = st.columns(2)

            with exp_col:
                st.markdown("**🧾 Explanation**")
                st.write(result["explanation"])

            with skills_col:
                st.markdown("**✅ Matched Skills**")
                if result["matched_skills"]:
                    st.write(", ".join(result["matched_skills"]))
                else:
                    st.write("None identified.")

                st.markdown("**⚠️ Missing / Weak Skills**")
                if result["missing_skills"]:
                    for skill in result["missing_skills"]:
                        st.markdown(f"- {skill}")
                else:
                    st.write("No major gaps identified.")

            with st.expander("View raw JSON output"):
                st.json(result)

st.markdown("---")
st.caption(
    "Built with Streamlit + a locally-hosted LLM via Ollama. "
    "No resume or job data leaves your machine."
)
