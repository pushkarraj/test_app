FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py .
# 0.0.0.0 so traffic from outside the container can reach it (never 127.0.0.1)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
