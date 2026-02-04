FROM python:3.10-slim

# 1. Install system tools AND musl compatibility
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    gcc \
    musl \
    libsndfile1
    && rm -rf /var/lib/apt/lists/*

# 2. CREATE THE BRIDGE (The critical step)
# This points the loader to the correct library location
RUN ln -s /usr/lib/x86_64-linux-musl/libc.so /lib/libc.musl-x86_64.so.1

WORKDIR /app

# 3. Install llama-cpp-python with strict binary preference
RUN pip install --no-cache-dir \
    "llama-cpp-python>=0.2.75" \
    --prefer-binary \
    --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu

# 4. Install remaining requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt streamlit

COPY ./app ./app
COPY ./frontend ./frontend
COPY ./run_app.sh .
RUN chmod +x run_app.sh

ENV API_URL="http://localhost:8000/triage"
EXPOSE 7860

CMD ["./run_app.sh"]