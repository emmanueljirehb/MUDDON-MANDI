import streamlit as st
import threading
from io import StringIO
import sys
import os
from crew import SimpleFactCheckCrew

# Page configuration
st.set_page_config(
    page_title="AI Fact-Checker",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #666;
        text-align: center;
        margin-bottom: 3rem;
    }
    .result-container {
        background-color: #f0f2f6;
        padding: 2rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 2rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #dc3545;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #28a745;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'fact_check_result' not in st.session_state:
    st.session_state.fact_check_result = None
if 'is_processing' not in st.session_state:
    st.session_state.is_processing = False


def main():
    # Main header
    st.markdown('<h1 class="main-header">🔍 AI Fact-Checker</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Verify claims from text, websites, and YouTube videos using AI agents</p>',
                unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.header("ℹ️ How it works")
        st.markdown("""
        This AI-powered fact-checker uses three specialized agents:

        **🔍 Web Researcher**
        - Searches multiple sources
        - Gathers comprehensive information
        - Assesses source credibility

        **📊 Content Analyzer**
        - Extracts key claims
        - Identifies potential biases
        - Analyzes context and evidence

        **✅ Fact Checker**
        - Cross-references sources
        - Provides evidence-based ratings
        - Delivers final assessment
        """)

        st.header("🎯 Supported Sources")
        st.markdown("""
        - **Text Claims**: Any statement or assertion
        - **Website URLs**: Articles, blog posts, news
        - **YouTube Videos**: Video content analysis
        """)

    # Main content area
    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("📝 Enter Information to Fact-Check")

        # Source type selection
        source_type = st.selectbox(
            "Select Source Type:",
            ["Text Claim", "Website URL", "YouTube Video"],
            help="Choose the type of content you want to fact-check"
        )

        # Input field based on source type
        if source_type == "Text Claim":
            user_input = st.text_area(
                "Enter the claim to fact-check:",
                placeholder="e.g., The Earth is flat and NASA has been hiding this fact from the public.",
                height=100,
                help="Enter any statement or claim you want to verify"
            )
            source_type_key = "claim"
        elif source_type == "Website URL":
            user_input = st.text_input(
                "Enter the website URL:",
                placeholder="https://example.com/article",
                help="Enter a complete URL starting with http:// or https://"
            )
            source_type_key = "url"
        else:  # YouTube Video
            user_input = st.text_input(
                "Enter the YouTube video URL:",
                placeholder="https://www.youtube.com/watch?v=VIDEO_ID",
                help="Enter a YouTube video URL"
            )
            source_type_key = "youtube"

        # Fact-check button
        if st.button("🚀 Start Fact-Checking", type="primary", disabled=st.session_state.is_processing):
            if user_input.strip():
                st.session_state.is_processing = True
                st.session_state.fact_check_result = None

                # Show processing indicator
                with st.spinner("🔍 AI agents are working on your fact-check request..."):
                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    try:
                        # Simulate progress updates
                        status_text.text("🔍 Web Researcher is gathering sources...")
                        progress_bar.progress(25)

                        # Initialize and run the crew
                        fact_check_crew = SimpleFactCheckCrew()

                        status_text.text("📊 Content Analyzer is processing information...")
                        progress_bar.progress(50)

                        status_text.text("✅ Fact Checker is verifying claims...")
                        progress_bar.progress(75)

                        # Run the fact-checking process
                        result = fact_check_crew.run_fact_check(user_input, source_type_key)

                        progress_bar.progress(100)
                        status_text.text("✨ Fact-checking complete!")

                        st.session_state.fact_check_result = result
                        st.session_state.is_processing = False

                        # Clear progress indicators
                        progress_bar.empty()
                        status_text.empty()

                        st.success("Fact-checking completed successfully!")

                    except Exception as e:
                        st.session_state.is_processing = False
                        st.error(f"An error occurred during fact-checking: {str(e)}")
                        progress_bar.empty()
                        status_text.empty()
            else:
                st.warning("Please enter some content to fact-check.")

    with col2:
        st.header("💡 Tips")
        st.markdown("""
        **For better results:**

        📝 **Text Claims**
        - Be specific and clear
        - Include context if needed
        - Avoid extremely vague statements

        🌐 **Website URLs**
        - Use complete URLs
        - Ensure the site is accessible
        - News articles work best

        📺 **YouTube Videos**
        - Use full YouTube URLs
        - Videos with captions work better
        - Educational content preferred
        """)

    # Display results
    if st.session_state.fact_check_result:
        st.header("📋 Fact-Check Results")

        # Display the result in a nice container
        st.markdown('<div class="result-container">', unsafe_allow_html=True)

        # Process and display the result
        result_text = str(st.session_state.fact_check_result)

        # Try to extract different sections if possible
        if "FACT-CHECK RESULTS" in