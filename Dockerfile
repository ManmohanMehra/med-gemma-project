FROM python:3.10-slim

# 1. Minimal system tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 2. FORCE PRE-BUILT BINARY (The most critical change)
# We use --prefer-binary and specific versioning to avoid compilation
RUN pip install --no-cache-dir \
    "llama-cpp-python>=0.2.75" \
    --prefer-binary \
    --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu

# 3. Install other requirements separately
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt streamlit

COPY ./app ./app
COPY ./frontend ./frontend
COPY ./run_app.sh .
RUN chmod +x run_app.sh

ENV API_URL="http://localhost:8000/triage"
EXPOSE 7860

CMD ["./run_app.sh"]