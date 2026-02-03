# Start with Python
FROM python:3.10-slim

# Install system tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
# We need streamlit too, so let's add it explicitly here just in case
RUN pip install --no-cache-dir -r requirements.txt streamlit

# Copy EVERYTHING (API + Frontend)
COPY ./app ./app
COPY ./frontend ./frontend
COPY ./run_app.sh .

# Give permission to run the script
RUN chmod +x run_app.sh

# Set the environment variable so frontend talks to local API
ENV API_URL="http://localhost:8000/triage"

# Hugging Face expects port 7860
EXPOSE 7860

# Run the script that launches both
CMD ["./run_app.sh"]