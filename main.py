import streamlit as st
import os
from tools.custom_tools import WebScrapeTool, YouTubeTranscriptTool, PDFReadTool
from crew import create_fact_checking_crew

# --- Streamlit Page Configuration ---
st.set_page_config(
    page_title="Fact-Checking with AI",
    page_icon="🔎",
    layout="wide"
)

st.title("🔎 Fact-Checking with AI")
st.markdown("Submit a claim, URL, YouTube link, or PDF to have our AI agents investigate it for you.")

# --- Initialize Tools ---
web_tool = WebScrapeTool()
youtube_tool = YouTubeTranscriptTool()
pdf_tool = PDFReadTool()

# --- User Interface Tabs ---
tab1, tab2, tab3, tab4 = st.tabs(
    ["Check a Claim", "Check a Website URL", "Check a YouTube Link", "Check a PDF Document"])

input_data = None
data_source = None

with tab1:
    st.header("Check a Text Claim")
    claim_text = st.text_area("Enter the claim you want to fact-check:", height=150)
    if st.button("Fact-Check Claim", key="claim_btn"):
        if claim_text:
            input_data = claim_text
            data_source = "claim"
        else:
            st.warning("Please enter a claim to check.")

with tab2:
    st.header("Check a Website URL")
    url_input = st.text_input("Enter the URL of the article or website:")
    if st.button("Fact-Check URL", key="url_btn"):
        if url_input:
            with st.spinner("Scraping website..."):
                input_data = web_tool._run(url_input)
            data_source = "url"
        else:
            st.warning("Please enter a URL to check.")

with tab3:
    st.header("Check a YouTube Video")
    youtube_url = st.text_input("Enter the YouTube video URL:")
    if st.button("Fact-Check YouTube Video", key="youtube_btn"):
        if youtube_url:
            with st.spinner("Fetching YouTube transcript..."):
                input_data = youtube_tool._run(youtube_url)
            data_source = "youtube"
        else:
            st.warning("Please enter a YouTube URL.")

with tab4:
    st.header("Check a PDF Document")
    uploaded_file = st.file_uploader("Upload a PDF document", type="pdf")
    if st.button("Fact-Check PDF", key="pdf_btn"):
        if uploaded_file is not None:
            # Save the uploaded file temporarily
            temp_dir = "temp_pdf"
            if not os.path.exists(temp_dir):
                os.makedirs(temp_dir)

            file_path = os.path.join(temp_dir, uploaded_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            with st.spinner("Reading PDF content..."):
                input_data = pdf_tool._run(file_path)

            # Clean up the temporary file
            os.remove(file_path)
            data_source = "pdf"
        else:
            st.warning("Please upload a PDF file.")

# --- Run CrewAI and Display Results ---
if input_data and data_source:
    st.markdown("---")
    st.subheader("Analysis in Progress...")
    st.info("The AI agents are now investigating. This may take a few moments.")

    with st.spinner("The AI crew is working... Please wait."):
        try:
            # Kick off the fact-checking crew
            final_report = create_fact_checking_crew(input_data)

            st.markdown("---")
            st.subheader("Fact-Checking Report")
            st.markdown(final_report)
        except Exception as e:
            st.error(f"An error occurred while running the analysis: {str(e)}")