import os
import requests
from bs4 import BeautifulSoup
from youtube_transcript_api import YouTubeTranscriptApi
from pypdf import PdfReader
from crewai_tools import BaseTool


class WebScrapeTool(BaseTool):
    name: str = "Web Scrape Tool"
    description: str = "Scrapes content from a given URL. Input should be a valid URL."

    def _run(self, url: str) -> str:
        try:
            response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                # Extract text from the body, removing script and style elements
                for script_or_style in soup(["script", "style"]):
                    script_or_style.decompose()
                text = soup.body.get_text(separator=' ', strip=True)
                return text[:4000]  # Return first 4000 characters to avoid token limits
            else:
                return f"Error: Failed to fetch URL with status code {response.status_code}"
        except Exception as e:
            return f"Error during web scraping: {str(e)}"


class YouTubeTranscriptTool(BaseTool):
    name: str = "YouTube Transcript Tool"
    description: str = "Fetches the transcript of a YouTube video. Input should be a valid YouTube video URL."

    def _run(self, youtube_url: str) -> str:
        try:
            video_id = youtube_url.split('v=')[-1].split('&')[0]
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
            transcript = " ".join([item['text'] for item in transcript_list])
            return transcript[:4000]
        except Exception as e:
            return f"Error fetching YouTube transcript: {str(e)}"


class PDFReadTool(BaseTool):
    name: str = "PDF Read Tool"
    description: str = "Reads the text content from a PDF file. Input should be the file path to the PDF."

    def _run(self, file_path: str) -> str:
        try:
            if not os.path.exists(file_path):
                return "Error: PDF file not found at the specified path."

            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""

            return text[:4000] if text else "Error: No text could be extracted from the PDF."
        except Exception as e:
            return f"Error reading PDF file: {str(e)}"