FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
# 0.0.0.0 so traffic from outside the container can reach it; served on 3000.
# CORS/XSRF off + headless: required for the WebSocket to connect behind Cloud Run's proxy.
CMD ["streamlit", "run", "app.py", \
     "--server.address", "0.0.0.0", "--server.port", "3000", \
     "--server.headless", "true", \
     "--server.enableCORS", "false", \
     "--server.enableXsrfProtection", "false"]
