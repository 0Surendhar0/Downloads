import streamlit as st
import PyPDF2
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

# 1. Configure API key (stored safely in Streamlit secrets)
api_key = st.secrets["API_KEY"]
genai.configure(api_key=api_key)

# 2. Initialize Gemini model
model = genai.GenerativeModel("gemini-2.5-flash")

# 3. Streamlit UI
st.title("Resume Analyser")
st.markdown("Upload your resume (PDF) and get AI-powered analysis using Google Gemini.")

# 4. File upload
uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

if uploaded_file:
    st.success(f"✅ Uploaded: {uploaded_file.name}")

    try:
        # 5. Extract text from PDF
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        text_content = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_content += page_text + "\n"

        if not text_content.strip():
            st.error("❌ Could not extract text. Try another resume (scanned resumes may fail).")
        else:
            prompt ="""
            Resume Text:
            {text_content}

            Analyse this resume and provide:
            - Tools and technologies mentioned
            - Relevant certifications
            - Industry-specific terminology
            - Strengths: Explain why this candidate is a good fit
            - Actionable recommendations:
              * Highlight relevant experience
              * Skills or certifications to acquire
              * Resume formatting improvements
              * Keywords for ATS optimization
              * Ways to quantify achievements
            - Overall Assessment: Provide a 2-3 sentence summary
            """

            # 7. Generate response
            response = model.generate_content(prompt)

            # 8. Display results
            st.markdown("### 📊 Analysis Results")
            if response and hasattr(response, "text"):
                st.write(response.text)
            else:
                st.error("❌ No response from Gemini model. Please try again.")

    except Exception as e:
        st.error(f"Error processing file: {e}")

Provide a comprehensive analysis with:

1. **Match Percentage** (0-100): Realistic assessment of fit.

2. **Missing Keywords**: Up to 5 critical keywords/skills absent from the resume.

3. **Strengths**: Why this candidate is a good fit — matching skills, experience, education.

4. **Improvements**: Specific, actionable recommendations:
   - Better highlight existing relevant experience
     in 1 Line
   - Skills or certifications to acquire
     upto 2 sentences
   - Resume formatting improvements
     upto 2 sentences
   - ATS keyword optimization 
   Upto 2 Sentences
   - Ways to quantify achievements

5. **Overall Assessment**: 2 sentence summary of overall fit.

Be honest and constructive."""