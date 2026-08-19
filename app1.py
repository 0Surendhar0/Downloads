import streamlit as st
import PyPDF2
import google.generativeai as genai


st.set_page_config(
    page_title="Resume Analyser",
    page_icon="📄",
    layout="wide",
)


api_key = st.secrets.get("GEMINI_API_KEY")
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")

st.title("📄 Resume Analyser")
st.markdown("Upload your resume and paste a job description to get an AI-powered ATS analysis.")
st.divider()


col1, col2 = st.columns([1, 1], gap="large")


resume_text = ""

with col1:
    st.subheader(" Upload Resume")
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        label_visibility="collapsed",
    )

    if uploaded_file:
        st.success(f"✅ {uploaded_file.name}")
        try:
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            # FIX: collect text outside the loop, not inside it
            text_content = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content += page_text + "\n"

            resume_text = text_content.strip()

            if not resume_text:
                st.warning(" No text extracted. Scanned/image PDFs may not work.")

        except Exception as e:
            st.error(f"Error reading PDF: {e}")
            st.stop()

with col2:
    st.subheader(" Job Description")
    job_description = st.text_area(
        "Paste job description",
        height=250,
        placeholder="Paste the complete job description...",
        label_visibility="collapsed",
    )

    analyze_button = st.button(" Analyse Resume", type="primary", use_container_width=True)


if analyze_button:
    if not uploaded_file:
        st.error(" Please upload a resume PDF first.")
        st.stop()

    if not resume_text:
        st.error(" Could not extract text from the PDF.")
        st.stop()

    if not job_description.strip():
        st.error(" Please paste the job description.")
        st.stop()

    prompt = f"""You are an expert ATS (Application Tracking System) with deep knowledge of:
- Software Engineering, Data Science & ML, Full Stack Development
- Cloud Computing & DevOps, Big Data Engineering

Resume Text:
{resume_text}

Job Description:
{job_description}

Provide a comprehensive analysis with:

1. **Match Percentage** (0-100): Realistic assessment of fit.

Analyse this resume and provide:
            - Tools and technologies mentioned
            - Relevant certifications
            - Industry-specific terminology
            - Strengths: Explain why this candidate is a good fit
            - Actionable recommendations:
              * Highlight relevant experience in 1 line
              * Skills or certifications to acquire in 1 line
              * Resume formatting improvements in 1 line
              * Keywords for ATS optimization in 1 line
              *Need to job in 1 line
            - Overall Assessment: Provide a 2-3 sentence summary
Be honest and constructive."""

    with st.spinner(" Analysing your resume... This may take 10–30 seconds."):
        try:
            model_response = model.generate_content(prompt)
            # FIX: .text is a property, not a method — no ()
            result = model_response.text
        except Exception as e:
            st.error(f" Gemini API error: {e}")
            st.stop()

    st.divider()
    st.markdown("###  Analysis Results")

    if result:
        st.markdown(result)
    else:
        st.error(" No response received. Please try again.")

    