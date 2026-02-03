FROM python:3.10-slim

WORKDIR /app

RUN pip install streamlit requests

COPY dashboard.py .

# Expose Streamlit's default port
EXPOSE 8501

# Vital: We allow the browser to connect from outside
CMD ["streamlit", "run", "dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]