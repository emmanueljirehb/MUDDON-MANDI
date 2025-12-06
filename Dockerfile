# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR D:/MUTTON MANDI/claim_web_youtube/src/laim_web_youtube

# Copy the requirements file into the container at /code
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir --upgrade -r requirements.txt

# Copy the local 'app' directory to the container at /code/app
COPY ./D:/MUTTON MANDI/claim_web_youtube/src/laim_web_youtube

# Create a directory for temporary PDF files
RUN mkdir -p D:/MUTTON MANDI/claim_web_youtube/src/laim_web_youtube/temp_pdf

# Make port 8501 available to the world outside this container
EXPOSE 8501

# Run main.py when the container launches
# The --server.enableCORS=false flag is a good practice for security
CMD ["streamlit", "run", "claim_web_youtube/main.py", "--server.port=8501", "--server.enableCORS=false"]